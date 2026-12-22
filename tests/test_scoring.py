import unittest

from src.core.models import (
    BundlerCheckResult,
    ContractCheckResult,
    HoneypotSimResult,
    LPCheckResult,
    RiskLevel,
)
from src.security.scoring import calculate_risk_report


class TestScoring(unittest.TestCase):
    def test_blacklisted_deployer_and_delegatecall_is_critical(self):
        report = calculate_risk_report(
            token_address="0x1",
            pair_address="0x2",
            chain="base",
            lp=LPCheckResult(flags=["LP_NOT_BURNED"]),
            contract=ContractCheckResult(is_contract=True, has_delegatecall=True),
            deployer_blacklisted=True,
            deployer_note="serial rug",
        )
        self.assertEqual(report.risk_level, RiskLevel.CRITICAL)
        self.assertEqual(report.risk_score, 100)

    def test_honeypot_and_bundler_flags(self):
        report = calculate_risk_report(
            token_address="0x1",
            pair_address="0x2",
            chain="base",
            lp=LPCheckResult(is_quote_pair=True, quote_reserve=2.0, lp_burn_percent=100.0),
            contract=ContractCheckResult(is_contract=True, owner_renounced=True),
            honeypot=HoneypotSimResult(simulated=True, can_buy=True, can_sell=False),
            bundler=BundlerCheckResult(checked=True, same_block_supply_pct=35.0),
        )
        self.assertEqual(report.risk_level, RiskLevel.CRITICAL)
        self.assertGreaterEqual(report.risk_score, 90)


if __name__ == "__main__":
    unittest.main()
