from __future__ import annotations

from src.chains.evm_abis import UNISWAP_V2_PAIR_ABI
from src.core.models import LPCheckResult

DEFAULT_BURN_ADDRESSES = (
    "0x0000000000000000000000000000000000000000",
    "0x000000000000000000000000000000000000dEaD",
)


def check_v2_lp(
    w3,
    pair_address: str,
    quote_address: str,
    token_is_token0: bool,
    wrapped_native: str,
    quote_symbol: str = "WETH",
    burn_addresses: tuple[str, ...] = DEFAULT_BURN_ADDRESSES,
) -> LPCheckResult:
    """Memeriksa cadangan quote token (mis. WETH) dan persentase burn LP."""
    from web3 import Web3

    result = LPCheckResult(
        is_quote_pair=(quote_address.lower() == wrapped_native.lower()),
        quote_symbol=quote_symbol,
    )
    pair = w3.eth.contract(
        address=Web3.to_checksum_address(pair_address),
        abi=UNISWAP_V2_PAIR_ABI,
    )

    if result.is_quote_pair:
        try:
            reserve0, reserve1, _ = pair.functions.getReserves().call()
            quote_wei = reserve1 if token_is_token0 else reserve0
            result.quote_reserve = float(w3.from_wei(quote_wei, "ether"))
            if result.quote_reserve == 0:
                result.flags.append("LP_EMPTY_RESERVE")
        except Exception:
            result.flags.append("LP_RESERVE_READ_ERROR")
    else:
        result.flags.append("NON_WRAPPED_NATIVE_PAIR")

    try:
        total_supply = int(pair.functions.totalSupply().call())
        result.lp_total_supply = total_supply
        if total_supply == 0:
            result.status_text = "LP kosong (likuiditas belum ditambahkan)"
            result.flags.append("LP_ZERO_SUPPLY")
            return result

        burned = 0
        for addr in burn_addresses:
            burned += int(pair.functions.balanceOf(Web3.to_checksum_address(addr)).call())
        burn_pct = (burned / total_supply) * 100.0
        result.lp_burn_percent = burn_pct

        if burn_pct >= 95.0:
            result.status_text = f"LP Burned {burn_pct:.1f}%"
        elif burn_pct > 0:
            result.status_text = f"LP Burned sebagian ({burn_pct:.1f}%) - rawan partial rug"
            result.flags.append("LP_PARTIAL_BURN")
        else:
            result.status_text = "LP 0% burned (cek locker / rawan hard rug)"
            result.flags.append("LP_NOT_BURNED")
    except Exception:
        result.status_text = "Gagal membaca status LP"
        result.flags.append("LP_STATUS_READ_ERROR")

    return result
