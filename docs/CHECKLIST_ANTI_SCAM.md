# Checklist Teknis Anti Rug Pull, Honeypot & Dev Bundler

## 1. Honeypot & Pajak Tersembunyi
- [x] Simulasi beli & jual berhasil (tidak *revert*) dalam 1 blok yang sama
- [x] Buy & sell tax di bawah ambang aman (< 5–10%)
- [x] Tidak ada fungsi blacklist / whitelist aktif
- [x] Tidak ada cooldown / maxTx / maxSell trap

> **Waspada varian licik:** *delayed honeypot* (baru aktif setelah N pembeli/menit), *fake renounce* (variabel admin lain tersembunyi), dan *gas-guzzling trap*.

## 2. Rug Pull & Likuiditas (LP)
- [ ] LP sudah di-*burn* (95%+) atau di-*lock* di *locker* tepercaya (cek durasi & kontrak locker)
- [ ] Rasio likuiditas vs market cap sehat (bukan LP tipis rawan *drained*)
- [ ] Solana: `mintAuthority == null`, `freezeAuthority == null`, cek ekstensi Token-2022 (*Transfer Fee*, *Permanent Delegate*, *Transfer Hook*)

## 3. Izin Kontrak & Celah Keamanan
- [ ] EVM: `owner()` sudah *renounced* (`0x000...000`) — tetap periksa *admin* alternatif
- [ ] Bebas dari proxy / upgradeable (`DELEGATECALL` / `CALLCODE`)
- [ ] Tidak ada *hidden minting* atau *silent balance modifier* (tanpa event `Transfer`)

## 4. Dev Bundler & Insider Wallet (Paling Krusial!)
- [ ] Cek pembelian di blok/slot yang sama dengan `addLiquidity` (bendera merah jika >15–20% suplai)
- [ ] Lacak sumber dana Top 10 holder (*wallet splitter* / *disperse* / penarikan acak CEX)
- [ ] Distribusi suplai wajar (di luar DEX pool & burn, idealnya <3–5% per wallet)
- [ ] Reputasi & umur wallet deployer (bandingkan dengan database blacklist lokal)

## 5. Rekayasa Grafik & Jebakan Khusus Bot
- [ ] Rasio *unique buyer* vs *repeat wallet* (deteksi *wash trading*)
- [ ] Cek duplikat nama/simbol (*clone/vampire token*)
- [ ] Pertimbangkan jeda masuk 10–30 detik di fase Shadow Mode untuk menyaring *dump* detik awal
