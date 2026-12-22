from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from src.core.models import PairEvent, SecurityReport


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SentinelDB:
    """Penyimpanan SQLite lokal untuk reputasi deployer, pair baru, dan bukti laporan."""

    def __init__(self, db_path: str | Path = "data/chainsentinel.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.init_schema()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> SentinelDB:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def init_schema(self) -> None:
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS deployers (
                address TEXT PRIMARY KEY,
                chain TEXT NOT NULL,
                risk_tag TEXT NOT NULL DEFAULT 'unknown',
                rug_count INTEGER NOT NULL DEFAULT 0,
                funding_wallet TEXT,
                note TEXT DEFAULT '',
                first_seen TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS whitelisted_addresses (
                address TEXT PRIMARY KEY,
                chain TEXT NOT NULL,
                label TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'cex_hot_wallet',
                added_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pairs (
                pair_address TEXT PRIMARY KEY,
                chain TEXT NOT NULL,
                dex TEXT NOT NULL,
                block_number INTEGER NOT NULL,
                tx_hash TEXT NOT NULL,
                sender TEXT NOT NULL,
                token_address TEXT NOT NULL,
                token_name TEXT,
                token_symbol TEXT,
                quote_reserve REAL,
                lp_burn_percent REAL,
                risk_score INTEGER,
                risk_level TEXT,
                reasons TEXT,
                detected_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS evidence_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chain TEXT NOT NULL,
                token_address TEXT NOT NULL,
                pair_address TEXT,
                deployer_address TEXT,
                funding_wallet TEXT,
                cex_deposit_address TEXT,
                attack_type TEXT NOT NULL,
                tx_hashes TEXT,
                summary TEXT,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_pairs_sender ON pairs(sender);
            CREATE INDEX IF NOT EXISTS idx_pairs_token ON pairs(token_address);
            CREATE INDEX IF NOT EXISTS idx_deployers_funding ON deployers(funding_wallet);
            """
        )
        self.conn.commit()

    def whitelist_address(
        self,
        address: str,
        chain: str,
        label: str,
        category: str = "cex_hot_wallet",
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO whitelisted_addresses (address, chain, label, category, added_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(address) DO UPDATE SET
                label = excluded.label,
                category = excluded.category
            """,
            (address.lower(), chain.lower(), label, category, _utc_now()),
        )
        self.conn.commit()

    def is_whitelisted(self, address: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM whitelisted_addresses WHERE address = ?",
            (address.lower(),),
        ).fetchone()
        return row is not None

    def flag_deployer(
        self,
        address: str,
        chain: str,
        risk_tag: str = "blacklist",
        note: str = "",
        funding_wallet: Optional[str] = None,
        increment_rug: bool = True,
    ) -> bool:
        addr = address.lower()
        if self.is_whitelisted(addr):
            # Lindungi Hot Wallet CEX / router agar tidak pernah masuk blacklist
            return False

        now = _utc_now()
        inc = 1 if increment_rug else 0
        self.conn.execute(
            """
            INSERT INTO deployers (
                address, chain, risk_tag, rug_count, funding_wallet, note, first_seen, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(address) DO UPDATE SET
                risk_tag = excluded.risk_tag,
                rug_count = deployers.rug_count + ?,
                funding_wallet = COALESCE(excluded.funding_wallet, deployers.funding_wallet),
                note = CASE WHEN excluded.note != '' THEN excluded.note ELSE deployers.note END,
                updated_at = excluded.updated_at
            """,
            (
                addr,
                chain.lower(),
                risk_tag,
                inc,
                funding_wallet.lower() if funding_wallet else None,
                note,
                now,
                now,
                inc,
            ),
        )
        self.conn.commit()
        return True

    def get_deployer_status(self, address: str) -> tuple[bool, str]:
        row = self.conn.execute(
            "SELECT risk_tag, rug_count, note FROM deployers WHERE address = ?",
            (address.lower(),),
        ).fetchone()
        if not row:
            return False, ""
        is_bad = row["risk_tag"] in {"blacklist", "scammer", "serial_rugger"}
        detail = f"tag={row['risk_tag']}, rugs={row['rug_count']}"
        if row["note"]:
            detail += f", note={row['note']}"
        return is_bad, detail

    def record_pair(self, event: PairEvent, report: SecurityReport) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO pairs (
                pair_address, chain, dex, block_number, tx_hash, sender,
                token_address, token_name, token_symbol, quote_reserve,
                lp_burn_percent, risk_score, risk_level, reasons, detected_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event.pair_address.lower(),
                event.chain.lower(),
                event.dex,
                event.block_number,
                event.tx_hash,
                event.sender.lower(),
                event.token_address.lower(),
                event.token_name,
                event.token_symbol,
                report.lp.quote_reserve,
                report.lp.lp_burn_percent,
                report.risk_score,
                report.risk_level.value,
                " | ".join(report.reasons),
                event.detected_at,
            ),
        )
        self.conn.commit()

    def record_evidence(
        self,
        chain: str,
        token_address: str,
        attack_type: str,
        pair_address: str = "",
        deployer_address: str = "",
        funding_wallet: str = "",
        cex_deposit_address: str = "",
        tx_hashes: list[str] | None = None,
        summary: str = "",
    ) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO evidence_reports (
                chain, token_address, pair_address, deployer_address,
                funding_wallet, cex_deposit_address, attack_type, tx_hashes,
                summary, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                chain.lower(),
                token_address.lower(),
                pair_address.lower(),
                deployer_address.lower(),
                funding_wallet.lower(),
                cex_deposit_address.lower(),
                attack_type,
                ",".join(tx_hashes or []),
                summary,
                _utc_now(),
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid)
