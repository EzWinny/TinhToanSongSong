# Mandelbrot HPC benchmark suite

## Run

```powershell
cd test
python benchmark_suite.py
```

The script compiles `src/*.cpp` into `bin/`, benchmarks them, verifies and converts images,
writes `out/benchmark_summary.csv`, `out/benchmark_report.md` and the two figures, then
builds and auto-opens `out/dashboard.html` in the default browser. Missing Python packages
are installed automatically from `requirements.txt`.

## Apps required for the `g++` commands (all installed here)

| App | Provides | Installed version |
|---|---|---|
| Python 3.9+ with `pip` | runs the suite; `matplotlib`, `numpy`, `pillow`, `psutil` (CPU time) | 3.14.7 |
| WinLibs MinGW-W64 UCRT64 | `g++` (C++11/17/20), `libgomp` for `-fopenmp` | 16.2.0 r3 |
| MSYS2 UCRT64 | `C:\msys64\ucrt64\include` + `lib` searched by `g++` | `ucrt64` |
| oneAPI TBB (MSYS2 package) | `tbb/parallel_for.h`, `libtbb12.dll.a`, `libtbb12.dll` | 2023.1.0-1 |
| MS-MPI SDK (MSYS2 package) | `mpi.h`, `libmsmpi.dll.a` for `-lmsmpi` | 10.1.1-27 |
| Microsoft MPI runtime | `mpiexec.exe` to launch `mpi.exe` | 10.1.12498.52 |
| Default web browser | opens the final `dashboard.html` | Zen Browser |

PATH: `g++` (WinLibs `mingw64\bin`), `C:\msys64\ucrt64\bin`, and
`C:\Program Files\Microsoft MPI\Bin` (for `mpiexec`). `LIBRARY_PATH` includes
`C:\msys64\ucrt64\lib` so `-ltbb12` and `-lmsmpi` resolve.

### Reinstalling the apps on a fresh Windows machine

```powershell
# 1. Compiler: g++ with OpenMP (add its mingw64\bin to PATH)
winget install --id BrechtSanders.WinLibs.POSIX.UCRT

# 2. MSYS2 UCRT64, then TBB + MS-MPI headers/libraries
winget install --id MSYS2.MSYS2
C:\msys64\usr\bin\pacman -S --noconfirm mingw-w64-ucrt-x86_64-toolchain `
    mingw-w64-ucrt-x86_64-tbb mingw-w64-ucrt-x86_64-msmpi
# Add C:\msys64\ucrt64\bin to PATH and C:\msys64\ucrt64\lib to LIBRARY_PATH

# 3. MPI launcher runtime (add C:\Program Files\Microsoft MPI\Bin to PATH)
winget install --id Microsoft.MicrosoftMPI

# 4. Python packages (the script also does this automatically if missing)
python -m pip install -r requirements.txt
```

## Compiler commands used (libraries must follow the source file)

```powershell
g++ -O3 -Wall -Wextra -std=c++11 src/async.cpp -o bin/async.exe
g++ -O3 -Wall -Wextra -std=c++17 src/par_algo.cpp -ltbb12 -o bin/par_algo.exe
g++ -O3 -Wall -Wextra -std=c++20 src/coro.cpp -o bin/coro.exe
g++ -O3 -Wall -Wextra -std=c++17 -fopenmp src/omp.cpp -o bin/omp.exe
g++ -O3 -Wall -Wextra -std=c++17 -fopenmp src/mpi.cpp -lmsmpi -o bin/mpi.exe
```

Note: `mpi.cpp` accepts `-p` rather than `-t`; the suite retries without `-t` automatically.
In PowerShell, run a local executable as `.\bin\omp.exe`, not `bin\omp.exe`.
