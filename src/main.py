from __future__ import annotations

import argparse
import time

from src.alerts.console import print_pair_report
from src.alerts.telegram import TelegramNotifier, format_pair_alert
from src.chains.base_evm import BaseUniswapV2Adapter
from src.core.config import load_config
from src.core.models import (
    ContractCheckResult,
    LPCheckResult,
    PairEvent,
)
from src.security.bundler_check import check_same_block_bundler_stub
from src.security.contract_check import check_evm_contract
from src.security.honeypot_sim import simulate_buy_sell_stub
from src.security.lp_check import check_v2_lp
from src.security.scoring import calculate_risk_report
from src.storage.db import SentinelDB


def run_dry_run() -> None:
    cfg = load_config()
    sample_event = PairEvent(
        chain=cfg.active_chain,
        dex="uniswap_v2",
        block_number=12345678,
        tx_hash="0x" + "a" * 64,
        sender="0x" + "1" * 40,
        token_address="0x" + "2" * 40,
        quote_address=cfg.get_chain_config()["wrapped_native"],
        pair_address="0x" + "3" * 40,
        token_is_token0=True,
        token_name="Sample Radar Token",
        token_symbol="SRT",
    )
    sample_lp = LPCheckResult(
        is_quote_pair=True,
        quote_symbol="WETH",
        quote_reserve=0.0,
        lp_burn_percent=0.0,
        status_text="LP 0% burned (simulasi dry-run)",
        flags=["LP_NOT_BURNED", "LP_EMPTY_RESERVE"],
    )
    sample_contract = ContractCheckResult(
        is_contract=True,
        owner_renounced=False,
        owner_address="0x" + "1" * 40,
        bytecode_size=1200,
        has_delegatecall=True,
        opcode_hits={"CALLCODE": 0, "DELEGATECALL": 1, "SELFDESTRUCT": 0},
        flags=["HAS_DELEGATECALL_PROXY_RISK", "OWNER_ACTIVE"],
    )
    report = calculate_risk_report(
        token_address=sample_event.token_address,
        pair_address=sample_event.pair_address,
        chain=sample_event.chain,
        lp=sample_lp,
        contract=sample_contract,
        honeypot=simulate_buy_sell_stub(
            sample_event.token_address, sample_event.pair_address, sample_event.chain
        ),
        bundler=check_same_block_bundler_stub(
            sample_event.pair_address, sample_event.block_number, sample_event.chain
        ),
    )
    print("[DRY-RUN] Verifikasi kerangka ChainSentinel berhasil (tanpa RPC / Telegram).")
    print_pair_report(sample_event, report)


def run_init_db() -> None:
    cfg = load_config()
    with SentinelDB(cfg.sqlite_db_path):
        print(f"Database SQLite siap di: {cfg.sqlite_db_path}")


def run_single_check(chain_name: str, token_address: str) -> None:
    cfg = load_config()
    chain_cfg = cfg.get_chain_config(chain_name)
    if chain_cfg["type"] != "evm":
        raise NotImplementedError(f"Check cepat belum mendukung chain tipe '{chain_cfg['type']}'.")

    from web3 import Web3

    rpc_url = cfg.get_rpc_url(chain_name)
    w3 = Web3(Web3.HTTPProvider(rpc_url))
    if not w3.is_connected():
        raise ConnectionError(f"Gagal terhubung ke RPC {chain_name}: {rpc_url}")

    result = check_evm_contract(w3, token_address)
    print(f"Token       : {token_address}")
    print(f"Is Contract : {result.is_contract} ({result.bytecode_size} bytes)")
    print(f"Owner       : {result.owner_address} (renounced={result.owner_renounced})")
    print(f"Opcode Hits : {result.opcode_hits}")
    print(f"Flags       : {result.flags}")


