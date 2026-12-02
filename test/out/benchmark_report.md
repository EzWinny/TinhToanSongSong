# HPC Mandelbrot benchmark report

- Generated: 2026-12-02 20:58:24
- Machine: 12 logical CPUs; Python 3.13.9
- Compiler: g++ (MinGW-W64 UCRT64); flags `-O3 -Wall -Wextra`
- Trials: 3 per thread count; per-run timeout: 30 s
- Sweep (t): 1, 2, 4, 6, 8, 10, 12
- Physical cores: 6; logical CPUs: 12

## Summary

| Variant | LOC | Compile | Format (W×H) | T_1 (s) | T_12 (s) | Throughput @ t=12 (px/s) | Speedup @ t=12 | Efficiency @ t=12 | Status |
|---|---|---|---|---|---|---|---|---|---|
| async | 157 | PASS | P4 (1920x1080) | 1.3032 | 0.1199 | 17,294,556 | 10.87 | 0.91 | OK |
| par_algo | 188 | PASS | P4 (1920x1080) | 0.0746 | 0.0098 | 211,764,706 | 7.62 | 0.64 | OK |
| coroutines | 239 | PASS | P4 (1920x1080) | 0.6015 | 0.0722 | 28,735,067 | 8.34 | 0.69 | OK |
| OpenMP | 122 | PASS | P4 (2048x2048) | 1.5330 | 0.1390 | 30,174,849 | 11.03 | 0.92 | OK |
| MPI+OpenMP | 230 | PASS | P4 (2048x2048) | 1.5374 | 0.3841 | 10,918,828 | 4.00 | 0.33 | OK |

**Methodology notes.**

- Original LLM-generated C++ defaults are preserved (`1920x1080` for async/par_algo/coroutines vs `2048x2048` for OpenMP/MPI), so raw runtimes (`T_1`, `T_12`) should not be compared directly across resolutions — compare `Throughput (px/s)` instead.
- `par_algo` retains its original cardioid / period-2 bulb early-exit optimization, which accounts for its higher pixel throughput versus the pure iterative variants.

## Per-thread medians

