import csv
import statistics
import time
from main import generate_dataset, generate_queries, linear_search, merge_sort, binary_search

def run_scale_benchmark():
    scales = [100, 1000, 10000]
    q = 500
    trials = 30
    rows = []

    print(f"=== BENCHMARK SKALA DATA (q={q} kueri, R={trials} trials) ===")
    for n in scales:
        c_lin_l, c_sort_l, c_bin_l, c_tot_l = [], [], [], []
        t_lin_l, t_sort_l, t_bin_l, t_tot_l = [], [], [], []

        for t in range(trials):
            data = generate_dataset(n, seed=42 + t)
            queries = generate_queries(n, q, hit_ratio=0.8, seed=100 + t)

            t0 = time.perf_counter()
            cl = sum(linear_search(data, x)[1] for x in queries)
            tl = time.perf_counter() - t0

            t0 = time.perf_counter()
            sorted_data, cs = merge_sort(data)
            ts = time.perf_counter() - t0

            t0 = time.perf_counter()
            cb = sum(binary_search(sorted_data, x)[1] for x in queries)
            tb = time.perf_counter() - t0

            c_lin_l.append(cl)
            c_sort_l.append(cs)
            c_bin_l.append(cb)
            c_tot_l.append(cs + cb)
            t_lin_l.append(tl)
            t_sort_l.append(ts)
            t_bin_l.append(tb)
            t_tot_l.append(ts + tb)

            rows.append([n, t + 1, cl, cs, cb, cs + cb, round(tl, 6), round(ts, 6), round(tb, 6), round(ts + tb, 6)])

        print(
            f"n={n:5d} | Lin={statistics.mean(c_lin_l):,.0f} ± {statistics.stdev(c_lin_l):,.0f} | "
            f"Sort+Bin={statistics.mean(c_tot_l):,.0f} ± {statistics.stdev(c_tot_l):,.0f} | "
            f"Time Lin={statistics.mean(t_lin_l):.5f}s vs Jalur B={statistics.mean(t_tot_l):.5f}s"
        )

    with open("raw_benchmark_poin10.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "n", "trial", "comp_linear", "comp_sort", "comp_binary",
            "comp_total_B", "time_linear_s", "time_sort_s", "time_binary_s", "time_total_B_s"
        ])
        writer.writerows(rows)
    print("\nFile 'raw_benchmark_poin10.csv' berhasil diperbarui.")

if __name__ == "__main__":
    run_scale_benchmark()