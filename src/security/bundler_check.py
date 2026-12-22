from __future__ import annotations

from src.core.models import BundlerCheckResult


def check_same_block_bundler_stub(
    pair_address: str,
    creation_block: int,
    chain: str,
) -> BundlerCheckResult:
    """Kerangka Fase 2 untuk mendeteksi same-block bundler & wallet splitter.

    Rencana implementasi:
    1. Ambil seluruh log Transfer/Swap pada blok `creation_block` (+1/+2 blok pertama).
    2. Hitung persentase suplai yang diborong wallet non-pool di blok pembukaan.
    3. Hitung rasio unique buyers vs repeat wallets untuk mendeteksi wash trading.
    4. Cek sumber gas awal Top 10 holder untuk mengungkap cluster wallet splitter.
    """
    _ = (pair_address, creation_block, chain)
    return BundlerCheckResult(checked=False)
