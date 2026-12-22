from __future__ import annotations

from typing import Iterator

from src.chains.base_adapter import ChainAdapter
from src.core.models import PairEvent


class SolanaAdapterStub(ChainAdapter):
    """Placeholder ekspansi Solana (Fase 3).

    Rencana implementasi:
    - Stream pool baru Raydium / Pump.fun / Meteora via Geyser gRPC (Yellowstone).
    - Validasi Mint Authority == None & Freeze Authority == None.
    - Deteksi ekstensi Token-2022 berbahaya (Transfer Fee, Permanent Delegate, Transfer Hook).
    """

    chain_name = "solana"

    def connect(self) -> None:
        raise NotImplementedError("Adapter Solana belum diimplementasikan (Fase 3).")

    def get_latest_block(self) -> int:
        raise NotImplementedError("Adapter Solana belum diimplementasikan (Fase 3).")

    def stream_new_pairs(self, poll_interval: float = 0.4) -> Iterator[PairEvent]:
        raise NotImplementedError("Adapter Solana belum diimplementasikan (Fase 3).")
