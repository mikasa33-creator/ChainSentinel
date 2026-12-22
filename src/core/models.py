from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class RiskLevel(str, Enum):
    SAFE_WATCH = "SAFE_WATCH"
    CAUTION = "CAUTION"
    HIGH_RISK = "HIGH_RISK"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class PairEvent:
    chain: str
    dex: str
    block_number: int
    tx_hash: str
    sender: str
    token_address: str
    quote_address: str
    pair_address: str
    token_is_token0: bool
    token_name: str = "Unknown"
    token_symbol: str = "UNK"
    detected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class LPCheckResult:
    is_quote_pair: bool = False
    quote_symbol: str = "WETH"
    quote_reserve: float | None = None
    lp_total_supply: int | None = None
    lp_burn_percent: float | None = None
    status_text: str = "Belum diperiksa"
    flags: list[str] = field(default_factory=list)


@dataclass
class ContractCheckResult:
    is_contract: bool = True
    owner_address: str | None = None
    owner_renounced: bool | None = None
    bytecode_size: int = 0
    has_delegatecall: bool = False
    has_callcode: bool = False
    has_selfdestruct: bool = False
    opcode_hits: dict[str, int] = field(default_factory=dict)
    flags: list[str] = field(default_factory=list)


@dataclass
class HoneypotSimResult:
    simulated: bool = False
    can_buy: bool | None = None
    can_sell: bool | None = None
    buy_tax_percent: float | None = None
    sell_tax_percent: float | None = None
    reason: str = "Simulasi belum diaktifkan"
    flags: list[str] = field(default_factory=list)


@dataclass
class BundlerCheckResult:
    checked: bool = False
    same_block_buy_count: int = 0
    same_block_supply_pct: float | None = None
    unique_early_buyers: int = 0
    suspected_splitter_funding: bool = False
    reason: str = "Analisis bundler belum diaktifkan"
    flags: list[str] = field(default_factory=list)


@dataclass
class SecurityReport:
    token_address: str
    pair_address: str
    chain: str
    risk_score: int
    risk_level: RiskLevel
    reasons: list[str] = field(default_factory=list)
    lp: LPCheckResult = field(default_factory=LPCheckResult)
    contract: ContractCheckResult = field(default_factory=ContractCheckResult)
    honeypot: HoneypotSimResult = field(default_factory=HoneypotSimResult)
    bundler: BundlerCheckResult = field(default_factory=BundlerCheckResult)
    deployer_blacklisted: bool = False
    deployer_note: str = ""
