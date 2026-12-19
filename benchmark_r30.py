import csv
import ctypes
import datetime
import json
import math
import platform
import statistics
import subprocess
import sys
import time

from main import (
    allocate_hit_counts,
    binary_search,
    build_ground_truth,
    generate_dataset,
    generate_queries,
    ground_truth_lookup,
    linear_search,
    merge_sort,
)


def get_ram_gb():
    if sys.platform == "win32":
        try:
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return round(stat.ullTotalPhys / (1024 ** 3), 2)
        except Exception:
            return None
    return None


def get_git_commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL
        ).decode().strip()
    except Exception:
        return "BELUM_DI_COMMIT"


def run_paired_trial(dataset, queries, run_order):
    """Menjalankan Jalur A & B pada salinan dataset dan kueri IDENTIK."""
    data_a = list(dataset)
    data_b = list(dataset)

    def exec_a():
        t0 = time.perf_counter()
        s_lin = o_lin = 0
        for q in queries:
            _, s, o = linear_search(data_a, q)
            s_lin += s
            o_lin += o
        return time.perf_counter() - t0, s_lin, o_lin

    def exec_b():
        t0 = time.perf_counter()
        sorted_b, s_sort, o_sort = merge_sort(data_b)
        t_sort = time.perf_counter() - t0

        t1 = time.perf_counter()
        s_bin = o_bin = 0
        for q in queries:
            _, s, o = binary_search(sorted_b, q)
            s_bin += s
            o_bin += o
        t_bin = time.perf_counter() - t1
        return t_sort, t_bin, sorted_b, s_sort, o_sort, s_bin, o_bin

    if run_order == "A_then_B":
        t_lin, s_lin, o_lin = exec_a()
        t_sort, t_bin, sorted_b, s_sort, o_sort, s_bin, o_bin = exec_b()
    else:
        t_sort, t_bin, sorted_b, s_sort, o_sort, s_bin, o_bin = exec_b()
        t_lin, s_lin, o_lin = exec_a()

    # Validasi agreement penuh di luar pengukuran waktu
    gt_map = build_ground_truth(dataset)
    agreement_ok = True
    for q in queries:
        exp = ground_truth_lookup(gt_map, q)
        rl, _, _ = linear_search(data_a, q)
        rb, _, _ = binary_search(sorted_b, q)
        if not (rl == exp and rb == exp):
            agreement_ok = False
            break

    return {
        "steps_linear": s_lin,
        "ops_linear": o_lin,
        "steps_sort": s_sort,
        "ops_sort": o_sort,
        "steps_binary": s_bin,
        "ops_binary": o_bin,
        "steps_total_B": s_sort + s_bin,
        "ops_total_B": o_sort + o_bin,
        "time_linear_s": round(t_lin, 6),
        "time_sort_s": round(t_sort, 6),
        "time_binary_s": round(t_bin, 6),
        "time_total_B_s": round(t_sort + t_bin, 6),
        "agreement_ok": agreement_ok,
    }


FIELDNAMES = [
    "experiment_id", "n", "q", "trial", "dataset_seed", "query_seed",
    "run_order", "actual_hits", "actual_misses",
    "steps_linear", "ops_linear",
    "steps_sort", "ops_sort",
    "steps_binary", "ops_binary",
    "steps_total_B", "ops_total_B",
    "time_linear_s", "time_sort_s", "time_binary_s", "time_total_B_s",
    "agreement_ok",
]


def save_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def strict_int_threshold(c_sort, c_lin, c_bin):
    """Mengembalikan bilangan bulat terkecil q yang memenuhi q > c_sort / (c_lin - c_bin)."""
    denom = c_lin - c_bin
    if denom <= 0:
        return None
    raw = c_sort / denom
    return raw, math.floor(raw) + 1


