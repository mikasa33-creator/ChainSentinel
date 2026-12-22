from __future__ import annotations

import time
from typing import Iterator

from src.chains.base_adapter import ChainAdapter
from src.chains.evm_abis import ERC20_MINIMAL_ABI, UNISWAP_V2_FACTORY_ABI
from src.core.models import PairEvent


class BaseUniswapV2Adapter(ChainAdapter):
    """Adapter read-only untuk memantau event PairCreated Uniswap V2 di jaringan EVM."""

    def __init__(
        self,
        chain_name: str,
        rpc_url: str,
        factory_address: str,
        wrapped_native: str,
        dex_name: str = "uniswap_v2",
    ) -> None:
        self.chain_name = chain_name
        self.rpc_url = rpc_url
        self.factory_address = factory_address
        self.wrapped_native = wrapped_native
        self.dex_name = dex_name
        self.w3 = None
        self.factory = None

    def connect(self) -> None:
        from web3 import Web3

        if not self.rpc_url:
            raise ValueError(f"RPC URL untuk chain '{self.chain_name}' belum diisi.")
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError(f"Gagal terhubung ke RPC {self.chain_name}: {self.rpc_url}")

        self.factory_address = Web3.to_checksum_address(self.factory_address)
        self.wrapped_native = Web3.to_checksum_address(self.wrapped_native)
        self.factory = self.w3.eth.contract(
            address=self.factory_address,
            abi=UNISWAP_V2_FACTORY_ABI,
        )

    def get_latest_block(self) -> int:
        if self.w3 is None:
            raise RuntimeError("Adapter belum terhubung. Panggil connect() terlebih dahulu.")
        return int(self.w3.eth.block_number)

    def get_token_metadata(self, token_address: str) -> tuple[str, str]:
        assert self.w3 is not None
        token = self.w3.eth.contract(address=token_address, abi=ERC20_MINIMAL_ABI)
        try:
            name = str(token.functions.name().call())
        except Exception:
            name = "Unknown"
        try:
            symbol = str(token.functions.symbol().call())
        except Exception:
            symbol = "UNK"
        return name, symbol

    def stream_new_pairs(self, poll_interval: float = 2.0) -> Iterator[PairEvent]:
        if self.w3 is None or self.factory is None:
            self.connect()
        assert self.w3 is not None and self.factory is not None

        last_block = self.get_latest_block()
        while True:
            try:
                current_block = self.get_latest_block()
                if current_block > last_block:
                    # web3.py v7+ menggunakan snake_case (from_block / to_block)
                    events = self.factory.events.PairCreated.get_logs(
                        from_block=last_block + 1,
                        to_block=current_block,
                    )
                    for event in events:
                        args = event["args"]
                        token0 = args["token0"]
                        token1 = args["token1"]
                        pair_address = args["pair"]

                        token_is_token0 = token0.lower() != self.wrapped_native.lower()
                        new_token = token0 if token_is_token0 else token1
                        quote_token = token1 if token_is_token0 else token0

                        raw_hash = event["transactionHash"].hex()
                        tx_hash = raw_hash if raw_hash.startswith("0x") else f"0x{raw_hash}"

                        try:
                            tx = self.w3.eth.get_transaction(event["transactionHash"])
                            sender = tx["from"]
                        except Exception:
                            sender = "Unknown"

                        name, symbol = self.get_token_metadata(new_token)

                        yield PairEvent(
                            chain=self.chain_name,
                            dex=self.dex_name,
                            block_number=int(event["blockNumber"]),
                            tx_hash=tx_hash,
                            sender=sender,
                            token_address=new_token,
                            quote_address=quote_token,
                            pair_address=pair_address,
                            token_is_token0=token_is_token0,
                            token_name=name,
                            token_symbol=symbol,
                        )
                    last_block = current_block
            except Exception as exc:
                print(f"[Warning:{self.chain_name}] Error polling PairCreated: {exc}")
            time.sleep(poll_interval)
