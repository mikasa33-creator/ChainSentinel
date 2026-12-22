import tempfile
import unittest
from pathlib import Path

from src.storage.db import SentinelDB


class TestSentinelDB(unittest.TestCase):
    def test_blacklist_and_cex_whitelist_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            with SentinelDB(db_path) as db:
                scammer = "0x1111111111111111111111111111111111111111"
                cex_hot = "0x2222222222222222222222222222222222222222"

                db.whitelist_address(cex_hot, "base", "Example CEX Hot Wallet")
                self.assertFalse(db.flag_deployer(cex_hot, "base", note="should be blocked"))
                bad_cex, _ = db.get_deployer_status(cex_hot)
                self.assertFalse(bad_cex)

                self.assertTrue(
                    db.flag_deployer(
                        scammer,
                        "base",
                        risk_tag="serial_rugger",
                        note="hard rug case #1",
                        funding_wallet="0x3333333333333333333333333333333333333333",
                    )
                )
                is_bad, detail = db.get_deployer_status(scammer)
                self.assertTrue(is_bad)
                self.assertIn("serial_rugger", detail)

                ev_id = db.record_evidence(
                    chain="base",
                    token_address="0x4444444444444444444444444444444444444444",
                    attack_type="hard_rug",
                    deployer_address=scammer,
                    tx_hashes=["0x" + "a" * 64],
                )
                self.assertGreater(ev_id, 0)


if __name__ == "__main__":
    unittest.main()
