from collections import Counter
from main import (
    binary_search,
    build_ground_truth,
    generate_dataset,
    generate_queries,
    ground_truth_lookup,
    linear_search,
    merge_sort,
)


def assert_sorted_and_preserved(original, sorted_result):
    """Memastikan urutan menaik, tanpa record hilang, terduplikasi, atau berubah."""
    assert len(sorted_result) == len(original), "Panjang larik berubah!"
    assert all(
        a["id"].strip().upper() <= b["id"].strip().upper()
        for a, b in zip(sorted_result, sorted_result[1:])
    ), "Larik tidak terurut menaik!"
    orig_ids = Counter(r["id"].strip().upper() for r in original)
    sort_ids = Counter(r["id"].strip().upper() for r in sorted_result)
    assert orig_ids == sort_ids, "Ada ID hilang atau terduplikasi!"
    # Untuk ID unik, verifikasi isi record penuh tetap identik
    if all(v == 1 for v in orig_ids.values()):
        assert build_ground_truth(original) == build_ground_truth(sorted_result), (
            "Isi record berubah setelah Merge Sort!"
        )


if __name__ == "__main__":
    sample_data = [
        {"id": "TRX-000004", "nominal": 50000, "status": "SUCCESS"},
        {"id": "TRX-000001", "nominal": 20000, "status": "SUCCESS"},
        {"id": "TRX-000005", "nominal": 80000, "status": "PENDING"},
        {"id": "TRX-000002", "nominal": 10000, "status": "SUCCESS"},
    ]
    gt_sample = build_ground_truth(sample_data)
    sorted_sample, _, _ = merge_sort(sample_data)
    assert_sorted_and_preserved(sample_data, sorted_sample)

    # TC-01: Normal (Cari TRX-000004, cocok penuh dengan ground truth)
    expected = ground_truth_lookup(gt_sample, "TRX-000004")
    res_lin, s_lin, o_lin = linear_search(sample_data, "TRX-000004")
    res_bin, s_bin, o_bin = binary_search(sorted_sample, "TRX-000004")
    assert res_lin == expected and res_bin == expected
    print(f"TC-01 (Normal)            : PASS -> record penuh cocok ({s_bin} steps, {o_bin} ops)")

    # TC-02: Validasi silang q=500 (400 hit, 100 miss) pada n=1.000
    big_data = generate_dataset(1000, seed=42)
    gt_big = build_ground_truth(big_data)
    big_sorted, _, _ = merge_sort(big_data)
    assert_sorted_and_preserved(big_data, big_sorted)
    queries = generate_queries(1000, 400, 100, seed=100)
    cocok = 0
    for q in queries:
        exp_q = ground_truth_lookup(gt_big, q)
        lin_q, _, _ = linear_search(big_data, q)
        bin_q, _, _ = binary_search(big_sorted, q)
        if lin_q == exp_q and bin_q == exp_q:
            cocok += 1
    assert cocok == 500
    print(f"TC-02 (Cross-Check q=500) : PASS -> {cocok}/500 record penuh cocok terhadap ground truth")

    # TC-03: Boundary (Ujung awal & akhir)
    first_res, _, _ = binary_search(sorted_sample, "TRX-000001")
    last_res, _, _ = binary_search(sorted_sample, "TRX-000005")
    assert first_res == ground_truth_lookup(gt_sample, "TRX-000001")
    assert last_res == ground_truth_lookup(gt_sample, "TRX-000005")
    print("TC-03 (Boundary)          : PASS -> ujung awal & akhir cocok tanpa off-by-one")

    # TC-04: Singleton (1 elemen)
    singleton = [{"id": "TRX-000001", "nominal": 20000, "status": "SUCCESS"}]
    single_res, single_steps, single_ops = binary_search(singleton, "TRX-000001")
    assert single_res == singleton[0] and single_steps == 1 and single_ops == 1
    print(f"TC-04 (Singleton)         : PASS -> record cocok ({single_steps} step, {single_ops} op)")

    # TC-05: Normalisasi input (spasi & huruf kecil)
    norm_res, norm_s, norm_o = binary_search(sorted_sample, "  trx-000005  ")
    assert norm_res == ground_truth_lookup(gt_sample, "TRX-000005")
    print(f"TC-05 (Normalisasi)       : PASS -> {norm_res['id']} cocok ({norm_s} steps, {norm_o} ops)")

    # TC-06: Data valid tidak ditemukan
    miss_res, miss_s, miss_o = binary_search(sorted_sample, "TRX-999999")
    assert miss_res is None and ground_truth_lookup(gt_sample, "TRX-999999") is None
    print(f"TC-06 (Valid Not Found)   : PASS -> ({miss_res}, {miss_s} steps, {miss_o} ops)")

    # TC-07: Input VALID - Larik kosong
    empty_res, empty_s, empty_o = binary_search([], "TRX-000001")
    lin_empty, _, _ = linear_search([], "TRX-000001")
    assert empty_res is None and empty_s == 0 and empty_o == 0 and lin_empty is None
    print("TC-07 (Valid Empty List)  : PASS -> (None, 0 steps, 0 ops) pada kedua jalur")

    # TC-08: Format ID tidak sesuai / input non-string
    invalid_inputs = ["TRX-12", "ABC-000001", "", "   ", None, 12345]
    for bad in invalid_inputs:
        r_b, s_b, o_b = binary_search(sorted_sample, bad)
        r_l, s_l, o_l = linear_search(sample_data, bad)
        assert (r_b, s_b, o_b) == (None, 0, 0)
        assert (r_l, s_l, o_l) == (None, 0, 0)
    print(f"TC-08 (Invalid ID Format) : PASS -> {len(invalid_inputs)} format salah ditangani guard clause")

    # TC-09: Invarian integritas & stabilitas Merge Sort (termasuk ID duplikat)
    dup_sample = [
        {"id": "TRX-000002", "nominal": 1000, "status": "SUCCESS"},
        {"id": "TRX-000001", "nominal": 2000, "status": "PENDING"},
        {"id": "TRX-000002", "nominal": 3000, "status": "SUCCESS"},
    ]
    dup_sorted, _, _ = merge_sort(dup_sample)
    assert_sorted_and_preserved(dup_sample, dup_sorted)
    assert dup_sorted[1]["nominal"] == 1000 and dup_sorted[2]["nominal"] == 3000
    print("TC-09 (Merge Sort Invar.) : PASS -> terurut, tanpa hilang/duplikat, stable sort")

    print("\nHASIL: 9/9 PASS (agreement 100% terbatas pada kasus uji yang dijalankan).")