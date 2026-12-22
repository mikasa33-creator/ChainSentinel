# Roadmap Pengembangan ChainSentinel

## Fase 1 — Observability & Shadow Mode (Prioritas Sekarang)
- Jalankan pemantauan `PairCreated` Base murni *read-only*.
- Simpan seluruh event ke SQLite lokal dan kumpulkan data re-check LP (30 detik & 10 menit).
- Uji akurasi aturan filter selama 1–2 minggu untuk mengukur *false positive* dan *false negative*.
- Bangun daftar blacklist *deployer* & *funding wallet* dari kasus nyata.

## Fase 2 — Simulasi & Deteksi Lanjutan
- Integrasikan `eth_call` state override atau Tenderly Simulation API untuk *honeypot* & pajak aktual.
- Aktifkan modul deteksi *same-block bundler*, *hidden mint*, dan rasio *wash trading*.
- Evaluasi migrasi listener HTTP ke WebSocket (`wss://`) untuk mengurangi latensi.

## Fase 3 — Multi-Chain Expansion
- Aktifkan adapter EVM lain (Ethereum, BSC, Arbitrum) lewat `config/chains.json`.
- Bangun adapter Solana (`src/chains/solana_stub.py`) menggunakan Geyser gRPC + cek *Mint/Freeze Authority* & Token-2022.

## Fase 4 — Eksekusi Aman (Opsional & Terpisah)
- Hanya dipertimbangkan jika akurasi *shadow mode* sudah terbukti konsisten.
- Wajib memakai *private RPC / MEV protection* (Flashbots / MEV Blocker / Jito) dan batas risiko harian ketat.
- Evaluasi migrasi jalur panas (*hot path*) ke Rust (`alloy-rs` + `REVM`) bila membutuhkan latensi sub-detik.
