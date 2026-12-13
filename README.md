# Evaluasi Kinerja Merge Sort dan Binary Search pada Simulasi Transaksi QRIS UMKM

Repositori resmi artefak pengujian untuk artikel jurnal **JITUS (Journal Information Technology for Urban Society)** — Mata Kuliah **INF203 Desain dan Analisis Algoritma**, Universitas Pembangunan Jaya.

## Struktur Repositori
- `main.py` : Implementasi modular algoritma *Linear Search* (baseline), *Merge Sort* (*preprocessing*), dan *Binary Search* iteratif beserta pembangkit dataset sintetis deterministik (`TRX-XXXXXX`).
- `test_qris.py` : Skrip pengujian fungsional otomatis yang mencakup 7 skenario uji (`TC-01` hingga `TC-07`) untuk memvalidasi akurasi 100% (*agreement*) dan penanganan *edge case*.
- `benchmark_r30.py` : Skrip evaluasi kinerja multi-skala ($n \in \{100, 1.000, 10.000\}$) pada $q = 500$ kueri berulang (80% *hit*, 20% *miss*) dengan $R = 30$ pengulangan independen.
- `raw_benchmark_poin10.csv` : Data mentah hasil pengukuran jumlah operasi perbandingan kunci dan waktu eksekusi (`time.perf_counter()`) dari 30 pengulangan.

## Prasyarat Sistem
- **Python 3.8+** (diuji pada Python 3.13.3, Windows 11).
- Tidak memerlukan pustaka eksternal (*hanya menggunakan modul standar `random`, `time`, `statistics`, dan `csv`*).

## Cara Menjalankan Program
1. Buka terminal dan arahkan ke direktori proyek:
   ```bash
   cd UAS_DAA_QRIS