import unittest

from src.alerts.telegram import format_pair_alert
from src.core.models import (
    ContractCheckResult,
    LPCheckResult,
    PairEvent,
    RiskLevel,
    SecurityReport,
)
from src.shadow.tracker import RecheckQueue


class TestTelegramFormat(unittest.TestCase):
    def test_escapes_html_in_token_name_and_symbol(self):
        event = PairEvent(
            chain="base",
            dex="uniswap_v2",
            block_number=100,
            tx_hash="0xabc",
            sender="0xsender",
            token_address="0xtoken",
            quote_address="0xweth",
            pair_address="0xpair",
            token_is_token0=True,
            token_name="<script>alert(1)</script>",
            token_symbol="A&B",
        )
        report = SecurityReport(
            token_address="0xtoken",
            pair_address="0xpair",
            chain="base",
            risk_score=30,
            risk_level=RiskLevel.CAUTION,
            reasons=["LP belum di-burn"],
            lp=LPCheckResult(is_quote_pair=True, quote_reserve=1.25, status_text="LP 0% burned"),
            contract=ContractCheckResult(is_contract=True, owner_renounced=True),
        )
        text = format_pair_alert(event, report)
        self.assertNotIn("<script>", text)
        self.assertIn("&lt;script&gt;", text)
        self.assertIn("A&amp;B", text)

    def test_recheck_queue(self):
        q = RecheckQueue(delay_seconds=30)
        ev = PairEvent(
            chain="base",
            dex="uniswap_v2",
            block_number=1,
            tx_hash="0x1",
            sender="0x2",
            token_address="0x3",
            quote_address="0x4",
            pair_address="0x5",
            token_is_token0=True,
        )
        q.schedule(ev, now=100.0)
        self.assertEqual(q.pop_due(now=120.0), [])
        self.assertEqual(len(q.pop_due(now=131.0)), 1)


if __name__ == "__main__":
    unittest.main()
