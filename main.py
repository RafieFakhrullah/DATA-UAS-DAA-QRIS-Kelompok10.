import random

def linear_search(arr, target):
    target_clean = str(target).strip().upper()
    comparisons = 0
    for item in arr:
        comparisons += 1
        if item["id"].strip().upper() == target_clean:
            return item, comparisons
    return None, comparisons

def merge_sort(arr):
    if len(arr) <= 1:
        return arr, 0
    mid = len(arr) // 2
    left, comp_l = merge_sort(arr[:mid])
    right, comp_r = merge_sort(arr[mid:])
    merged, comp_m = _merge(left, right)
    return merged, comp_l + comp_r + comp_m

def _merge(left, right):
    result = []
    i = j = comparisons = 0
    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i]["id"] <= right[j]["id"]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result, comparisons

def binary_search(sorted_arr, target):
    if not sorted_arr or not target:
        return None, 0
    target_clean = str(target).strip().upper()
    low, high, comparisons = 0, len(sorted_arr) - 1, 0
    while low <= high:
        comparisons += 1
        mid = low + (high - low) // 2
        current_id = sorted_arr[mid]["id"].strip().upper()
        if current_id == target_clean:
            return sorted_arr[mid], comparisons
        elif current_id < target_clean:
            low = mid + 1
        else:
            high = mid - 1
    return None, comparisons

def generate_dataset(n, seed=42):
    rng = random.Random(seed)
    statuses = ["SUCCESS", "PENDING"]
    dataset = [
        {
            "id": f"TRX-{i:06d}",
            "waktu": f"2026-12-13 10:{i % 60:02d}:00",
            "nominal": rng.randint(5, 250) * 1000,
            "status": rng.choice(statuses),
        }
        for i in range(1, n + 1)
    ]
    rng.shuffle(dataset)
    return dataset

def generate_queries(n, q, hit_ratio=0.8, seed=100):
    rng = random.Random(seed)
    n_hits = int(q * hit_ratio)
    n_misses = q - n_hits
    hits = [f"TRX-{rng.randint(1, n):06d}" for _ in range(n_hits)]
    misses = [f"TRX-{rng.randint(n + 1, n + 50000):06d}" for _ in range(n_misses)]
    queries = hits + misses
    rng.shuffle(queries)
    return queries