def main():
    trials = 30
    scales = [100, 1000, 10000]
    q_fixed = 500
    bep_n = 10000
    bep_q_values = [1, 10] + list(range(15, 31)) + [35, 40, 45, 50, 100, 500, 1000]

    # Warm-up (tidak dicatat)
    print("Menjalankan warm-up (n=1000, q=50)...")
    wu_data = generate_dataset(1000, seed=999)
    wu_queries = generate_queries(1000, 40, 10, seed=999)
    run_paired_trial(wu_data, wu_queries, "A_then_B")

    # ==========================================================
    # EKSPERIMEN 1: SKALA DATA (EXP-SCALE-01) -> 3 x 30 = 90 baris
    # ==========================================================
    print("\n=== [EXP-SCALE-01] UJI SKALA DATA (q=500, R=30, 400 hit / 100 miss) ===")
    scale_rows = []
    scale_summary = {}
    for n in scales:
        n_rows = []
        for t in range(trials):
            d_seed = 42 + t
            q_seed = 100 + t
            order = "A_then_B" if t % 2 == 0 else "B_then_A"
            dataset = generate_dataset(n, seed=d_seed)
            queries = generate_queries(n, 400, 100, seed=q_seed)
            res = run_paired_trial(dataset, queries, order)
            row = {
                "experiment_id": "EXP-SCALE-01", "n": n, "q": q_fixed,
                "trial": t + 1, "dataset_seed": d_seed, "query_seed": q_seed,
                "run_order": order, "actual_hits": 400, "actual_misses": 100,
                **res,
            }
            scale_rows.append(row)
            n_rows.append(row)

        m_sl = statistics.mean(r["steps_linear"] for r in n_rows)
        sd_sl = statistics.stdev(r["steps_linear"] for r in n_rows)
        m_ss = statistics.mean(r["steps_sort"] for r in n_rows)
        sd_ss = statistics.stdev(r["steps_sort"] for r in n_rows)
        m_sb = statistics.mean(r["steps_binary"] for r in n_rows)
        sd_sb = statistics.stdev(r["steps_binary"] for r in n_rows)
        m_st = statistics.mean(r["steps_total_B"] for r in n_rows)
        sd_st = statistics.stdev(r["steps_total_B"] for r in n_rows)

        m_ol = statistics.mean(r["ops_linear"] for r in n_rows)
        sd_ol = statistics.stdev(r["ops_linear"] for r in n_rows)
        m_ob = statistics.mean(r["ops_binary"] for r in n_rows)
        sd_ob = statistics.stdev(r["ops_binary"] for r in n_rows)
        m_ot = statistics.mean(r["ops_total_B"] for r in n_rows)
        sd_ot = statistics.stdev(r["ops_total_B"] for r in n_rows)

        m_tl = statistics.mean(r["time_linear_s"] for r in n_rows)
        sd_tl = statistics.stdev(r["time_linear_s"] for r in n_rows)
        m_ts = statistics.mean(r["time_sort_s"] for r in n_rows)
        sd_ts = statistics.stdev(r["time_sort_s"] for r in n_rows)
        m_tb = statistics.mean(r["time_binary_s"] for r in n_rows)
        sd_tb = statistics.stdev(r["time_binary_s"] for r in n_rows)
        m_tt = statistics.mean(r["time_total_B_s"] for r in n_rows)
        sd_tt = statistics.stdev(r["time_total_B_s"] for r in n_rows)

        ok_cnt = sum(1 for r in n_rows if r["agreement_ok"])
        scale_summary[n] = (m_sl, m_ss, m_sb, m_st, m_ol, m_ob, m_ot, m_tl, m_tt)

        print(f"\n--- n = {n:,} (Agreement: {ok_cnt}/{trials} run) ---")
        print(f"  Steps Linear  : {m_sl:,.1f} ± {sd_sl:,.1f}")
        print(f"  Steps Sort    : {m_ss:,.1f} ± {sd_ss:,.1f}")
        print(f"  Steps Binary  : {m_sb:,.1f} ± {sd_sb:,.1f} | Total B: {m_st:,.1f} ± {sd_st:,.1f}")
        print(f"  Rasio Steps   : cari={m_sl/m_sb:.2f}x | total={m_sl/m_st:.2f}x (hemat {(1-m_st/m_sl)*100:.2f}%)")
        print(f"  Ops Linear    : {m_ol:,.1f} ± {sd_ol:,.1f}")
        print(f"  Ops Binary    : {m_ob:,.1f} ± {sd_ob:,.1f} | Total B: {m_ot:,.1f} ± {sd_ot:,.1f}")
        print(f"  Rasio Ops     : cari={m_ol/m_ob:.2f}x | total={m_ol/m_ot:.2f}x (hemat {(1-m_ot/m_ol)*100:.2f}%)")
        print(f"  Waktu Linear  : {m_tl:.5f} ± {sd_tl:.5f} s")
        print(f"  Waktu Sort    : {m_ts:.5f} ± {sd_ts:.5f} s | Bin: {m_tb:.5f} ± {sd_tb:.5f} s")
        print(f"  Waktu Total B : {m_tt:.5f} ± {sd_tt:.5f} s | Speedup={m_tl/m_tt:.2f}x (hemat {(1-m_tt/m_tl)*100:.2f}%)")

    save_csv("raw_scale_exp01.csv", scale_rows)

    # Estimasi teoretis & empiris (n = 10.000)
    log2n = math.log2(bep_n)
    c_sort_theo = bep_n * log2n
    r_100hit = strict_int_threshold(c_sort_theo, (bep_n + 1) / 2, log2n)
    r_100miss = strict_int_threshold(c_sort_theo, bep_n, log2n)
    r_80_20 = strict_int_threshold(c_sort_theo, 0.8 * (bep_n + 1) / 2 + 0.2 * bep_n, log2n)
    m_sl, m_ss, m_sb, _, m_ol, m_ob, _, _, _ = scale_summary[10000]
    r_emp_steps = strict_int_threshold(m_ss, m_sl / q_fixed, m_sb / q_fixed)
    r_emp_ops = strict_int_threshold(m_ss, m_ol / q_fixed, m_ob / q_fixed)

    print("\n=== ESTIMASI AMBANG BATAS (n=10.000) — BUKAN PENGUKURAN AKTUAL ===")
    print(f"  Teoretis 100% hit         : {r_100hit[0]:.2f} -> q >= {r_100hit[1]}")
    print(f"  Teoretis 100% miss        : {r_100miss[0]:.2f} -> q >= {r_100miss[1]}")
    print(f"  Teoretis 80% hit/20% miss : {r_80_20[0]:.2f} -> q >= {r_80_20[1]}")
    print(f"  Empiris Tabel 4 (Steps)   : {r_emp_steps[0]:.2f} -> q >= {r_emp_steps[1]}")
    print(f"  Empiris Tabel 4 (Ops)     : {r_emp_ops[0]:.2f} -> q >= {r_emp_ops[1]}")

    # ==========================================================
    # EKSPERIMEN 2: VARIASI KUERI / TITIK IMPAS (EXP-BEP-01) -> 25 x 30 = 750 baris
    # ==========================================================
    print(f"\n=== [EXP-BEP-01] UJI TITIK IMPAS (n=10.000, R=30, {len(bep_q_values)} nilai q) ===")
    bep_rows = []
    first_win_steps = first_win_ops = first_win_time = None
    print("  q   | Hits/Tot (%) | Steps Lin | Steps B | Ops Lin | Ops B | Time Lin(s) | Time B(s) | Unggul (S/O/T)")
    for q in bep_q_values:
        hit_counts = allocate_hit_counts(q, trials=trials, hit_ratio=0.8, seed=200 + q)
        q_rows = []
        for t in range(trials):
            d_seed = 42 + t
            q_seed = 5000 + q * 100 + t
            order = "A_then_B" if t % 2 == 0 else "B_then_A"
            n_hits = hit_counts[t]
            n_misses = q - n_hits
            dataset = generate_dataset(bep_n, seed=d_seed)
            queries = generate_queries(bep_n, n_hits, n_misses, seed=q_seed)
            res = run_paired_trial(dataset, queries, order)
            row = {
                "experiment_id": "EXP-BEP-01", "n": bep_n, "q": q,
                "trial": t + 1, "dataset_seed": d_seed, "query_seed": q_seed,
                "run_order": order, "actual_hits": n_hits, "actual_misses": n_misses,
                **res,
            }
            bep_rows.append(row)
            q_rows.append(row)

        tot_h = sum(r["actual_hits"] for r in q_rows)
        tot_q = q * trials
        m_sl = statistics.mean(r["steps_linear"] for r in q_rows)
        m_st = statistics.mean(r["steps_total_B"] for r in q_rows)
        m_ol = statistics.mean(r["ops_linear"] for r in q_rows)
        m_ot = statistics.mean(r["ops_total_B"] for r in q_rows)
        m_tl = statistics.mean(r["time_linear_s"] for r in q_rows)
        m_tt = statistics.mean(r["time_total_B_s"] for r in q_rows)

        ws = "B" if m_st < m_sl else "A"
        wo = "B" if m_ot < m_ol else "A"
        wt = "B" if m_tt < m_tl else "A"
        if ws == "B" and first_win_steps is None:
            first_win_steps = q
        if wo == "B" and first_win_ops is None:
            first_win_ops = q
        if wt == "B" and first_win_time is None:
            first_win_time = q

        print(
            f"{q:4d}  | {tot_h:4d}/{tot_q:<5d} ({tot_h/tot_q*100:4.1f}%) | "
            f"{m_sl:9,.0f} | {m_st:7,.0f} | {m_ol:7,.0f} | {m_ot:5,.0f} | "
            f"{m_tl:11.5f} | {m_tt:9.5f} | {ws}/{wo}/{wt}"
        )

    save_csv("raw_bep_exp01.csv", bep_rows)

    print("\n=== TITIK UJI PERTAMA JALUR B UNGGUL (AKTUAL) ===")
    print(f"  Steps (pemeriksaan kunci)     : q = {first_win_steps}")
    print(f"  Ops (operator ==, <, <=)      : q = {first_win_ops}")
    print(f"  Runtime (wall-clock, detik)   : q = {first_win_time}")

    config = {
        "timestamp_wib": datetime.datetime.now().isoformat(),
        "git_commit": get_git_commit(),
        "os": platform.platform(),
        "cpu": platform.processor(),
        "ram_gb": get_ram_gb(),
        "python_version": sys.version.split()[0],
        "warmup": {"n": 1000, "q": 50, "recorded": False},
        "pairing_design": "paired multi-seed per trial (data dan kueri identik untuk A & B); urutan A_then_B/B_then_A bergantian",
        "trials_per_config": trials,
        "hit_miss_policy": "alokasi terstratifikasi agregat 80% hit : 20% miss lintas 30 run (kolom actual_hits & actual_misses dicatat)",
        "experiments": {
            "EXP-SCALE-01": {
                "file": "raw_scale_exp01.csv",
                "rows": len(scale_rows),
                "scales": scales,
                "q": q_fixed,
                "dataset_seed_formula": "42 + trial_idx (0..29)",
                "query_seed_formula": "100 + trial_idx (0..29)",
            },
            "EXP-BEP-01": {
                "file": "raw_bep_exp01.csv",
                "rows": len(bep_rows),
                "n": bep_n,
                "q_values": bep_q_values,
                "dataset_seed_formula": "42 + trial_idx (0..29)",
                "query_seed_formula": "5000 + q * 100 + trial_idx (0..29)",
            },
        },
    }
    with open("config_eksperimen.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    print("\nSelesai! File tersimpan: raw_scale_exp01.csv, raw_bep_exp01.csv, config_eksperimen.json")


if __name__ == "__main__":
    main()