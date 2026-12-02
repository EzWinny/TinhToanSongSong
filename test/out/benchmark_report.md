# HPC Mandelbrot benchmark report

- Generated: 2026-12-02 13:21:04
- Machine: 12 logical CPUs; Python 3.14.7
- Compiler: g++ (MinGW-W64 UCRT64); flags `-O3 -Wall -Wextra`
- Trials: 3 per thread count; per-run timeout: 30 s
- Thread sweep: [1, 2, 4, 8, 12]

## Summary

| Variant | LOC | Compile | Format (W×H) | T_1 (s) | T_max (s) | Max Throughput (px/s) | Max Speedup | Status |
|---|---|---|---|---|---|---|---|---|
| async | 157 | PASS | P4 (1920x1080) | 1.5429 | 0.1608 | 12,894,560 | 9.59 | OK |
| par_algo | 188 | PASS | P4 (1920x1080) | 0.0897 | 0.0103 | 200,871,840 | 8.69 | OK |
| coroutines | 239 | PASS | P4 (1920x1080) | 0.7839 | 0.0843 | 24,612,083 | 9.30 | OK |
| OpenMP | 122 | PASS | P4 (2048x2048) | 1.7780 | 0.2160 | 19,418,074 | 8.23 | OK |
| MPI+OpenMP | 230 | PASS | P4 (2048x2048) | 0.1942 | 0.1764 | 23,776,020 | 1.10 | OK |

## Per-thread medians

| Variant | Threads | Median time (s) | Throughput (px/s) | Speedup | Image |
|---|---:|---:|---:|---:|---|
| async | 1 | 1.5429 | 1,343,945 | 1.00 | P4 1920x1080 |
| async | 2 | 0.7720 | 2,686,035 | 2.00 | P4 1920x1080 |
| async | 4 | 0.4052 | 5,117,688 | 3.81 | P4 1920x1080 |
| async | 8 | 0.2124 | 9,761,057 | 7.26 | P4 1920x1080 |
| async | 12 | 0.1608 | 12,894,560 | 9.59 | P4 1920x1080 |
| coroutines | 1 | 0.7839 | 2,645,117 | 1.00 | P4 1920x1080 |
| coroutines | 2 | 0.3948 | 5,252,147 | 1.99 | P4 1920x1080 |
| coroutines | 4 | 0.2080 | 9,971,340 | 3.77 | P4 1920x1080 |
| coroutines | 8 | 0.1088 | 19,061,101 | 7.21 | P4 1920x1080 |
| coroutines | 12 | 0.0843 | 24,612,083 | 9.30 | P4 1920x1080 |
| MPI+OpenMP | 1 | 0.1942 | 21,595,189 | 1.00 | P4 2048x2048 |
| MPI+OpenMP | 2 | 0.1916 | 21,891,511 | 1.01 | P4 2048x2048 |
| MPI+OpenMP | 4 | 0.1764 | 23,776,020 | 1.10 | P4 2048x2048 |
| OpenMP | 1 | 1.7780 | 2,359,001 | 1.00 | P4 2048x2048 |
| OpenMP | 2 | 0.8830 | 4,750,061 | 2.01 | P4 2048x2048 |
| OpenMP | 4 | 0.4630 | 9,058,972 | 3.84 | P4 2048x2048 |
| OpenMP | 8 | 0.2400 | 17,476,267 | 7.41 | P4 2048x2048 |
| OpenMP | 12 | 0.2160 | 19,418,074 | 8.23 | P4 2048x2048 |
| par_algo | 1 | 0.0897 | 23,108,298 | 1.00 | P4 1920x1080 |
| par_algo | 2 | 0.0447 | 46,429,771 | 2.01 | P4 1920x1080 |
| par_algo | 4 | 0.0238 | 87,001,762 | 3.76 | P4 1920x1080 |
| par_algo | 8 | 0.0137 | 151,545,714 | 6.56 | P4 1920x1080 |
| par_algo | 12 | 0.0103 | 200,871,840 | 8.69 | P4 1920x1080 |

## Image verification details

| File | Format | W x H | Payload bytes | Zero bytes | Status |
|---|---|---:|---:|---:|---|
| async_t1.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t12.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t2.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t4.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| async_t8.pgm | P4 | 1920x1080 | 259200 | 69.33% | VALID |
| coro_t1.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t12.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t2.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t4.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| coro_t8.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| mpi_p1.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p2.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| mpi_p4.pgm | P4 | 2048x2048 | 524288 | 82.74% | VALID |
| omp_t1.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t12.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t2.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t4.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| omp_t8.pgm | P4 | 2048x2048 | 524288 | 82.75% | VALID |
| par_algo_t1.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t12.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t2.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t4.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |
| par_algo_t8.pgm | P4 | 1920x1080 | 259200 | 84.65% | VALID |

## Notes

- -t unsupported; used fallback
- Compiler warnings captured: 0.

## Artifacts

- Raw + aggregate metrics: `out\benchmark_summary.csv`
- Charts: `out\hpc_benchmark_charts.png`
- Render grid: `out\rendered_mandelbrot_grid.png`
- Converted previews: `out\previews/`