def run_monitor(chain_name: str) -> None:
    cfg = load_config()
    chain_cfg = cfg.get_chain_config(chain_name)
    if chain_cfg["type"] != "evm":
        raise NotImplementedError(f"Monitor belum mendukung chain tipe '{chain_cfg['type']}'.")

    factory_addr = next(iter(chain_cfg["dex_factories"].values()), "")
    dex_name = next(iter(chain_cfg["dex_factories"].keys()), "uniswap_v2")
    rpc_url = cfg.get_rpc_url(chain_name)

    adapter = BaseUniswapV2Adapter(
        chain_name=chain_name,
        rpc_url=rpc_url,
        factory_address=factory_addr,
        wrapped_native=chain_cfg["wrapped_native"],
        dex_name=dex_name,
    )
    adapter.connect()
    print(
        f"Terhubung ke {chain_cfg['name']}! Block saat ini: {adapter.get_latest_block()} "
        f"(Read-Only Mode)"
    )

    notifier = TelegramNotifier(cfg.telegram_bot_token, cfg.telegram_chat_id)
    if notifier.configured:
        notifier.send_html(f"✅ <b>ChainSentinel radar aktif di {chain_cfg['name']}.</b>")
    else:
        print("[Info] Telegram belum dikonfigurasi — alert dicetak ke terminal saja.")

    burn_addrs = tuple(cfg.known_addresses["burn_addresses"])

    with SentinelDB(cfg.sqlite_db_path) as db:
        for event in adapter.stream_new_pairs(poll_interval=cfg.poll_interval_seconds):
            lp_res = check_v2_lp(
                w3=adapter.w3,
                pair_address=event.pair_address,
                quote_address=event.quote_address,
                token_is_token0=event.token_is_token0,
                wrapped_native=chain_cfg["wrapped_native"],
                quote_symbol=chain_cfg["wrapped_symbol"],
                burn_addresses=burn_addrs,
            )

            if cfg.min_weth_reserve > 0 and (
                lp_res.quote_reserve is None or lp_res.quote_reserve < cfg.min_weth_reserve
            ):
                continue

            contract_res = check_evm_contract(adapter.w3, event.token_address)
            is_bad, bad_note = db.get_deployer_status(event.sender)

            report = calculate_risk_report(
                token_address=event.token_address,
                pair_address=event.pair_address,
                chain=event.chain,
                lp=lp_res,
                contract=contract_res,
                honeypot=simulate_buy_sell_stub(
                    event.token_address, event.pair_address, event.chain
                ),
                bundler=check_same_block_bundler_stub(
                    event.pair_address, event.block_number, event.chain
                ),
                deployer_blacklisted=is_bad,
                deployer_note=bad_note,
                max_safe_tax_percent=cfg.max_safe_tax_percent,
                max_bundler_supply_percent=cfg.max_bundler_supply_percent,
            )

            db.record_pair(event, report)
            print_pair_report(event, report)

            if notifier.configured:
                msg = format_pair_alert(
                    event=event,
                    report=report,
                    explorer_url=chain_cfg["explorer_url"],
                    dexscreener_slug=chain_cfg["dexscreener_slug"],
                )
                notifier.send_html(msg)
                time.sleep(0.5)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chain-sentinel",
        description="ChainSentinel — Radar keamanan token multi-chain (read-only).",
    )
    parser.add_argument(
        "--mode",
        choices=["dry-run", "init-db", "monitor", "check"],
        default="dry-run",
        help="Mode eksekusi (default: dry-run).",
    )
    parser.add_argument(
        "--chain",
        default="base",
        help="Nama chain dari config/chains.json (default: base).",
    )
    parser.add_argument(
        "--token",
        default="",
        help="Alamat kontrak token untuk --mode check.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.mode == "dry-run":
        run_dry_run()
    elif args.mode == "init-db":
        run_init_db()
    elif args.mode == "monitor":
        run_monitor(args.chain)
    elif args.mode == "check":
        if not args.token:
            parser.error("--mode check membutuhkan argumen --token 0x...")
        run_single_check(args.chain, args.token)


if __name__ == "__main__":
    main()
