# ChainSentinel

Radar keamanan aset kripto multi-chain untuk analisis kontrak, likuiditas, reputasi deployer, dan pencatatan bukti anti-scam.

> **Mode aman:** read-only dan shadow/paper mode. Proyek ini tidak meminta private key, seed phrase, atau melakukan transaksi on-chain.

## Fitur fondasi
- Adapter EVM dan pemantauan event pair baru (Base sebagai adapter awal).
- Pemeriksaan bytecode, ownership, opcode berisiko, dan likuiditas LP.
- Skor risiko dengan alasan yang dapat diaudit.
- Penyimpanan lokal SQLite dan format alert Telegram.
- Pelacakan alur dana sebagai alat dokumentasi bukti.
- Shadow tracker untuk menguji aturan tanpa dana sungguhan.

## Struktur
```
config/       konfigurasi chain dan alamat referensi
data/         database lokal (tidak di-commit)
docs/         checklist, roadmap, panduan tracing
src/alerts/   notifikasi console dan Telegram
src/chains/   adapter EVM dan stub Solana
src/core/     konfigurasi dan model data
src/security/ pemeriksaan kontrak, LP, bundler, dan scoring
src/shadow/   pencatatan simulasi/paper mode
src/storage/  SQLite
src/tracer/   pencatatan alur dana
tests/        unit tests
```

## Instalasi
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Menjalankan
```bash
python -m src.main --mode dry-run
python -m src.main --mode init-db
python -m src.main --mode monitor --chain base
python -m src.main --mode check --chain base --token 0xTOKEN_ADDRESS
```

Mode `monitor` dan `check` hanya membaca data publik melalui RPC. Jangan memasukkan kredensial wallet ke konfigurasi.

## Pengujian
```bash
python -m unittest discover -s tests -v
# atau
pytest -v
```

## Batasan dan keamanan
- Skor risiko adalah sinyal awal, bukan jaminan token aman atau penilaian investasi.
- Honeypot, pajak, proxy, dan bundler dapat berubah atau tidak terdeteksi oleh pemeriksaan sederhana.
- Jangan commit `.env`, private key, seed phrase, wallet export, atau database pribadi.
- Fitur eksekusi transaksi tetap nonaktif; pengembangan diarahkan ke monitoring, analisis, dan paper/shadow testing.

## Lisensi
MIT. Lihat [LICENSE](LICENSE).
