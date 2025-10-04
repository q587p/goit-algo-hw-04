#!/usr/bin/env python3
from __future__ import annotations

import csv
import random
import statistics as stats
import time
import timeit
from dataclasses import dataclass
from typing import Callable, List, Tuple

# -------------------- Алгоритми --------------------

def insertion_sort(arr: List[int]) -> List[int]:
    a = arr[:]  # працюємо з копією
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def merge_sort(arr: List[int]) -> List[int]:
    if len(arr) <= 1:
        return arr[:]
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left: List[int], right: List[int]) -> List[int]:
    i = j = 0
    res: List[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            res.append(left[i]); i += 1
        else:
            res.append(right[j]); j += 1
    if i < len(left):  res.extend(left[i:])
    if j < len(right): res.extend(right[j:])
    return res


def timsort_builtin(arr: List[int]) -> List[int]:
    return sorted(arr)

# -------------------- Генератори даних --------------------

def gen_random(n: int) -> List[int]:
    return [random.randint(0, 10**9) for _ in range(n)]

def gen_sorted(n: int) -> List[int]:
    return list(range(n))

def gen_reversed(n: int) -> List[int]:
    return list(range(n, 0, -1))

def gen_nearly_sorted(n: int, swaps: int | float = 0.01) -> List[int]:
    a = list(range(n))
    k = int(n * swaps) if isinstance(swaps, float) else swaps
    for _ in range(max(1, k)):
        i = random.randrange(n)
        j = random.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a

# -------------------- Бенчмарк --------------------

@dataclass
class Case:
    name: str
    n: int
    generator: Callable[[int], List[int]]

def bench_once(func: Callable[[List[int]], List[int]], data: List[int]) -> float:
    """
    Стабільний спосіб: передаємо callable напряму, без рядкових stmt/setup.
    """
    timer = timeit.Timer(lambda: func(data))
    return timer.timeit(number=1)

def run_bench() -> List[Tuple]:
    algorithms = [
        ("Insertion", insertion_sort),
        ("Merge", merge_sort),
        ("Timsort(sorted)", timsort_builtin),
    ]
    sizes = [1_000, 5_000, 20_000, 100_000]
    datasets: List[Case] = []
    for n in sizes:
        datasets.extend([
            Case(f"random n={n}", n, gen_random),
            Case(f"sorted n={n}", n, gen_sorted),
            Case(f"reversed n={n}", n, gen_reversed),
            Case(f"nearly-sorted n={n}", n, gen_nearly_sorted),
        ])

    repeats = 5
    rows: List[Tuple] = [("dataset", "algorithm", "n", "mean_s", "median_s", "stdev_s")]

    total_jobs = len(datasets) * len(algorithms) * repeats
    done = 0
    started_at = time.perf_counter()

    csv_path = "results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(rows[0])  # заголовок
        try:
            for case in datasets:
                base = case.generator(case.n)
                for name, func in algorithms:
                    times: List[float] = []
                    for r in range(repeats):
                        data = base[:]  # нова копія кожного разу
                        done += 1
                        # прелоад рядок (перезаписуємо той самий рядок у консолі)
                        print(f"[{done:3d}/{total_jobs}] {case.name} | {name:16s} | rep {r+1}/{repeats} …",
                              end="\r", flush=True)
                        t = bench_once(func, data)
                        times.append(t)
                        # після заміру — зафіксувати рядок (з \n)
                        print(f"[{done:3d}/{total_jobs}] {case.name} | {name:16s} | rep {r+1}/{repeats} → {t:.6f}s",
                              flush=True)

                    mean = sum(times) / len(times)
                    median = stats.median(times)
                    stdev = stats.pstdev(times)
                    line = (case.name, name, case.n, mean, median, stdev)
                    rows.append(line)
                    writer.writerow(line)  # пишемо поступово
                    f.flush()              # скидаємо буфер на диск

            elapsed = time.perf_counter() - started_at
            print(f"\n[OK] Готово за {elapsed:.2f}s. Результати у {csv_path}")
        except KeyboardInterrupt:
            elapsed = time.perf_counter() - started_at
            print(f"\n[INTERRUPTED] Перервано користувачем. Часткові результати збережено у {csv_path}. "
                  f"Пройдено {done}/{total_jobs} за {elapsed:.2f}s.")
    return rows

if __name__ == "__main__":
    random.seed(42)
    run_bench()
