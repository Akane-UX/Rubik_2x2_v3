#Skrip uji kinerja terpisah untuk solver 2x2x2:
# 1. 1.000 scramble acak (1-30 gerakan): ukur waktu solve() dan verifikasi kondisi solved.
# 2. 20 scramble acak (1-5 gerakan): bandingkan panjang langkah & waktu solve() vs brute force.

import random
import statistics
import time
from typing import List, Optional

from cube_model import CubeState, SOLVED_STATE
from movements import ALL_MOVES, apply_move, apply_moves
import solver


def brute_shortest(scrambled: CubeState, max_len: int = 6) -> Optional[List[str]]:
    # Cari solusi terpendek menggunakan BFS langsung (tanpa tabel lookup).
    if scrambled.is_solved():
        return []
    frontier = [(scrambled, [])]
    seen = {scrambled.as_key()}
    for _ in range(max_len):
        nxt = []
        for st, path in frontier:
            for mv in ALL_MOVES:
                ns = apply_move(st, mv)
                if ns.is_solved():
                    return path + [mv]
                k = ns.as_key()
                if k not in seen:
                    seen.add(k)
                    nxt.append((ns, path + [mv]))
        frontier = nxt
    return None


def run_benchmark_1000(table, total: int = 1000, seed: int = 42) -> None:
    #Jalankan uji kinerja 1.000 scramble (1-30 gerakan).
    rng = random.Random(seed)
    times_ms: List[float] = []
    lengths: List[int] = []
    passed = 0

    for _ in range(total):
        n = rng.randint(1, 30)
        scramble = " ".join(rng.choice(ALL_MOVES) for _ in range(n))
        scrambled = apply_moves(SOLVED_STATE, scramble)

        t0 = time.perf_counter()
        sol = solver.solve(scrambled, table)
        t1 = time.perf_counter()

        result = apply_moves(scrambled, " ".join(sol)) if sol else scrambled
        if not result.is_solved():
            raise AssertionError(f"Gagal solve untuk scramble: {scramble}")

        passed += 1
        times_ms.append((t1 - t0) * 1000.0)
        lengths.append(len(sol))

    print(f"Uji {total} Scramble (1-30 Gerakan)")
    print(f"Terverifikasi solved : {passed}/{total}")
    print(f"Waktu rata-rata      : {statistics.mean(times_ms):.4f} ms")
    print(f"Waktu median         : {statistics.median(times_ms):.4f} ms")
    print(f"Waktu min / max      : {min(times_ms):.4f} ms / {max(times_ms):.4f} ms")
    print(f"Panjang solusi rata2 : {statistics.mean(lengths):.2f} langkah")
    print(f"Panjang solusi max   : {max(lengths)} langkah")


def run_brute_force_comparison(table, total: int = 20, seed: int = 7) -> None:
    #Bandingkan optimalitas dan waktu solve() vs brute force pada 20 scramble (1-5 gerakan).
    rng = random.Random(seed)
    solve_times_ms: List[float] = []
    brute_times_ms: List[float] = []
    optimal_matches = 0

    for _ in range(total):
        n = rng.randint(1, 5)
        scramble = " ".join(rng.choice(ALL_MOVES) for _ in range(n))
        scrambled = apply_moves(SOLVED_STATE, scramble)

        t0 = time.perf_counter()
        sol = solver.solve(scrambled, table)
        t1 = time.perf_counter()

        t2 = time.perf_counter()
        brute = brute_shortest(scrambled, max_len=6)
        t3 = time.perf_counter()

        if brute is None:
            raise AssertionError(f"Brute force gagal menemukan solusi untuk: {scramble}")
        result = apply_moves(scrambled, " ".join(sol)) if sol else scrambled
        if not result.is_solved():
            raise AssertionError(f"Solver gagal menyelesaikan scramble: {scramble}")
        if len(sol) != len(brute):
            raise AssertionError(
                f"Solusi tidak optimal untuk {scramble}: solver={len(sol)}, brute={len(brute)}"
            )

        optimal_matches += 1
        solve_times_ms.append((t1 - t0) * 1000.0)
        brute_times_ms.append((t3 - t2) * 1000.0)

    print(f"\nUji Optimalitas {total} Scramble (1-5 Gerakan) vs Brute Force")
    print(f"Cocok optimal        : {optimal_matches}/{total}")
    print(f"Solver rata2 / max   : {statistics.mean(solve_times_ms):.4f} ms / {max(solve_times_ms):.4f} ms")
    print(f"Brute  rata2 / max   : {statistics.mean(brute_times_ms):.4f} ms / {max(brute_times_ms):.4f} ms")


def main() -> None:
    table = solver.get_table(verbose=False)
    run_benchmark_1000(table)
    run_brute_force_comparison(table)


if __name__ == "__main__":
    main()
