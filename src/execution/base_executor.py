from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExecutionIntent:
    chain: str
    token_address: str
    pair_address: str
    amount_in_wei: int
    max_slippage_bps: int


class BaseExecutor:
    """Stub modul eksekusi (SENGAJA DINONAKTIFKAN pada kerangka awal).

    Jangan aktifkan sebelum:
    1. Akurasi Shadow Mode teruji minimal 1-2 minggu.
    2. Simulasi honeypot & deteksi bundler aktif.
    3. Jalur private RPC / MEV protection (Flashbots / MEV Blocker / Jito) siap.
    """

    def __init__(self, enabled: bool = False) -> None:
        self.enabled = enabled

    def submit_buy(self, intent: ExecutionIntent) -> None:
        _ = intent
        if not self.enabled:
            raise RuntimeError(
                "Modul eksekusi sengaja dinonaktifkan (mode read-only / shadow mode)."
            )
        raise NotImplementedError("Eksekusi otomatis belum diimplementasikan.")
