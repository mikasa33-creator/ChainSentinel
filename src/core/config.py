from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_env_file() -> None:
    env_path = PROJECT_ROOT / ".env"
    if load_dotenv is not None and env_path.exists():
        load_dotenv(env_path)


def _to_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AppConfig:
    active_chain: str
    dry_run: bool
    execution_enabled: bool
    telegram_bot_token: str
    telegram_chat_id: str
    basescan_api_key: str
    min_weth_reserve: float
    poll_interval_seconds: float
    recheck_delay_seconds: int
    sqlite_db_path: str
    max_safe_tax_percent: float
    max_bundler_supply_percent: float
    chains: dict[str, Any]
    known_addresses: dict[str, Any]

    def get_chain_config(self, chain_name: str | None = None) -> dict[str, Any]:
        target = (chain_name or self.active_chain).lower()
        if target not in self.chains:
            raise KeyError(f"Chain '{target}' tidak ditemukan di config/chains.json")
        return self.chains[target]

    def get_rpc_url(self, chain_name: str | None = None) -> str:
        chain_cfg = self.get_chain_config(chain_name)
        env_key = chain_cfg.get("rpc_env", "")
        from_env = os.getenv(env_key, "").strip() if env_key else ""
        return from_env or chain_cfg.get("default_rpc", "")


def load_config() -> AppConfig:
    _load_env_file()
    chains_path = PROJECT_ROOT / "config" / "chains.json"
    known_path = PROJECT_ROOT / "config" / "known_addresses.json"

    chains = json.loads(chains_path.read_text(encoding="utf-8"))
    known_addresses = json.loads(known_path.read_text(encoding="utf-8"))

    # Guardrail keselamatan: eksekusi nyata tetap False secara default
    execution_enabled = _to_bool(os.getenv("EXECUTION_ENABLED"), default=False)

    return AppConfig(
        active_chain=os.getenv("ACTIVE_CHAIN", "base").strip().lower(),
        dry_run=_to_bool(os.getenv("DRY_RUN"), default=True),
        execution_enabled=execution_enabled,
        telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", "").strip(),
        telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID", "").strip(),
        basescan_api_key=os.getenv("BASESCAN_API_KEY", "").strip(),
        min_weth_reserve=float(os.getenv("MIN_WETH_RESERVE", "0.0")),
        poll_interval_seconds=float(os.getenv("POLL_INTERVAL_SECONDS", "2.0")),
        recheck_delay_seconds=int(os.getenv("RECHECK_DELAY_SECONDS", "30")),
        sqlite_db_path=os.getenv("SQLITE_DB_PATH", "data/chainsentinel.db").strip(),
        max_safe_tax_percent=float(os.getenv("MAX_SAFE_TAX_PERCENT", "10.0")),
        max_bundler_supply_percent=float(os.getenv("MAX_BUNDLER_SUPPLY_PERCENT", "15.0")),
        chains=chains,
        known_addresses=known_addresses,
    )
