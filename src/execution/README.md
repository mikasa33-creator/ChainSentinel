# Modul Eksekusi (Nonaktif Secara Default)

Folder ini sengaja hanya berisi *stub* (`base_executor.py`).  
Prinsip desain ChainSentinel: **akurasi filter & data Shadow Mode wajib matang terlebih dahulu** sebelum satu transaksi nyata pun dikirim.

Checklist syarat sebelum mengisi folder ini:
- [ ] Hasil paper trading 1–2 minggu menunjukkan *false negative* (scam lolos) sangat rendah.
- [ ] Simulasi beli-jual aktif (mendeteksi honeypot & pajak aktual).
- [ ] Proteksi MEV (Flashbots Protect / MEV Blocker / Jito Bundles) dikonfigurasi.
- [ ] Wallet khusus bernominal kecil (bukan dompet utama) dan *key* disimpan di luar repo.
