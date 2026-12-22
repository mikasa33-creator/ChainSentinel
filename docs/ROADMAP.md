# Roadmap ChainSentinel

## Fase 1 — Observability dan Shadow Mode
- Monitor event pair Base secara read-only.
- Simpan event dan hasil analisis ke SQLite.
- Evaluasi false positive dan false negative.
- Kembangkan reputasi deployer berdasarkan bukti yang dapat diverifikasi.
- Uji strategi hanya melalui paper/shadow tracking tanpa transaksi sungguhan.

## Fase 2 — Analisis Lanjutan
- Tingkatkan simulasi honeypot melalui sumber simulasi yang dapat diverifikasi.
- Deteksi pola bundler, hidden mint, dan wash trading dengan label confidence.
- Tambahkan WebSocket sebagai opsi listener.

## Fase 3 — Multi-chain
- Perluas adapter EVM ke jaringan lain.
- Implementasikan adapter Solana untuk pemeriksaan authority dan metadata token.

## Prinsip
Monitoring dan analisis tetap read-only. Tidak menyimpan private key atau seed phrase, dan tidak mengeksekusi transaksi otomatis.
