# HPC Mandelbrot benchmark report

- Generated: 2026-12-02 17:15:55
- Machine: 12 logical CPUs; Python 3.14.7
- Compiler: g++ (MinGW-W64 UCRT64); flags `-O3 -Wall -Wextra`
- Trials: 3 per thread count; per-run timeout: 30 s
- Sweep (t): 1, 2, 4, 6, 8, 10, 12
- Physical cores: 6; logical CPUs: 12

## Summary

| Variant | LOC | Compile | Format (W×H) | T_1 (s) | T_12 (s) | Throughput @ t=12 (px/s) | Speedup @ t=12 | Efficiency @ t=12 | Status |
|---|---|---|---|---|---|---|---|---|---|
| async | 157 | PASS | P4 (1920x1080) | 1.6117 | 0.1742 | 11,906,430 | 9.25 | 0.77 | OK |
| par_algo | 188 | PASS | P4 (1920x1080) | 0.0938 | 0.0120 | 173,392,424 | 7.84 | 0.65 | OK |
| coroutines | 239 | PASS | P4 (1920x1080) | 0.8216 | 0.1118 | 18,543,260 | 7.35 | 0.61 | OK |
| OpenMP | 122 | PASS | P4 (2048x2048) | 1.8310 | 0.2180 | 19,239,927 | 8.40 | 0.70 | OK |
| MPI+OpenMP | 230 | PASS | P4 (2048x2048) | 1.7887 | 0.4803 | 8,732,512 | 3.72 | 0.31 | OK |

**Methodology notes.**

- Original LLM-generated C++ defaults are preserved (`1920x1080` for async/par_algo/coroutines vs `2048x2048` for OpenMP/MPI), so raw runtimes (`T_1`, `T_12`) should not be compared directly across resolutions — compare `Throughput (px/s)` instead.
- `par_algo` retains its original cardioid / period-2 bulb early-exit optimization, which accounts for its higher pixel throughput versus the pure iterative variants.

## Per-thread medians

| Variant | Threads | Median time (s) | Throughput (px/s) | Speedup | Efficiency | Effective cores | Image |
|---|---:|---:|---:|---:|---:|---:|---|
| async | 1 | 1.6117 | 1,286,584 | 1.00 | 1.00 | 0.99 | P4 1920x1080 |
| async | 2 | 0.8034 | 2,581,130 | 2.01 | 1.00 | 1.97 | P4 1920x1080 |
| async | 4 | 0.4112 | 5,042,949 | 3.92 | 0.98 | 3.83 | P4 1920x1080 |
| async | 6 | 0.2869 | 7,228,361 | 5.62 | 0.94 | 5.29 | P4 1920x1080 |
| async | 8 | 0.2170 | 9,556,905 | 7.43 | 0.93 | 7.18 | P4 1920x1080 |
| async | 10 | 0.2005 | 10,340,288 | 8.04 | 0.80 | 7.82 | P4 1920x1080 |
| async | 12 | 0.1742 | 11,906,430 | 9.25 | 0.77 | 7.76 | P4 1920x1080 |
| coroutines | 1 | 0.8216 | 2,523,899 | 1.00 | 1.00 | 0.97 | P4 1920x1080 |
| coroutines | 2 | 0.4080 | 5,082,951 | 2.01 | 1.01 | 1.92 | P4 1920x1080 |
| coroutines | 4 | 0.2097 | 9,889,261 | 3.92 | 0.98 | 3.49 | P4 1920x1080 |
| coroutines | 6 | 0.1484 | 13,977,661 | 5.54 | 0.92 | 5.12 | P4 1920x1080 |
| coroutines | 8 | 0.1180 | 17,572,137 | 6.96 | 0.87 | 6.52 | P4 1920x1080 |
| coroutines | 10 | 0.1023 | 20,262,268 | 8.03 | 0.80 | 7.41 | P4 1920x1080 |
| coroutines | 12 | 0.1118 | 18,543,260 | 7.35 | 0.61 | 4.99 | P4 1920x1080 |
| MPI+OpenMP | 1 | 1.7887 | 2,344,890 | 1.00 | 1.00 | 0.99 | P4 2048x2048 |
| MPI+OpenMP | 2 | 0.8884 | 4,721,449 | 2.01 | 1.01 | 1.87 | P4 2048x2048 |
| MPI+OpenMP | 4 | 0.8754 | 4,791,284 | 2.04 | 0.51 | 2.00 | P4 2048x2048 |
| MPI+OpenMP | 6 | 0.7549 | 5,555,811 | 2.37 | 0.39 | 2.47 | P4 2048x2048 |
| MPI+OpenMP | 8 | 0.6238 | 6,724,109 | 2.87 | 0.36 | 3.05 | P4 2048x2048 |
| MPI+OpenMP | 10 | 0.5288 | 7,931,305 | 3.38 | 0.34 | 3.47 | P4 2048x2048 |
| MPI+OpenMP | 12 | 0.4803 | 8,732,512 | 3.72 | 0.31 | 3.95 | P4 2048x2048 |
| OpenMP | 1 | 1.8310 | 2,290,718 | 1.00 | 1.00 | 1.00 | P4 2048x2048 |
| OpenMP | 2 | 0.9480 | 4,424,371 | 1.93 | 0.97 | 1.93 | P4 2048x2048 |
| OpenMP | 4 | 0.4760 | 8,811,563 | 3.85 | 0.96 | 3.75 | P4 2048x2048 |
| OpenMP | 6 | 0.3240 | 12,945,383 | 5.65 | 0.94 | 5.27 | P4 2048x2048 |
| OpenMP | 8 | 0.2510 | 16,710,375 | 7.29 | 0.91 | 6.70 | P4 2048x2048 |
| OpenMP | 10 | 0.2370 | 17,697,485 | 7.73 | 0.77 | 6.97 | P4 2048x2048 |
| OpenMP | 12 | 0.2180 | 19,239,927 | 8.40 | 0.70 | 7.65 | P4 2048x2048 |
| par_algo | 1 | 0.0938 | 22,113,211 | 1.00 | 1.00 | 0.68 | P4 1920x1080 |
| par_algo | 2 | 0.0463 | 44,820,058 | 2.03 | 1.01 | 1.48 | P4 1920x1080 |
| par_algo | 4 | 0.0242 | 85,802,954 | 3.88 | 0.97 | 1.81 | P4 1920x1080 |
| par_algo | 6 | 0.0176 | 118,039,506 | 5.34 | 0.89 | 2.51 | P4 1920x1080 |
| par_algo | 8 | 0.0141 | 147,429,790 | 6.67 | 0.83 | 3.41 | P4 1920x1080 |
| par_algo | 10 | 0.0123 | 168,298,028 | 7.61 | 0.76 | 4.36 | P4 1920x1080 |
| par_algo | 12 | 0.0120 | 173,392,424 | 7.84 | 0.65 | 4.73 | P4 1920x1080 |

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
