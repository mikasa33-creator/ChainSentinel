from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class EvidenceBundle:
    chain: str
    token_address: str
    pair_address: str
    deployer_address: str
    funding_wallet: str = ""
    intermediate_hops: list[str] = field(default_factory=list)
    cex_deposit_address: str = ""
    cex_name: str = ""
    key_tx_hashes: list[str] = field(default_factory=list)
    notes: str = ""

    def to_markdown(self) -> str:
        hops = " -> ".join(self.intermediate_hops) if self.intermediate_hops else "(tidak ada)"
        tx_lines = "\n".join(f"- `{h}`" for h in self.key_tx_hashes) or "- (belum dicatat)"
        return (
            f"### Ringkasan Bukti On-Chain ({self.chain.upper()})\n"
            f"- **Token CA:** `{self.token_address}`\n"
            f"- **Pair LP:** `{self.pair_address}`\n"
            f"- **Funding Wallet:** `{self.funding_wallet or 'TBD'}`\n"
            f"- **Deployer:** `{self.deployer_address}`\n"
            f"- **Hops Perantara:** {hops}\n"
            f"- **CEX Deposit Address:** `{self.cex_deposit_address or 'TBD'}` "
            f"({self.cex_name or 'unknown'})\n"
            f"- **Tx Hash Utama:**\n{tx_lines}\n"
            f"- **Catatan:** {self.notes}\n"
        )


def fetch_first_funder_stub(address: str, chain: str, explorer_api_key: str) -> str | None:
    """Kerangka untuk melacak pengirim gas pertama lewat API Explorer (mis. Basescan).

    Diimplementasikan pada tahap berikutnya dengan mematuhi rate limit API explorer.
    """
    _ = (address, chain, explorer_api_key)
    return None
