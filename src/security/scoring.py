from __future__ import annotations

from src.core.models import (
    BundlerCheckResult,
    ContractCheckResult,
    HoneypotSimResult,
    LPCheckResult,
    RiskLevel,
    SecurityReport,
)


def calculate_risk_report(
    token_address: str,
    pair_address: str,
    chain: str,
    lp: LPCheckResult,
    contract: ContractCheckResult,
    honeypot: HoneypotSimResult | None = None,
    bundler: BundlerCheckResult | None = None,
    deployer_blacklisted: bool = False,
    deployer_note: str = "",
    max_safe_tax_percent: float = 10.0,
    max_bundler_supply_percent: float = 15.0,
) -> SecurityReport:
    """Menghitung skor risiko 0 (bersih secara dasar) hingga 100 (sangat berbahaya)."""
    hp = honeypot or HoneypotSimResult()
    bd = bundler or BundlerCheckResult()
    score = 0
    reasons: list[str] = []

    if deployer_blacklisted:
        score += 80
        reasons.append(f"Deployer masuk blacklist lokal ({deployer_note or 'serial rugger'})")

    # Risiko LP
    if "LP_NOT_BURNED" in lp.flags:
        score += 30
        reasons.append("LP belum di-burn (periksa locker manual)")
    elif "LP_PARTIAL_BURN" in lp.flags:
        score += 20
        reasons.append("LP hanya di-burn sebagian (risiko partial rug)")
    if "LP_ZERO_SUPPLY" in lp.flags or "LP_EMPTY_RESERVE" in lp.flags:
        score += 10
        reasons.append("LP masih kosong (tunggu re-check)")
    if "NON_WRAPPED_NATIVE_PAIR" in lp.flags:
        score += 10
        reasons.append("Bukan pair WETH/native standar")

    # Risiko kontrak / bytecode
    if not contract.is_contract:
        score += 100
        reasons.append("Alamat bukan kontrak pintar")
    if contract.has_delegatecall or contract.has_callcode:
        score += 35
        reasons.append("Bytecode memuat DELEGATECALL/CALLCODE (indikasi proxy/upgradeable)")
    if contract.has_selfdestruct:
        score += 40
        reasons.append("Bytecode memuat SELFDESTRUCT")
    if contract.owner_renounced is False:
        score += 15
        reasons.append("Ownership masih aktif (rawan ubah pajak/blacklist)")

    # Risiko simulasi honeypot (jika aktif)
    if hp.simulated:
        if hp.can_sell is False:
            score += 90
            reasons.append("Simulasi jual GAGAL (terindikasi honeypot)")
        if (hp.buy_tax_percent or 0) > max_safe_tax_percent:
            score += 25
            reasons.append(f"Buy tax tinggi ({hp.buy_tax_percent:.1f}%)")
        if (hp.sell_tax_percent or 0) > max_safe_tax_percent:
            score += 35
            reasons.append(f"Sell tax tinggi ({hp.sell_tax_percent:.1f}%)")

    # Risiko bundler (jika aktif)
    if bd.checked:
        if (bd.same_block_supply_pct or 0) > max_bundler_supply_percent:
            score += 35
            reasons.append(
                f"Same-block bundler tinggi ({bd.same_block_supply_pct:.1f}% suplai)"
            )
        if bd.suspected_splitter_funding:
            score += 30
            reasons.append("Terdeteksi cluster pendanaan wallet splitter")

    score = min(100, max(0, score))
    if score >= 70:
        level = RiskLevel.CRITICAL
    elif score >= 45:
        level = RiskLevel.HIGH_RISK
    elif score >= 20:
        level = RiskLevel.CAUTION
    else:
        level = RiskLevel.SAFE_WATCH

    return SecurityReport(
        token_address=token_address,
        pair_address=pair_address,
        chain=chain,
        risk_score=score,
        risk_level=level,
        reasons=reasons,
        lp=lp,
        contract=contract,
        honeypot=hp,
        bundler=bd,
        deployer_blacklisted=deployer_blacklisted,
        deployer_note=deployer_note,
    )
