import csv
import statistics
from collections import defaultdict
import matplotlib.pyplot as plt


def load_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    scale_rows = load_csv("raw_scale_exp01.csv")
    bep_rows = load_csv("raw_bep_exp01.csv")

    # ---- Fig 3: Runtime vs n dengan Error Bar SD ----
    by_n = defaultdict(list)
    for r in scale_rows:
        by_n[int(r["n"])].append(r)

    ns = sorted(by_n.keys())
    tl_m = [statistics.mean(float(r["time_linear_s"]) for r in by_n[n]) for n in ns]
    tl_sd = [statistics.stdev(float(r["time_linear_s"]) for r in by_n[n]) for n in ns]
    tb_m = [statistics.mean(float(r["time_total_B_s"]) for r in by_n[n]) for n in ns]
    tb_sd = [statistics.stdev(float(r["time_total_B_s"]) for r in by_n[n]) for n in ns]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.errorbar(ns, tl_m, yerr=tl_sd, marker="o", capsize=4, label="Jalur A: Linear Search")
    ax.errorbar(ns, tb_m, yerr=tb_sd, marker="s", capsize=4, label="Jalur B: Merge Sort + Binary Search")
    ax.set_xscale("log")
    ax.set_xticks(ns)
    ax.set_xticklabels([f"{n:,}".replace(",", ".") for n in ns])
    ax.set_xlabel("Ukuran Dataset Transaksi (n, skala log)")
    ax.set_ylabel("Rata-rata Waktu Eksekusi (detik) ± SD")
    ax.set_title("Perbandingan Runtime Total pada q = 500 (R = 30, Error Bar ± SD)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.savefig("fig3_runtime_scale_sd.png", dpi=300)
    plt.close()

    # ---- Fig 3b (Opsional): Total Operasi Skala Log ----
    ol_m = [statistics.mean(int(r["ops_linear"]) for r in by_n[n]) for n in ns]
    ol_sd = [statistics.stdev(int(r["ops_linear"]) for r in by_n[n]) for n in ns]
    ob_m = [statistics.mean(int(r["ops_total_B"]) for r in by_n[n]) for n in ns]
    ob_sd = [statistics.stdev(int(r["ops_total_B"]) for r in by_n[n]) for n in ns]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.errorbar(ns, ol_m, yerr=ol_sd, marker="o", capsize=4, label="Jalur A: Linear Search (ops)")
    ax.errorbar(ns, ob_m, yerr=ob_sd, marker="s", capsize=4, label="Jalur B: Merge Sort + Binary Search (ops)")
    ax.set_yscale("log")
    ax.set_xticks(ns)
    ax.set_xticklabels([f"{n:,}".replace(",", ".") for n in ns])
    ax.set_xlabel("Ukuran Dataset Transaksi (n)")
    ax.set_ylabel("Total Operator Perbandingan (skala log) ± SD")
    ax.set_title("Dekomposisi Total Operator Perbandingan (q = 500, R = 30)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.savefig("fig3b_ops_scale_log.png", dpi=300)
    plt.close()

    # ---- Fig 4: Break-Even Sumbu X Proporsional (q = 1..100) ----
    by_q = defaultdict(list)
    for r in bep_rows:
        q = int(r["q"])
        if q <= 100:
            by_q[q].append(r)

    qs = sorted(by_q.keys())
    q_ol_m = [statistics.mean(int(r["ops_linear"]) for r in by_q[q]) for q in qs]
    q_ol_sd = [statistics.stdev(int(r["ops_linear"]) for r in by_q[q]) for q in qs]
    q_ob_m = [statistics.mean(int(r["ops_total_B"]) for r in by_q[q]) for q in qs]
    q_ob_sd = [statistics.stdev(int(r["ops_total_B"]) for r in by_q[q]) for q in qs]

    q_tl_m = [statistics.mean(float(r["time_linear_s"]) for r in by_q[q]) for q in qs]
    q_tl_sd = [statistics.stdev(float(r["time_linear_s"]) for r in by_q[q]) for q in qs]
    q_tb_m = [statistics.mean(float(r["time_total_B_s"]) for r in by_q[q]) for q in qs]
    q_tb_sd = [statistics.stdev(float(r["time_total_B_s"]) for r in by_q[q]) for q in qs]

    first_ops_q = next((q for q, a, b in zip(qs, q_ol_m, q_ob_m) if b < a), None)
    first_time_q = next((q for q, a, b in zip(qs, q_tl_m, q_tb_m) if b < a), None)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.8))

    ax1.errorbar(qs, q_ol_m, yerr=q_ol_sd, marker="o", ms=4, capsize=2.5, label="Jalur A: Linear Search")
    ax1.errorbar(qs, q_ob_m, yerr=q_ob_sd, marker="s", ms=4, capsize=2.5, label="Jalur B: Merge Sort + Binary Search")
    if first_ops_q is not None:
        ax1.axvline(first_ops_q, linestyle="--", color="gray", label=f"Titik uji pertama B unggul (q={first_ops_q})")
    ax1.set_xlim(0, 105)
    ax1.set_xlabel("Jumlah Pencarian Berulang (q, sumbu numerik)")
    ax1.set_ylabel("Total Operator Perbandingan ± SD")
    ax1.set_title("(a) Operator Perbandingan (n = 10.000)")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8)

    ax2.errorbar(qs, q_tl_m, yerr=q_tl_sd, marker="o", ms=4, capsize=2.5, label="Jalur A: Linear Search")
    ax2.errorbar(qs, q_tb_m, yerr=q_tb_sd, marker="s", ms=4, capsize=2.5, label="Jalur B: Merge Sort + Binary Search")
    if first_time_q is not None:
        ax2.axvline(first_time_q, linestyle="--", color="gray", label=f"Titik uji pertama B unggul (q={first_time_q})")
    ax2.set_xlim(0, 105)
    ax2.set_xlabel("Jumlah Pencarian Berulang (q, sumbu numerik)")
    ax2.set_ylabel("Waktu Eksekusi (detik) ± SD")
    ax2.set_title("(b) Runtime Wall-Clock (n = 10.000)")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8)

    plt.tight_layout()
    plt.savefig("fig4_bep_proportional.png", dpi=300)
    plt.close()

    print(
        f"Grafik selesai: fig3_runtime_scale_sd.png, fig3b_ops_scale_log.png, "
        f"fig4_bep_proportional.png (ops unggul q={first_ops_q}, runtime unggul q={first_time_q})"
    )


if __name__ == "__main__":
    main()