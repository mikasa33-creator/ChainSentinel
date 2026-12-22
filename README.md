# ChainSentinel

Kerangka proyek modular Python untuk membangun **radar keamanan kripto multi-chain**, **filter anti-dev jahat** (honeypot, rug pull, proxy/backdoor, same-block bundler), **pelacakan reputasi deployer lokal**, dan pondasi **shadow mode (paper trading)** sebelum menyentuh tahap eksekusi otomatis.

> **Status default: Read-Only & Shadow Mode.**  
> Tidak ada modul yang meminta *private key* atau melakukan transaksi beli/jual secara otomatis (`EXECUTION_ENABLED=false`).

## Arsitektur Modular

```text
chain-sentinel/
├── .github/
│   ├── workflows/ci.yml              # Cek sintaks, ruff lint, dan pytest otomatis
│   └── ISSUE_TEMPLATE/scam_report.md # Template arsip kasus rug pull/honeypot
├── config/
│   ├── chains.json                   # Registry konfigurasi multi-chain (Base, ETH, BSC, Solana)
│   └── known_addresses.json          # Alamat burn & daftar referensi locker
├── data/                             # Lokasi database SQLite lokal (diabaikan oleh git)
├── docs/
│   ├── CHECKLIST_ANTI_SCAM.md        # Checklist teknis anti rug pull/honeypot/bundler
│   ├── ROADMAP.md                    # Tahapan pengembangan aman dari Shadow Mode ke produksi
│   └── TRACING_GUIDE.md              # Panduan melacak alur dana dev rug pull ke CEX
├── logs/                             # Lokasi log runtime (diabaikan oleh git)
├── src/
│   ├── main.py                       # Entrypoint CLI (dry-run, init-db, monitor, check)
│   ├── alerts/
│   │   ├── console.py                # Output alert ke terminal
│   │   └── telegram.py               # Notifier Telegram Bot API (HTML escape + retry 429)
│   ├── chains/
│   │   ├── base_adapter.py           # Interface abstrak chain-agnostic
│   │   ├── base_evm.py               # Adapter aktif: monitor PairCreated Uniswap V2 (Base)
│   │   ├── evm_abis.py               # ABI minimal (Factory, ERC20, Pair)
│   │   └── solana_stub.py            # Kerangka ekspansi Solana (Geyser gRPC / SPL / Token-2022)
│   ├── core/
│   │   ├── config.py                 # Loader .env & registry konfigurasi
│   │   └── models.py                 # Dataclass standar lintas jaringan
│   ├── execution/
│   │   ├── base_executor.py          # Stub eksekusi (sengaja dinonaktifkan)
│   │   └── README.md                 # Catatan proteksi MEV & syarat aktivasi
│   ├── security/
│   │   ├── bundler_check.py          # Kerangka deteksi same-block bundling & wallet splitter
│   │   ├── contract_check.py         # Cek owner() & disassembler opcode EVM (DELEGATECALL/SELFDESTRUCT)
│   │   ├── honeypot_sim.py           # Kerangka simulasi beli-jual (eth_call / Tenderly / REVM)
│   │   ├── lp_check.py               # Cek cadangan WETH & persentase burn LP
│   │   └── scoring.py                # Agregasi skor risiko & alasan peringatan
│   ├── shadow/
│   │   └── tracker.py                # Antrean re-check LP (30 detik) & kerangka paper trading
│   ├── storage/
│   │   └── db.py                     # Database SQLite: pairs, deployers, whitelist, evidence
│   └── tracer/
│       └── flow_tracer.py            # Kerangka backward/forward tracing & ekspor bukti laporan
└── tests/                            # Unit test tanpa butuh koneksi RPC/Telegram
```

## Cara Upload ke GitHub

1. Ekstrak file ZIP ini di perangkatmu.
2. **Via GitHub Web UI:**
   - Buat repository baru (kosong, jangan centang README/gitignore).
   - Klik **Upload files**, lalu seret seluruh **isi folder `chain-sentinel/`** (bukan folder luarnya). Pastikan file tersembunyi seperti `.gitignore`, `.env.example`, dan folder `.github/` ikut terunggah.
3. **Via Git CLI (Linux / Termux):**
   ```bash
   cd chain-sentinel
   git init -b main
   git add .
   git commit -m "chore: initial ChainSentinel modular scaffold"
   git remote add origin https://github.com/USERNAME/REPO_KAMU.git
   git push -u origin main
   ```

## Instalasi & Uji Coba Lokal

```bash
python3 -m venv .venv
source .venv/bin/activate   # di Termux tanpa venv boleh langsung pip install
pip install -r requirements.txt

cp .env.example .env
# Edit .env (gunakan `nano .env`) jika ingin menghubungkan Telegram

# 1. Uji kerangka tanpa internet/RPC/Telegram
python3 -m src.main --mode dry-run

# 2. Inisialisasi database SQLite lokal
python3 -m src.main --mode init-db

# 3. Pantau PairCreated Uniswap V2 di Base (read-only)
python3 -m src.main --mode monitor --chain base

# 4. Cek cepat bytecode & owner satu kontrak token di Base
python3 -m src.main --mode check --chain base --token 0xALAMAT_TOKEN_CA
```

## Menjalankan Unit Test

```bash
python3 -m unittest discover -s tests -v
# atau jika pytest sudah terinstal:
pytest -v
```

## Peringatan Keamanan

- **Jangan pernah** mengunggah file `.env`, *private key*, *seed phrase*, atau file database berisi catatan sensitif ke repository publik.
- Pemeriksaan awal (`lp_check`, `owner()`, pemindai *opcode*) **bukan jaminan koin aman**. Modus *soft rug* seperti *same-block bundler*, *fake renounce*, *delayed honeypot*, dan *wash trading* tetap dapat lolos dari pengecekan dasar.
- Proyek ini ditujukan untuk riset teknis, audit keamanan *on-chain*, dan perlindungan dari koin penipuan — bukan saran finansial.
