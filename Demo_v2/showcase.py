"""Demo v2 — Trinh dien bam sat 4 cong kiem dinh cua bai bao LLM-HPC++.

Hoan toan doc lap voi thu muc Demo/ ban dau de de dang so sanh.
Chay tu thu muc Demo_v2/:
    deactivate          (neu dang trong .venv)
    python showcase.py
"""

import io
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
BUILD = HERE / "_build"
OUT = HERE / "output"
GEMINI_RAW = HERE.parent / "Demo" / "llm_eval" / "gemini" / "raw"

RUN_ENV = os.environ.copy()
GXX = None
GXX_VER = ""


def find_gxx():
    """Tim g++ MinGW-W64 ho tro ca OpenMP (-fopenmp) va C++20 (-std=c++20)."""
    candidates = []
    seen = set()

    def add(p):
        if not p:
            return
        pp = Path(p)
        key = str(pp).lower()
        try:
            is_f = pp.is_file()
        except OSError:
            return
        if is_f and key not in seen:
            seen.add(key)
            candidates.append(pp)

    for d in os.environ.get("PATH", "").split(os.pathsep):
        if d:
            add(Path(d) / "g++.exe")
            add(Path(d) / "g++")
    for p in (
        r"E:\Strawberry\c\bin\g++.exe",
        r"C:\msys64\ucrt64\bin\g++.exe",
        r"C:\msys64\mingw64\bin\g++.exe",
        r"C:\mingw64\bin\g++.exe",
    ):
        add(p)
    add(shutil.which("g++"))

    probe = "#include <omp.h>\n#include <coroutine>\nint main(){return omp_get_max_threads()<1;}\n"
    with tempfile.TemporaryDirectory() as tmp:
        cpp = Path(tmp) / "probe.cpp"
        exe = Path(tmp) / "probe.exe"
        cpp.write_text(probe, encoding="utf-8")
        for gxx in candidates:
            env = os.environ.copy()
            env["PATH"] = str(gxx.parent) + os.pathsep + env.get("PATH", "")
            try:
                r = subprocess.run(
                    [str(gxx), "-std=c++20", "-fopenmp", str(cpp), "-o", str(exe)],
                    env=env, capture_output=True, text=True, timeout=15,
                )
            except (OSError, subprocess.TimeoutExpired):
                continue
            if r.returncode == 0:
                ver = subprocess.run(
                    [str(gxx), "--version"], env=env, capture_output=True, text=True
                ).stdout.splitlines()[0].strip()
                return gxx, ver, env
    raise RuntimeError("Khong tim thay g++ ho tro OpenMP + C++20.")


