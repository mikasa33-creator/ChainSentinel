from __future__ import annotations

from src.core.models import HoneypotSimResult


def simulate_buy_sell_stub(token_address: str, pair_address: str, chain: str) -> HoneypotSimResult:
    """Kerangka Fase 2 untuk simulasi beli -> jual (eth_call / Tenderly / REVM).

    Rencana implementasi:
    1. Simulasi swap ETH/WETH -> Token pada state blok terbaru.
    2. Simulasi approve + swap Token -> ETH/WETH pada blok yang sama.
    3. Bandingkan output aktual vs harga teoritis pool untuk menghitung buy/sell tax.
    4. Tandai honeypot jika transaksi jual revert, out-of-gas trap, atau tax > threshold.
    """
    _ = (token_address, pair_address, chain)
    return HoneypotSimResult(simulated=False)