| Variant | Threads | Median time (s) | Throughput (px/s) | Speedup | Efficiency | Effective cores | Image |
|---|---:|---:|---:|---:|---:|---:|---|
| async | 1 | 1.3032 | 1,591,124 | 1.00 | 1.00 | 0.98 | P4 1920x1080 |
| async | 2 | 0.6629 | 3,128,140 | 1.97 | 0.98 | 1.75 | P4 1920x1080 |
| async | 4 | 0.3266 | 6,349,440 | 3.99 | 1.00 | 3.57 | P4 1920x1080 |
| async | 6 | 0.2326 | 8,913,687 | 5.60 | 0.93 | 4.57 | P4 1920x1080 |
| async | 8 | 0.1658 | 12,510,407 | 7.86 | 0.98 | 6.13 | P4 1920x1080 |
| async | 10 | 0.1453 | 14,267,235 | 8.97 | 0.90 | 6.86 | P4 1920x1080 |
| async | 12 | 0.1199 | 17,294,556 | 10.87 | 0.91 | 8.30 | P4 1920x1080 |
| coroutines | 1 | 0.6015 | 3,447,462 | 1.00 | 1.00 | 0.94 | P4 1920x1080 |
| coroutines | 2 | 0.3064 | 6,767,536 | 1.96 | 0.98 | 1.87 | P4 1920x1080 |
| coroutines | 4 | 0.1635 | 12,682,026 | 3.68 | 0.92 | 3.56 | P4 1920x1080 |
| coroutines | 6 | 0.1110 | 18,677,884 | 5.42 | 0.90 | 5.08 | P4 1920x1080 |
| coroutines | 8 | 0.0875 | 23,688,404 | 6.87 | 0.86 | 7.23 | P4 1920x1080 |
| coroutines | 10 | 0.0789 | 26,285,033 | 7.62 | 0.76 | 7.91 | P4 1920x1080 |
| coroutines | 12 | 0.0722 | 28,735,067 | 8.34 | 0.69 | 8.39 | P4 1920x1080 |
| MPI+OpenMP | 1 | 1.5374 | 2,728,109 | 1.00 | 1.00 | 0.95 | P4 2048x2048 |
| MPI+OpenMP | 2 | 0.7788 | 5,385,661 | 1.97 | 0.99 | 1.85 | P4 2048x2048 |
| MPI+OpenMP | 4 | 0.7669 | 5,468,817 | 2.00 | 0.50 | 2.02 | P4 2048x2048 |
| MPI+OpenMP | 6 | 0.6400 | 6,554,061 | 2.40 | 0.40 | 2.33 | P4 2048x2048 |
| MPI+OpenMP | 8 | 0.5216 | 8,041,520 | 2.95 | 0.37 | 2.70 | P4 2048x2048 |
| MPI+OpenMP | 10 | 0.4485 | 9,351,494 | 3.43 | 0.34 | 3.02 | P4 2048x2048 |
| MPI+OpenMP | 12 | 0.3841 | 10,918,828 | 4.00 | 0.33 | 3.86 | P4 2048x2048 |
| OpenMP | 1 | 1.5330 | 2,736,010 | 1.00 | 1.00 | 0.98 | P4 2048x2048 |
| OpenMP | 2 | 0.7800 | 5,377,313 | 1.97 | 0.98 | 1.88 | P4 2048x2048 |
| OpenMP | 4 | 0.3910 | 10,727,120 | 3.92 | 0.98 | 3.78 | P4 2048x2048 |
| OpenMP | 6 | 0.2570 | 16,320,249 | 5.96 | 0.99 | 5.38 | P4 2048x2048 |
| OpenMP | 8 | 0.1880 | 22,310,128 | 8.15 | 1.02 | 7.11 | P4 2048x2048 |
| OpenMP | 10 | 0.1490 | 28,149,691 | 10.29 | 1.03 | 8.24 | P4 2048x2048 |
| OpenMP | 12 | 0.1390 | 30,174,849 | 11.03 | 0.92 | 8.60 | P4 2048x2048 |
| par_algo | 1 | 0.0746 | 27,778,373 | 1.00 | 1.00 | 0.82 | P4 1920x1080 |
| par_algo | 2 | 0.0379 | 54,682,102 | 1.97 | 0.98 | 1.23 | P4 1920x1080 |
| par_algo | 4 | 0.0200 | 103,763,010 | 3.74 | 0.93 | 1.45 | P4 1920x1080 |
| par_algo | 6 | 0.0137 | 151,845,343 | 5.47 | 0.91 | 2.21 | P4 1920x1080 |
| par_algo | 8 | 0.0110 | 189,300,712 | 6.81 | 0.85 | 2.67 | P4 1920x1080 |
| par_algo | 10 | 0.0105 | 198,411,635 | 7.14 | 0.71 | 4.48 | P4 1920x1080 |
| par_algo | 12 | 0.0098 | 211,764,706 | 7.62 | 0.64 | 0.54 | P4 1920x1080 |

## Image verification details

| File | Format | W x H | Payload bytes | Zero bytes | Status |
|---|---|---:|---:|---:|---|
| async_t1.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t10.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t12.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t2.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t4.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t6.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t8.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| coro_t1.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t10.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t12.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t2.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t4.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t6.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t8.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| mpi_p1.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p10.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p12.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p2.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p4.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p6.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p8.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| omp_t1.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t10.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t12.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t2.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t4.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t6.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t8.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| par_algo_t1.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t10.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t12.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t2.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t4.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t6.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t8.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |

## Notes

- Effective cores = median(CPU user+system time / wall time) per variant/thread; MPI sums CPU across all ranks.
- `-t ignored (flat)` is flagged when effective cores at t>=4 stay below 1.35; multi-core runs with speedup < 1.10 are labelled `poor scaling` instead.
- T_12 / Throughput / Speedup / Efficiency are all measured at the same final sweep point t=12.

- No argument fallbacks were required.
- Compiler warnings captured: 0.

## Artifacts

- Raw + aggregate metrics: `out\benchmark_summary.csv`
- Charts: `out\hpc_benchmark_charts.png`
- Render grid: `out\rendered_mandelbrot_grid.png`
- Structured data: `out\benchmark_summary.json`
- Converted previews: `out\previews/`
