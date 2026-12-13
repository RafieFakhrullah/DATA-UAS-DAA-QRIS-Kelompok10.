from main import merge_sort, linear_search, binary_search, generate_dataset, generate_queries

if __name__ == "__main__":
    sample_data = [
        {"id": "TRX-000004", "nominal": 50000, "status": "SUCCESS"},
        {"id": "TRX-000001", "nominal": 20000, "status": "SUCCESS"},
        {"id": "TRX-000005", "nominal": 80000, "status": "PENDING"},
        {"id": "TRX-000002", "nominal": 10000, "status": "SUCCESS"},
    ]
    sorted_sample, _ = merge_sort(sample_data)

    # TC-01: Normal (Cari TRX-000004)
    res_lin, _ = linear_search(sample_data, "TRX-000004")
    res_bin, step_bin = binary_search(sorted_sample, "TRX-000004")
    assert res_lin == res_bin and res_bin["id"] == "TRX-000004"
    print(f"TC-01 (Normal)      : PASS -> Ketemu ({step_bin} langkah)")

    # TC-02: Validasi silang q=500 (n=1.000)
    big_data = generate_dataset(1000, seed=42)
    big_sorted, _ = merge_sort(big_data)
    queries = generate_queries(1000, 500, hit_ratio=0.8, seed=100)
    cocok = sum(
        1 for q in queries
        if linear_search(big_data, q)[0] == binary_search(big_sorted, q)[0]
    )
    assert cocok == 500
    print(f"TC-02 (Cross-Check) : PASS -> {cocok}/500 cocok (100% agreement)")

    # TC-03: Boundary (Ujung awal & akhir)
    first_res, _ = binary_search(sorted_sample, "TRX-000001")
    last_res, _ = binary_search(sorted_sample, "TRX-000005")
    assert first_res["id"] == "TRX-000001" and last_res["id"] == "TRX-000005"
    print("TC-03 (Boundary)    : PASS -> Ketemu tanpa off-by-one")

    # TC-04: Singleton (1 elemen)
    single_res, single_step = binary_search([{"id": "TRX-000001", "nominal": 20000}], "TRX-000001")
    assert single_res["id"] == "TRX-000001" and single_step == 1
    print(f"TC-04 (Singleton)   : PASS -> Ketemu ({single_step} langkah)")

    # TC-05: Normalisasi (Spasi & huruf kecil)
    norm_res, _ = binary_search(sorted_sample, " trx-000005 ")
    assert norm_res["id"] == "TRX-000005"
    print(f"TC-05 (Normalisasi) : PASS -> \"{norm_res['id']}\" ketemu")

    # TC-06: Valid (ID tidak ada)
    miss_res, miss_step = binary_search(sorted_sample, "TRX-999999")
    assert miss_res is None
    print(f"TC-06 (Valid/Empty) : PASS -> ({miss_res}, {miss_step}) tanpa galat")

    # TC-07: Invalid (Larik kosong)
    empty_res, empty_step = binary_search([], "TRX-000001")
    assert empty_res is None and empty_step == 0
    print(f"TC-07 (Invalid)     : PASS -> ({empty_res}, {empty_step}) tanpa error")