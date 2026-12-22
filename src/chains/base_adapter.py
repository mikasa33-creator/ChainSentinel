from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterator

from src.core.models import PairEvent


class ChainAdapter(ABC):
    """Interface standar agar core engine tetap chain-agnostic."""

    chain_name: str

    @abstractmethod
    def connect(self) -> None:
        """Membuka koneksi ke RPC / gRPC jaringan."""

    @abstractmethod
    def get_latest_block(self) -> int:
        """Mengembalikan nomor blok/slot terbaru."""

    @abstractmethod
    def stream_new_pairs(self, poll_interval: float = 2.0) -> Iterator[PairEvent]:
        """Yield event token/pair baru dalam format PairEvent standar."""
