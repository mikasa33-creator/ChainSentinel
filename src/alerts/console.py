from __future__ import annotations

from src.core.models import PairEvent, SecurityReport


def print_pair_report(event: PairEvent, report: SecurityReport) -> None:
    print("=" * 64)
    print(f"[{report.risk_level.value} | Skor {report.risk_score}/100] Block {event.block_number}")
    print(f"Token   : {event.token_name} ({event.token_symbol})")
    print(f"CA      : {event.token_address}")
    print(f"Pair LP : {event.pair_address}")
    print(f"Sender  : {event.sender}")
    print(f"LP      : {report.lp.status_text} | Reserve={report.lp.quote_reserve}")
    print(f"Opcode  : {report.contract.opcode_hits}")
    if report.reasons:
        print("Temuan  :")
        for reason in report.reasons:
            print(f"  - {reason}")
    print("=" * 64)
