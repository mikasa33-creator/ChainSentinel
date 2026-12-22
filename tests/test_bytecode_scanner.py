import unittest

from src.security.contract_check import scan_evm_opcodes


class TestBytecodeScanner(unittest.TestCase):
    def test_detects_delegatecall_and_selfdestruct(self):
        # PUSH1 0x00, DELEGATECALL (0xF4), SELFDESTRUCT (0xFF)
        hits = scan_evm_opcodes("0x6000f4ff")
        self.assertEqual(hits["DELEGATECALL"], 1)
        self.assertEqual(hits["SELFDESTRUCT"], 1)
        self.assertEqual(hits["CALLCODE"], 0)

    def test_ignores_push_immediate_data(self):
        # PUSH2 0xF4FF, STOP (0x00) -> bukan opcode DELEGATECALL/SELFDESTRUCT nyata
        hits = scan_evm_opcodes("0x61f4ff00")
        self.assertEqual(hits["DELEGATECALL"], 0)
        self.assertEqual(hits["SELFDESTRUCT"], 0)

    def test_empty_bytecode(self):
        hits = scan_evm_opcodes("0x")
        self.assertEqual(hits["DELEGATECALL"], 0)
        self.assertEqual(hits["CALLCODE"], 0)
        self.assertEqual(hits["SELFDESTRUCT"], 0)


if __name__ == "__main__":
    unittest.main()
