# Panduan Pelacakan Dana Rug Pull (Basescan / EVM Explorer)

1. **Identifikasi Wallet Deployer:** Tempel Token CA di `basescan.org`, cek *Contract Creator*, serta pengirim transaksi `PairCreated` dan `addLiquidity`.
2. **Temukan Transaksi Penarikan / Dump:** Periksa tab *Transactions* (`removeLiquidity`), **Internal Transactions** (ETH yang keluar lewat kontrak/router), dan *Token Transfers (ERC-20)*.
3. **Forward Tracing (Ke Depan):** Ikuti aliran keluar (*OUT*) satu *hop* demi satu *hop*. Waspadai pola *split-and-consolidate*, *peeling chain*, dan *swap* perantara.
4. **Lompatan Bridge:** Jika dana masuk kontrak *bridge* (Across, Stargate, Hop, LI.FI, official bridge), buka detail transaksi untuk menemukan jaringan tujuan dan lanjutkan pelacakan di explorer jaringan tersebut.
5. **Bedakan CEX Deposit Address vs Hot Wallet:**
   - **Alamat A (Deposit Address):** Biasanya tanpa label, riwayat sedikit, menyapu (*sweep*) dana dalam hitungan menit/jam ke Hot Wallet → **bukti terkuat untuk dilaporkan**.
   - **Alamat B (Hot Wallet CEX):** Berlabel resmi (Binance, Coinbase, OKX, Bybit, dll.), ratusan ribu transaksi → **jangan dimasukkan ke blacklist lokal**.
6. **Backward Tracing (Ke Belakang):** Periksa pengirim dana gas pertama (*Funded By*) milik deployer dan bundler utama untuk mengungkap *wallet splitter* / sindikat *serial rugger*.

## Format Bukti Pelaporan (Basescan / Chainabuse)
- Token CA & Pair LP
- Rantai alamat: `Funding Wallet -> Deployer -> Hop 1, 2... -> CEX Deposit Address`
- Tx hash bukti utama (penarikan LP/dump, kirim ke deposit address, sweep ke Hot Wallet)
- Ringkasan aset, nominal, nama CEX tujuan, dan waktu (UTC)