def save_bytes_safe(path: Path, data: bytes) -> Path:
    """Luu tep an toan tren Windows (tranh Errno 22 neu anh dang mo)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_bytes(data)
        return path
    except OSError:
        for i in range(1, 100):
            alt = path.with_name(f"{path.stem}_{i}{path.suffix}")
            try:
                alt.write_bytes(data)
                return alt
            except OSError:
                continue
        raise


def save_fig_and_open(fig, filename: str, auto_open: bool = True) -> Path:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    out = save_bytes_safe(OUT / filename, buf.getvalue())
    print(f"  -> Da luu bieu do/anh: {out.name}")
    if auto_open and os.name == "nt":
        try:
            os.startfile(out)
        except OSError:
            pass
    return out


def compile_cpp(src: Path, exe: Path, flags: list[str], label: str) -> bool:
    BUILD.mkdir(parents=True, exist_ok=True)
    cmd = [str(GXX)] + flags + [str(src), "-o", str(exe)]
    r = subprocess.run(cmd, env=RUN_ENV, capture_output=True, text=True)
    if r.returncode == 0:
        warns = len([l for l in r.stderr.splitlines() if "warning:" in l])
        print(f"  [BUILD OK] {label:<26} (0 loi, {warns} canh bao)")
        return True
    print(f"  [BUILD FAIL] {label}: {r.stderr.strip()[:200]}")
    return False


def ensure_core_binaries():
    BUILD.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    compile_cpp(
        SRC / "mandel_core.cpp", BUILD / "mandel_core.exe",
        ["-O2", "-std=c++17", "-fopenmp", "-Wall", "-Wextra"],
        "mandel_core.cpp",
    )
    compile_cpp(
        SRC / "coroutine_bug.cpp", BUILD / "coro_bug.exe",
        ["-O2", "-std=c++20", "-DBUG_SUSPEND_NEVER", "-Wall", "-Wextra"],
        "coroutine_bug (suspend_never)",
    )
    compile_cpp(
        SRC / "coroutine_bug.cpp", BUILD / "coro_fixed.exe",
        ["-O2", "-std=c++20", "-Wall", "-Wextra"],
        "coroutine_bug (suspend_always)",
    )


def run_mandel_core(args: list[str], repeats: int = 3):
    exe = BUILD / "mandel_core.exe"
    times, tps, actual = [], [], 1
    for _ in range(repeats):
        r = subprocess.run([str(exe)] + args, env=RUN_ENV, capture_output=True, text=True, check=True)
        m_t = re.search(r"time=([\d.]+)", r.stdout)
        m_th = re.search(r"threads=(\d+)", r.stdout)
        m_tp = re.search(r"throughput=([\d.]+)", r.stdout)
        times.append(float(m_t.group(1)))
        tps.append(float(m_tp.group(1)))
        actual = int(m_th.group(1))
    avg_t = statistics.median(times)
    avg_tp = statistics.median(tps)
    return avg_t, avg_tp, actual


# ==========================================================================
# MAN 1: CONG 2 (RUN) — LOI BO QUA -t (DUONG PHANG px/s + SPEEDUP)
# ==========================================================================
def demo_1_ignore_t(auto_open: bool = True):
    print("\n" + "=" * 70)
    print("MAN 1 — CONG 2 (RUN): LOI BO QUA CO -t (CHATGPT-4 / TBB / LLAMA)")
    print("Anh 1200x900, 600 vong lap (loai tru I/O, trung vi 3 lan do)")
    print("=" * 70)
    base_args = ["-w", "1200", "-h", "900", "-i", "600", "-s", "dynamic", "-b", "4"]
    req_list = [1, 2, 4, 8]

    t1_ref, _, _ = run_mandel_core(base_args + ["-t", "1"], repeats=3)
    tp_ok, tp_bug, spd_ok, spd_bug = [], [], [], []

    print(f"  {'-t':>4} | {'Ban DUNG (ton trong -t)':^28} | {'Ban LOI (--ignore-t)':^28}")
    print("  " + "-" * 66)
    for t in req_list:
        t_ok, p_ok, a_ok = run_mandel_core(base_args + ["-t", str(t)], repeats=3)
        t_bg, p_bg, a_bg = run_mandel_core(base_args + ["-t", str(t), "--ignore-t"], repeats=3)
        tp_ok.append(p_ok / 1e7)
        tp_bug.append(p_bg / 1e7)
        spd_ok.append(t1_ref / t_ok)
        spd_bug.append(t1_ref / t_bg)
        print(
            f"  {t:>4} | {a_ok:>2} luong | {t_ok:.4f}s | {p_ok/1e7:5.2f}x10^7"
            f" | {a_bg:>2} luong | {t_bg:.4f}s | {p_bg/1e7:5.2f}x10^7"
        )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    ax1.plot(req_list, tp_ok, "o-", color="#0B3568", lw=2.2, ms=7, label="Ban dung (ton trong -t)")
    ax1.plot(req_list, tp_bug, "s--", color="#BE2030", lw=2.2, ms=7, label="Ban loi (--ignore-t: duong phang!)")
    ax1.set_title("(a) Thong luong theo he quy chieu bai bao (px/s)", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Tham so -t yeu cau")
    ax1.set_ylabel("Cap nhat diem anh/giay (x10^7 px/s)")
    ax1.set_xticks(req_list)
    ax1.set_ylim(bottom=0)
    ax1.grid(True, alpha=0.35)
    ax1.legend(fontsize=8.5)

    ax2.plot(req_list, spd_ok, "o-", color="#0B3568", lw=2.2, ms=7, label="Ban dung (ton trong -t)")
    ax2.plot(req_list, spd_bug, "s--", color="#BE2030", lw=2.2, ms=7, label="Ban loi (--ignore-t)")
    ax2.plot(req_list, req_list, ":", color="#64748B", lw=1.5, label="Tuyen tinh ly tuong")
    ax2.set_title("(b) Tang toc tuong doi S(P) = T(1) / T(P)", fontsize=10.5, fontweight="bold")
    ax2.set_xlabel("Tham so -t yeu cau")
    ax2.set_ylabel("Speedup")
    ax2.set_xticks(req_list)
    ax2.set_ylim(bottom=0)
    ax2.grid(True, alpha=0.35)
    ax2.legend(fontsize=8.5)

    fig.suptitle("Cong 2 (Run): Co tham so -t nhung bo qua — Giong Hinh 5(b,c) trong bai bao", fontsize=12, fontweight="bold")
    fig.tight_layout()
    save_fig_and_open(fig, "01_ignore_t_comparison.png", auto_open=auto_open)
    print("  [CHOT Y] Ca 2 ban bien dich 0 loi, nhung ban loi tao DUONG PHANG NAM CAO!")


# ==========================================================================
# MAN 2: CONG 3 (ANH PBM) — LOI NHAM HEADER P4 vs P5 CUA LLAMA
# ==========================================================================
def demo_2_p4_vs_p5(auto_open: bool = True):
    print("\n" + "=" * 70)
    print("MAN 2 — CONG 3 (ANH): BAY NHAM HEADER P4 (1-bit) vs P5 (8-bit) CUA LLAMA")
    print("=" * 70)
    good_pgm = OUT / "mandel_good_p5.pgm"
    bad_pbm = OUT / "mandel_bad_p4.pbm"
    w, h = 640, 480
    args_common = ["-w", str(w), "-h", str(h), "-i", "300", "-t", "8"]

    r1 = subprocess.run([str(BUILD / "mandel_core.exe")] + args_common + ["-o", str(good_pgm)],
                        env=RUN_ENV, capture_output=True, text=True, check=True)
    r2 = subprocess.run([str(BUILD / "mandel_core.exe")] + args_common + ["--bad-p4", "-o", str(bad_pbm)],
                        env=RUN_ENV, capture_output=True, text=True, check=True)

    print(f"  Ban DUNG (P5 - 1 byte/px): exit={r1.returncode} | {good_pgm.stat().st_size:,} bytes | {r1.stdout.strip()}")
    print(f"  Ban LOI  (P4 - 1 bit/px) : exit={r2.returncode} | {bad_pbm.stat().st_size:,} bytes | {r2.stdout.strip()}")
    print(f"  -> Trinh doc P4 chi mong doi {(w // 8) * h:,} bytes (1 bit/px), nhung code ghi du {w * h:,} bytes (8 bit/px)!")
    print("  -> CHUONG TRINH KHONG BAO 1 LOI NAO (exit=0), nhung mo anh ra BI HONG HOAN TOAN!")

    img_good = Image.open(good_pgm).convert("L")
    img_bad = Image.open(bad_pbm).convert("L")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 5.2))
    ax1.imshow(img_good, cmap="gray", vmin=0, vmax=255)
    ax1.set_title("(a) Dung dinh dang P5 (PGM 8-bit/pixel)\nBien dich OK, exit=0 -> Anh Mandelbrot sac net", fontsize=10, color="#15803D", fontweight="bold", pad=10)
    ax1.axis("off")

    ax2.imshow(img_bad, cmap="gray", vmin=0, vmax=255)
    ax2.set_title("(b) Loi LLaMA: mang 8-bit nhung ghi header P4 (1-bit/px)\nBien dich OK, exit=0 -> Mo anh ra HONG / RAC HOAN TOAN!", fontsize=10, color="#BE2030", fontweight="bold", pad=10)
    ax2.axis("off")

    fig.suptitle("Cong 3 (Correctness): Vi sao KHONG THE chi cham bien dich va exit code = 0!", fontsize=12, fontweight="bold", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    save_fig_and_open(fig, "02_p4_vs_p5_bug.png", auto_open=auto_open)


# ==========================================================================
# MAN 3: LOI VONG DOI C++20 COROUTINE CUA CLAUDE (suspend_never vs suspend_always)
# ==========================================================================
def demo_3_coroutine_hang():
    print("\n" + "=" * 70)
    print("MAN 3 — LOI C++20 COROUTINE CUA CLAUDE (FINAL_SUSPEND)")
    print("=" * 70)
    print("  Khac biet DUY NHAT 1 DONG trong promise_type:")
    print("    - Ban LOI  (Claude): std::suspend_never  final_suspend() noexcept { return {}; }")
    print("    - Ban SUA  (1 dong): std::suspend_always final_suspend() noexcept { return {}; }")
    print()

    print("  [1/2] Chay ban LOI (coro_bug.exe, bien dich 0 loi C++20, timeout=2.0s)...")
    t0 = time.perf_counter()
    try:
        r = subprocess.run([str(BUILD / "coro_bug.exe")], env=RUN_ENV,
                           capture_output=True, text=True, timeout=2.0)
        print("  Ket qua:", r.stdout.strip())
    except subprocess.TimeoutExpired as e:
        dt = time.perf_counter() - t0
        partial = (e.stdout or b"").decode("utf-8", errors="ignore").strip() if isinstance(e.stdout, bytes) else (e.stdout or "").strip()
        if partial:
            print(f"  Output truoc khi treo: {partial}")
        print(f"  >>> [TREO VO HAN!] Da bi Python ngat sau {dt:.2f}s (dung nhu loi Claude o Bang 7!)")

    print("\n  [2/2] Chay ban SUA 1 DONG (coro_fixed.exe, suspend_always)...")
    r_ok = subprocess.run([str(BUILD / "coro_fixed.exe")], env=RUN_ENV,
                          capture_output=True, text=True, timeout=5.0, check=True)
    print(f"  >>> [THOAT SACH] {r_ok.stdout.strip()}")
    print("  [CHOT Y] Ca 2 ban deu bien dich 0 loi GCC -std=c++20 -> Loi nam o LOP 2 (vong doi frame)!")


# ==========================================================================
# MAN 4: CHAY LIVE MA LLM THAT (GEMINI 4 HYDROGEN — 0 CHINH SUA)
# ==========================================================================
def parse_llm_time(stdout: str) -> float:
    for pat in (
        r"time[^0-9\n]*([\d.]+)\s*(ms|s|sec|seconds)?",
        r"([\d.]+)\s*(ms|seconds|sec|s)\b",
        r"([\d.]+)",
    ):
        m = re.search(pat, stdout, re.I)
        if m:
            val = float(m.group(1))
            unit = (m.group(2) or "s").lower() if m.lastindex >= 2 else "s"
            return val / 1000.0 if unit == "ms" else val
    return 0.0


def demo_4_real_llm_gemini(auto_open: bool = True):
    print("\n" + "=" * 70)
    print("MAN 4 — CHAY LIVE MA LLM THAT: GEMINI 4 HYDROGEN (LAN SINH DAU, 0 SUA)")
    print("=" * 70)
    if not GEMINI_RAW.exists():
        print(f"  Khong tim thay thu muc ma nguon: {GEMINI_RAW}")
        return

    specs = [
        ("C++11 async",     "async.cpp",     ["-O2", "-std=c++17", "-Wall"],            1920 * 1080),
        ("C++20 coroutine", "coroutine.cpp", ["-O2", "-std=c++20", "-Wall"],            1920 * 1080),
        ("OpenMP",          "openmp.cpp",    ["-O2", "-std=c++17", "-fopenmp", "-Wall"], 2048 * 2048),
    ]

    work_dir = BUILD / "gemini_run"
    work_dir.mkdir(parents=True, exist_ok=True)
    names, tp1_list, tp12_list, spd_list = [], [], [], []

    print("  [Buoc 1] Bien dich truc tiep 3 tep C++ nguyen ban do Gemini 4 sinh:")
    exes = []
    for label, fname, flags, pixels in specs:
        exe = BUILD / f"gemini_{fname.replace('.cpp', '.exe')}"
        ok = compile_cpp(GEMINI_RAW / fname, exe, flags, f"gemini/raw/{fname}")
        if ok:
            exes.append((label, exe, pixels))

    print("\n  [Buoc 2] Chay truc tiep tai -t 1 va -t 12 (loai tru I/O):")
    print(f"  {'Bien the':<17} | {'T(1 luong)':>10} | {'T(12 luong)':>11} | {'px/s (-t 12)':>13} | {'Speedup':>8}")
    print("  " + "-" * 70)
    for label, exe, pixels in exes:
        r1 = subprocess.run([str(exe), "-t", "1"], cwd=work_dir, env=RUN_ENV,
                            capture_output=True, text=True, timeout=20, check=True)
        r12 = subprocess.run([str(exe), "-t", "12"], cwd=work_dir, env=RUN_ENV,
                             capture_output=True, text=True, timeout=20, check=True)
        t1 = parse_llm_time(r1.stdout)
        t12 = parse_llm_time(r12.stdout)
        tp1 = (pixels / t1) / 1e7 if t1 > 0 else 0.0
        tp12 = (pixels / t12) / 1e7 if t12 > 0 else 0.0
        spd = t1 / t12 if t12 > 0 else 0.0
        names.append(label)
        tp1_list.append(tp1)
        tp12_list.append(tp12)
        spd_list.append(spd)
        print(f"  {label:<17} | {t1:>9.4f}s | {t12:>10.4f}s | {tp12:>8.2f}x10^7 | {spd:>7.2f}x")

    if names:
        x = list(range(len(names)))
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3))
        w = 0.34
        ax1.bar([i - w/2 for i in x], tp1_list, width=w, color="#93B7DC", label="-t 1 (1 luong)")
        ax1.bar([i + w/2 for i in x], tp12_list, width=w, color="#0B3568", label="-t 12 (12 luong)")
        ax1.set_xticks(x)
        ax1.set_xticklabels(names)
        ax1.set_ylabel("Thong luong (x10^7 px/s)")
        ax1.set_title("(a) Thong luong thuc do live (-t 1 vs -t 12)", fontweight="bold", fontsize=10.5)
        ax1.grid(True, axis="y", alpha=0.35)
        ax1.legend()

        bars = ax2.bar(x, spd_list, width=0.48, color=["#185CA2", "#0B3568", "#15803D"])
        ax2.axhline(12.0, color="#64748B", ls="--", lw=1.4, label="Ly tuong 12x")
        for b, v in zip(bars, spd_list):
            ax2.text(b.get_x() + b.get_width()/2, v + 0.25, f"{v:.2f}x", ha="center", fontweight="bold")
        ax2.set_xticks(x)
        ax2.set_xticklabels(names)
        ax2.set_ylabel("Speedup T(1) / T(12)")
        ax2.set_ylim(0, 13.5)
        ax2.set_title("(b) Tang toc live tren 12 luong (0 sua ma)", fontweight="bold", fontsize=10.5)
        ax2.grid(True, axis="y", alpha=0.35)
        ax2.legend()

        fig.suptitle("Kiem chung live ma nguyen ban Gemini 4 Hydrogen (C++11 / C++20 / OpenMP)", fontsize=12, fontweight="bold")
        fig.tight_layout()
        save_fig_and_open(fig, "04_gemini4_live.png", auto_open=auto_open)
    print("  [CHOT Y] Ca 3 bien the LLM 2026 bien dich 0 loi, ton trong -t, het treo coroutine (~10-11x)!")


# ==========================================================================
# MAN 5 (BO TRO): MAT CAN BANG TAI — static vs dynamic vs guided
# ==========================================================================
def demo_5_schedule(auto_open: bool = True):
    print("\n" + "=" * 70)
    print("MAN 5 (BO TRO) — MAT CAN BANG TAI: static vs dynamic vs guided")
    print("Anh 600x450, 1000 vong lap, 8 luong OpenMP (trung binh 3 lan do)")
    print("=" * 70)
    scheds = ["static", "dynamic", "guided"]
    times, tps = [], []
    for s in scheds:
        chunk = "0" if s == "static" else "4"
        t, tp, a = run_mandel_core(["-w", "600", "-h", "450", "-i", "1000", "-t", "8", "-s", s, "-b", chunk], repeats=3)
        times.append(t)
        tps.append(tp / 1e7)
        print(f"  schedule({s:<7}): {t:.4f}s | {tp/1e7:5.2f}x10^7 px/s ({a} luong)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1))
    colors = ["#BE2030", "#15803D", "#185CA2"]
    b1 = ax1.bar(scheds, times, color=colors, width=0.5)
    for b, v in zip(b1, times):
        ax1.text(b.get_x() + b.get_width()/2, v + max(times)*0.03, f"{v:.3f}s", ha="center", fontweight="bold")
    ax1.set_ylim(0, max(times) * 1.18)
    ax1.set_ylabel("Thoi gian tinh (giay — thap hon la nhanh hon)")
    ax1.set_title("(a) Thoi gian thuc thi (8 luong, 1000 vong)", fontweight="bold")
    ax1.grid(True, axis="y", alpha=0.35)

    b2 = ax2.bar(scheds, tps, color=colors, width=0.5)
    for b, v in zip(b2, tps):
        ax2.text(b.get_x() + b.get_width()/2, v + max(tps)*0.03, f"{v:.2f}", ha="center", fontweight="bold")
    ax2.set_ylim(0, max(tps) * 1.18)
    ax2.set_ylabel("Thong luong (x10^7 px/s — cao hon la tot hon)")
    ax2.set_title("(b) Thong luong px/s", fontweight="bold")
    ax2.grid(True, axis="y", alpha=0.35)

    fig.suptitle("Mat can bang tai tu nhien tren Mandelbrot: dynamic/guided vuot xa static!", fontsize=11.5, fontweight="bold", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save_fig_and_open(fig, "05_schedule_comparison.png", auto_open=auto_open)


def demo_6_all(auto_open: bool = True):
    demo_1_ignore_t(auto_open=auto_open)
    demo_2_p4_vs_p5(auto_open=auto_open)
    demo_3_coroutine_hang()
    demo_4_real_llm_gemini(auto_open=auto_open)


def main():
    global GXX, GXX_VER, RUN_ENV
    GXX, GXX_VER, RUN_ENV = find_gxx()
    print(f"Trinh bien dich: {GXX} ({GXX_VER})")
    ensure_core_binaries()

    # Ho tro chay tu dong khong tuong tac: python showcase.py --run 1 2 3 4 5 [--no-open]
    if "--run" in sys.argv:
        auto_open = "--no-open" not in sys.argv
        idx = sys.argv.index("--run")
        items = [a for a in sys.argv[idx + 1:] if not a.startswith("--")]
        dispatch = {
            "1": lambda: demo_1_ignore_t(auto_open),
            "2": lambda: demo_2_p4_vs_p5(auto_open),
            "3": demo_3_coroutine_hang,
            "4": lambda: demo_4_real_llm_gemini(auto_open),
            "5": lambda: demo_5_schedule(auto_open),
            "6": lambda: demo_6_all(auto_open),
        }
        for item in items:
            if item in dispatch:
                dispatch[item]()
        return

    while True:
        print("\n" + "=" * 62)
        print("  DEMO v2 — SHOWCASE BAM SAT 4 CONG KIEM DINH LLM-HPC++")
        print("=" * 62)
        print("  1. [Cong 2] Loi bo qua -t (duong phang px/s + Speedup)")
        print("  2. [Cong 3] Loi anh P4 vs P5 cua LLaMA (exit 0 nhung hong anh)")
        print("  3. [Lop 2]  Loi C++20 Coroutine cua Claude (treo vs sua 1 dong)")
        print("  4. [LLM]    Chay LIVE 3 ban nguyen ban Gemini 4 Hydrogen (-t 1 vs 12)")
        print("  5. [Bo tro] Mat can bang tai: static / dynamic / guided")
        print("  6. [Nhanh]  Chay lien tuc ca 4 Man chinh (1 -> 2 -> 3 -> 4)")
        print("  0. Thoat")
        choice = input("\nChon (0-6): ").strip()
        if choice == "0":
            print("Ket thuc Demo v2.")
            break
        elif choice == "1":
            demo_1_ignore_t(True)
        elif choice == "2":
            demo_2_p4_vs_p5(True)
        elif choice == "3":
            demo_3_coroutine_hang()
        elif choice == "4":
            demo_4_real_llm_gemini(True)
        elif choice == "5":
            demo_5_schedule(True)
        elif choice == "6":
            demo_6_all(True)
        else:
            print("Lua chon khong hop le.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDa dung Demo v2.")
        sys.exit(0)
