from __future__ import annotations

from src.chains.evm_abis import ERC20_MINIMAL_ABI
from src.core.models import ContractCheckResult

ZERO_ADDRESS = "0x0000000000000000000000000000000000000000"

# Opcode EVM berbahaya yang perlu diawasi
OP_CALLCODE = 0xF2
OP_DELEGATECALL = 0xF4
OP_SELFDESTRUCT = 0xFF
TARGET_OPCODES = {
    OP_CALLCODE: "CALLCODE",
    OP_DELEGATECALL: "DELEGATECALL",
    OP_SELFDESTRUCT: "SELFDESTRUCT",
}


def scan_evm_opcodes(bytecode: bytes | str) -> dict[str, int]:
    """Memindai opcode EVM dengan melewati data literal PUSH1..PUSH32.

    Catatan: bytecode Solidity biasanya diakhiri metadata CBOR sehingga sesekali
    bisa menimbulkan false positive; hasil tetap perlu dikonfirmasi ulang bila
    terdeteksi pada bagian paling akhir kontrak.
    """
    if isinstance(bytecode, str):
        cleaned = bytecode[2:] if bytecode.startswith(("0x", "0X")) else bytecode
        raw = bytes.fromhex(cleaned) if cleaned else b""
    else:
        raw = bytecode

    hits: dict[str, int] = {name: 0 for name in TARGET_OPCODES.values()}
    idx = 0
    length = len(raw)

    while idx < length:
        op = raw[idx]
        if op in TARGET_OPCODES:
            hits[TARGET_OPCODES[op]] += 1
        # PUSH1 (0x60) .. PUSH32 (0x7F) diikuti 1..32 byte immediate data
        if 0x60 <= op <= 0x7F:
            push_size = op - 0x5F
            idx += 1 + push_size
        else:
            idx += 1

    return hits


def check_evm_contract(w3, token_address: str) -> ContractCheckResult:
    """Pemeriksaan on-chain dasar: keberadaan bytecode, opcode berisiko, dan owner()."""
    from web3 import Web3

    checksum_addr = Web3.to_checksum_address(token_address)
    result = ContractCheckResult()

    try:
        code = bytes(w3.eth.get_code(checksum_addr))
    except Exception as exc:
        result.flags.append(f"CONTRACT_CODE_READ_ERROR:{exc.__class__.__name__}")
        return result

    result.bytecode_size = len(code)
    if len(code) == 0:
        result.is_contract = False
        result.flags.append("NOT_A_CONTRACT")
        return result

    hits = scan_evm_opcodes(code)
    result.opcode_hits = hits
    if hits["DELEGATECALL"] > 0:
        result.has_delegatecall = True
        result.flags.append("HAS_DELEGATECALL_PROXY_RISK")
    if hits["CALLCODE"] > 0:
        result.has_callcode = True
        result.flags.append("HAS_CALLCODE_RISK")
    if hits["SELFDESTRUCT"] > 0:
        result.has_selfdestruct = True
        result.flags.append("HAS_SELFDESTRUCT_RISK")

    token = w3.eth.contract(address=checksum_addr, abi=ERC20_MINIMAL_ABI)
    try:
        owner = token.functions.owner().call()
        result.owner_address = owner
        result.owner_renounced = owner.lower() == ZERO_ADDRESS.lower()
        if not result.owner_renounced:
            result.flags.append("OWNER_ACTIVE")
    except Exception:
        result.owner_address = None
        result.owner_renounced = None
        result.flags.append("NO_STANDARD_OWNER_FN")

    return result
