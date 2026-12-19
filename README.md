# Evaluasi Kinerja Merge Sort dan Binary Search vs Linear Search pada Simulasi Pencarian Transaksi QRIS UMKM

Repositori resmi artefak eksperimen, kode sumber, data mentah CSV, dan skrip visualisasi untuk naskah jurnal **JITUS** (*Journal Information Technology for Urban Society*) — **INF203 Desain dan Analisis Algoritma, Kelompok 10**, Program Studi Informatika, Universitas Pembangunan Jaya.

## Identitas Tim
1. **Muhammad Rafie Fakhrullah** (`2025071004`) — `muhammad.rafiefakhrullah@student.upj.ac.id`
2. **Nahda Zulfa Qairiyah** (`2025071013`) — `nahda.zulfaqairiyah@upj.ac.id`
3. **Riny Nurhajati, S.T., M.T.I.** `riny.nurhajati@upj.ac.id`

---

## Struktur Artefak Proyek
| File | Keterangan |
| :--- | :--- |
| `main.py` | Implementasi modular Linear Search (Jalur A), Merge Sort, dan Binary Search iteratif (Jalur B) |
| `test_qris.py` | Automated functional & edge-case tests (`TC-01` s.d. `TC-09`) |
| `benchmark_r30.py` | Skrip benchmark berpasangan (`R = 30` trial) untuk `EXP-SCALE-01` dan `EXP-BEP-01` |
| `generate_plots.py` | Skrip pembuat grafik dari data mentah CSV |
| `config_eksperimen.json` | Parameter eksperimen, rumus seed, spesifikasi lingkungan, dan kebijakan hit/miss |
| `raw_scale_exp01.csv` | Data mentah `EXP-SCALE-01` (90 baris: `n ∈ {100, 1.000, 10.000}`, `q = 500`, `R = 30`) |
| `raw_bep_exp01.csv` | Data mentah `EXP-BEP-01` (750 baris: `n = 10.000`, 25 titik `q`, `R = 30`) |
| `fig3_runtime_scale_sd.png` | Grafik perbandingan runtime total dan simpangan baku (± SD) |
| `fig3b_ops_scale_log.png` | Grafik skala logaritmik total operator perbandingan (`ops`) |
| `fig4_bep_proportional.png` | Kurva titik impas (*break-even point*) operasi dan wall-clock runtime |

---

## Lingkungan Uji
- **OS:** Windows 11
- **CPU:** AMD Ryzen 5 5500U with Radeon Graphics (6 core / 12 logical processor, 2,10 GHz)
- **RAM:** 23,35 GB
- **Python:** 3.13.3 (`time.perf_counter()`)
- **Warm-up:** 1 kali sebelum pengukuran (`n = 1.000`, `q = 50`, tidak dicatat)

---

## Cara Reproduksi Eksperimen
Pastikan Python 3.13+ dan pustaka visualisasi (`pandas`, `matplotlib`) sudah terpasang:

```bash
python test_qris.py
python benchmark_r30.py
python generate_plots.py