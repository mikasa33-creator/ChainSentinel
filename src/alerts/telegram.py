from __future__ import annotations

import html
import time

import requests

from src.core.models import PairEvent, RiskLevel, SecurityReport

LEVEL_ICON = {
    RiskLevel.SAFE_WATCH: "🟢",
    RiskLevel.CAUTION: "🟡",
    RiskLevel.HIGH_RISK: "🟠",
    RiskLevel.CRITICAL: "🔴",
    RiskLevel.UNKNOWN: "⚪",
}


def format_pair_alert(
    event: PairEvent,
    report: SecurityReport,
    explorer_url: str = "https://basescan.org",
    dexscreener_slug: str = "base",
) -> str:
    safe_name = html.escape(event.token_name)
    safe_symbol = html.escape(event.token_symbol)
    icon = LEVEL_ICON.get(report.risk_level, "⚪")

    if not report.lp.is_quote_pair:
        reserve_txt = "Custom Pair"
    elif report.lp.quote_reserve is None:
        reserve_txt = "Gagal dibaca"
    else:
        reserve_txt = f"{report.lp.quote_reserve:.4f} {html.escape(report.lp.quote_symbol)}"

    if report.contract.owner_renounced is True:
        owner_txt = "Renounced (waspada fake renounce)"
    elif report.contract.owner_renounced is False and report.contract.owner_address:
        addr = report.contract.owner_address
        owner_txt = f"Aktif (<code>{html.escape(addr[:6])}...{html.escape(addr[-4:])}</code>)"
    else:
        owner_txt = "Tidak ada owner() standar"

    reasons_block = ""
    if report.reasons:
        items = "\n".join(f"  - {html.escape(r)}" for r in report.reasons)
        reasons_block = f"\n<b>Temuan:</b>\n{items}\n"

    return (
        f"{icon} <b>PAIR BARU ({html.escape(event.chain.upper())} / {html.escape(event.dex)})</b>\n"
        f"<b>Token:</b> {safe_name} ({safe_symbol})\n"
        f"<b>Block:</b> {event.block_number} | <b>Skor Risiko:</b> {report.risk_score}/100 "
        f"({html.escape(report.risk_level.value)})\n\n"
        f"<b>Cek Keamanan Awal:</b>\n"
        f"• LP Reserve: {reserve_txt}\n"
        f"• Status LP: {html.escape(report.lp.status_text)}\n"
        f"• Ownership: {owner_txt}\n"
        f"• DELEGATECALL: {'YA (Bahaya Proxy)' if report.contract.has_delegatecall else 'Tidak'}\n"
        f"• Tx Sender: <code>{html.escape(event.sender)}</code>\n"
        f"{reasons_block}\n"
        f"<b>Token CA:</b>\n<code>{html.escape(event.token_address)}</code>\n"
        f"<b>Pair LP:</b>\n<code>{html.escape(event.pair_address)}</code>\n\n"
        f'<a href="https://dexscreener.com/{dexscreener_slug}/{event.pair_address}">'
        "DexScreener</a> | "
        f'<a href="{explorer_url}/token/{event.token_address}">Explorer Token</a> | '
        f'<a href="{explorer_url}/tx/{event.tx_hash}">Lihat Tx</a>'
    )


class TelegramNotifier:
    """Pengirim alert Telegram ringan berbasis requests dengan proteksi HTTP 429."""

    def __init__(self, bot_token: str, chat_id: str) -> None:
        self.bot_token = bot_token.strip()
        self.chat_id = chat_id.strip()

    @property
    def configured(self) -> bool:
        return bool(self.bot_token and self.chat_id)

    def send_html(self, message: str) -> bool:
        if not self.configured:
            return False
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        try:
            resp = requests.post(url, json=payload, timeout=10)
            if resp.status_code == 429:
                retry_after = resp.json().get("parameters", {}).get("retry_after", 3)
                time.sleep(retry_after)
                resp = requests.post(url, json=payload, timeout=10)
            if not resp.ok:
                print(f"[Telegram] Gagal ({resp.status_code}): {resp.text}")
                return False
            return True
        except requests.RequestException as exc:
            print(f"[Telegram] Error koneksi: {exc}")
            return False
