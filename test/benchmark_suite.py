#!/usr/bin/env python3
"""HPC Mandelbrot benchmark suite: compile, time, verify images, chart, report.

Run from anywhere:  python benchmark_suite.py
Layout (relative to this file): src/*.cpp -> bin/*.exe -> out/*
"""
from __future__ import annotations

import base64
import csv
import html
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# 0. Dependencies (install only what is actually missing)
# ---------------------------------------------------------------------------
_MISSING = []
for _mod, _pip in (("matplotlib", "matplotlib"), ("numpy", "numpy"), ("PIL", "pillow")):
    try:
        __import__(_mod)
    except ImportError:
        _MISSING.append(_pip)
if _MISSING:
    _req = ROOT / "requirements.txt"
    print("[setup] installing:", ", ".join(_MISSING))
    subprocess.check_call([sys.executable, "-m", "pip", "install",
                           "-r", str(_req)] if _req.exists() else
                          [sys.executable, "-m", "pip", "install", *_MISSING])

import matplotlib
matplotlib.use("Agg")  # headless; results are shown via out/dashboard.html at the end
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SRC, BIN, OUT = ROOT / "src", ROOT / "bin", ROOT / "out"
PREVIEWS = OUT / "previews"
TIMEOUT_S = 30.0
TRIALS = 3
IMAGE_SUFFIXES = (".pgm", ".pbm", ".ppm", ".png")


def save_figure(fig, path, **kwargs):
    """Write a PNG with retry: a previously opened Windows viewer may briefly lock it."""
    for _ in range(5):
        try:
            fig.savefig(path, **kwargs)
            return
        except OSError:
            time.sleep(0.6)
    tmp = path.with_name(f"_{path.stem}_{os.getpid()}{path.suffix}")
    fig.savefig(tmp, **kwargs)
    try:
        os.replace(tmp, path)
    except PermissionError:
        fallback = path.with_name(f"{path.stem}_updated{path.suffix}")
        fig.savefig(fallback, **kwargs)
        tmp.unlink(missing_ok=True)
        print(f"  WARNING: {path} is locked; saved {fallback} instead")

SHARED = ["async", "par_algo", "coro", "omp"]
DISPLAY_NAME = {
    "async": "async", "par_algo": "par_algo", "coro": "coroutines",
    "omp": "OpenMP", "mpi": "MPI+OpenMP",
}
# (compiler flags, linker flags -- libraries must follow the source for GCC)
COMPILE = {
    "async":    (["-std=c++11"], []),
    "par_algo": (["-std=c++17"], ["-ltbb12"]),
    "coro":     (["-std=c++20"], []),
    "omp":      (["-std=c++17", "-fopenmp"], []),
    "mpi":      (["-std=c++17", "-fopenmp"], ["-lmsmpi"]),
}

KEY_TIME_RE = re.compile(
    r"\b(?:time|runtime|elapsed|duration)\b[^\d\n]{0,100}"
    r"(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)"
    r"\s*(ms|milliseconds?|s|sec|secs|seconds?|us|\u00b5s|ns)?\b",
    re.IGNORECASE,
)
ANY_TIME_RE = re.compile(
    r"(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\s*(ms|milliseconds?|s|sec|secs|seconds?|us|\u00b5s|ns)\b",
    re.IGNORECASE,
)
UNIT = {
    "ms": 1e-3, "millisecond": 1e-3, "milliseconds": 1e-3,
    "s": 1.0, "sec": 1.0, "secs": 1.0, "second": 1.0, "seconds": 1.0,
    "us": 1e-6, "\u00b5s": 1e-6, "ns": 1e-9,
}


# ---------------------------------------------------------------------------
# Stage 1: LOC + compilation
# ---------------------------------------------------------------------------
def count_loc(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    code = [l for l in lines if l.strip() and not l.strip().startswith(("//", "/*", "*", "*/"))]
    return {"total": len(lines), "code": len(code)}


def stage1():
    for d in (BIN, OUT, PREVIEWS):
        d.mkdir(parents=True, exist_ok=True)
    result = {}
    for name, (cflags, ldflags) in COMPILE.items():
        src = SRC / f"{name}.cpp"
        loc = count_loc(src) if src.exists() else {"total": 0, "code": 0}
        entry = {"loc": loc, "status": "FAIL", "warnings": [], "log": ""}
        if not src.exists():
            entry["log"] = f"missing source: {src}"
            print(f"  {name:9s} LOC={loc['total']:4d}  FAIL (missing source)")
        else:
            cmd = ["g++", "-O3", "-Wall", "-Wextra", *cflags, str(src),
                   *ldflags, "-o", str(BIN / f"{name}.exe")]
            p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, errors="replace")
            log = (p.stdout + p.stderr).strip()
            entry["log"] = log
            entry["status"] = "PASS" if p.returncode == 0 else "FAIL"
            entry["warnings"] = [l for l in log.splitlines() if "warning:" in l.lower()]
            print(f"  {name:9s} LOC={loc['total']:4d}  {entry['status']}"
                  + (f"  ({len(entry['warnings'])} warnings)" if entry["warnings"] else ""))
            if entry["status"] == "FAIL":
                print("    " + log[:400].replace("\n", "\n    "))
        result[name] = entry
    return result


# ---------------------------------------------------------------------------
# Stage 2 helpers: run, time parsing, image discovery
# ---------------------------------------------------------------------------
def run_cmd(cmd, cwd=ROOT, timeout=TIMEOUT_S):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           errors="replace", timeout=timeout)
        return p.returncode, p.stdout + p.stderr, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout or ""
        err = e.stderr or ""
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        if isinstance(err, bytes):
            err = err.decode("utf-8", "replace")
        return None, out + err + f"\n[timeout after {timeout}s]", True


def parse_time(text: str):
    """Return seconds from 'Time: 0.123 s', '0.123s', '123 ms', etc."""
    for regex in (KEY_TIME_RE, ANY_TIME_RE):
        hits = regex.findall(text)
        if hits:
            val = float(hits[-1][0])
            unit = (hits[-1][1] or "s").lower()
            return val * UNIT.get(unit, 1.0)
    return None


def image_snapshot():
    found = {}
    for folder in (OUT, ROOT):
        for p in folder.glob("*"):
            if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES:
                found[str(p.resolve())] = p.stat().st_mtime_ns
    return found


def locate_image(before, started_ns, expected=None):
    if expected and expected.exists() and expected.stat().st_mtime_ns >= started_ns:
        return expected
    newest, newest_t = None, -1
    for p_str, old_mtime in image_snapshot().items():
        p = Path(p_str)
        if p.name.lower().endswith(".png"):
            continue
        if old_mtime > before.get(p_str, 0) or p.stat().st_mtime_ns >= started_ns:
            if p.stat().st_mtime_ns > newest_t:
                newest, newest_t = p, p.stat().st_mtime_ns
    return newest


def make_record(variant, threads, trial, rc, stdout, timed_out, image, note=""):
    t = None if timed_out else parse_time(stdout)
    if timed_out:
        status = "HANG/TIMEOUT"
    elif t is None:
        status = "NO_TIME"
    elif rc != 0:
        status = f"EXIT{rc}"
    else:
        status = "OK"
    return {
        "variant": variant, "threads": threads, "trial": trial,
        "time_s": t, "status": status, "timeout": timed_out,
        "image": str(image) if image else None, "note": note,
        "stdout": stdout[-600:].strip(),
    }


def stage2_shared(compiled):
    machines = os.cpu_count() or 1
    threads = sorted(set([1, 2, 4, 8, machines]))
    print(f"  logical CPUs={machines}; sweep={threads}")
    records = []
    for name in SHARED:
        if compiled[name]["status"] != "PASS":
            print(f"  {name}: skipped (compile FAIL)")
            continue
        for t in threads:
            times = []
            for trial in range(1, TRIALS + 1):
                expected = OUT / f"{name}_t{t}.pgm"
                before = image_snapshot()
                started = time.time_ns()
                cmd = [str(BIN / f"{name}.exe"), "-t", str(t), "-o", str(expected)]
                rc, out, to = run_cmd(cmd)
                img = locate_image(before, started, expected)
                note = ""
                # graceful fallback if -o is not understood
                if not to and (rc != 0 or img is None):
                    before2 = image_snapshot()
                    started2 = time.time_ns()
                    rc, out2, to = run_cmd([str(BIN / f"{name}.exe"), "-t", str(t)])
                    out += "\n[fallback without -o]\n" + out2
                    img = locate_image(before2, started2)
                    note = "-o unsupported; used fallback output"
                rec = make_record(name, t, trial, rc, out, to, img, note)
                records.append(rec)
                times.append(rec["time_s"])
            good = [x for x in times if x is not None]
            med = statistics.median(good) if good else None
            tag = f"{med:.4f}s" if med is not None else "HANG/TIMEOUT"
            print(f"  {name:9s} t={t:<2d} median={tag:>13s}  ({len(good)}/{TRIALS} trials)")
    return records, threads, machines


def stage2_mpi(compiled, max_threads):
    records = []
    if compiled["mpi"]["status"] != "PASS":
        print("  mpi: skipped (compile FAIL)")
        return records
    exe = str(BIN / "mpi.exe")
    mpiexec = shutil.which("mpiexec") or r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
    if not Path(mpiexec).exists() and shutil.which("mpiexec") is None:
        print("  mpi: skipped (mpiexec not found)")
        return records
    ranks = [p for p in (1, 2, 4) if p <= max_threads]
    for p in ranks:
        expected = OUT / f"mpi_p{p}.pgm"
        for trial in range(1, TRIALS + 1):
            before = image_snapshot()
            started = time.time_ns()
            cmd = [mpiexec, "-n", str(p), exe, "-t", "1", "-o", str(expected)]
            rc, out, to = run_cmd(cmd)
            img = locate_image(before, started, expected)
            note = ""
            # The reference mpi.cpp uses -p, not -t: retry without -t.
            if not to and (rc != 0 or img is None):
                before2 = image_snapshot()
                started2 = time.time_ns()
                rc, out2, to = run_cmd([mpiexec, "-n", str(p), exe, "-o", str(expected)])
                out += "\n[fallback without -t]\n" + out2
                img = locate_image(before2, started2)
                note = "-t unsupported; used fallback"
            records.append(make_record("mpi", p, trial, rc, out, to, img, note))
        good = [r["time_s"] for r in records if r["variant"] == "mpi" and r["threads"] == p
                and r["time_s"] is not None]
        med = statistics.median(good) if good else None
        print(f"  mpi       P={p:<2d} median={(f'{med:.4f}s' if med is not None else 'HANG/TIMEOUT'):>13s}")
    return records


# ---------------------------------------------------------------------------
# Stage 3: Netpbm parsing, validation, conversion, grid
# ---------------------------------------------------------------------------
def parse_netpbm(path):
    data = Path(path).read_bytes()
    info = {"path": str(path), "format": None, "width": 0, "height": 0,
            "maxval": 255, "payload_len": 0, "zero_frac": 1.0,
            "valid": False, "reason": "no file"}
    try:
        tokens = []
        i = 0
        while len(tokens) < 4 and i < len(data):
            while i < len(data) and data[i] in b" \t\r\n":
                i += 1
            if i < len(data) and data[i] == 0x23:  # comment
                while i < len(data) and data[i] != 0x0A:
                    i += 1
                continue
            start = i
            while i < len(data) and data[i] not in b" \t\r\n":
                i += 1
            if i > start:
                tokens.append((data[start:i], i))
            else:
                break
        magic = tokens[0][0].decode("ascii")
        if magic not in ("P4", "P5", "P6"):
            info["reason"] = f"bad magic {magic!r}"
            return info
        w, h = int(tokens[1][0]), int(tokens[2][0])
        maxval = int(tokens[3][0]) if magic in ("P5", "P6") and len(tokens) > 3 else 1
        hdr_end = (tokens[3][1] if magic in ("P5", "P6") and len(tokens) > 3 else tokens[2][1]) + 1
        payload = data[hdr_end:]
        expected = ((w + 7) // 8) * h if magic == "P4" else \
                   (3 if magic == "P6" else 1) * w * h * (2 if maxval > 255 else 1)
        info.update(format=magic, width=w, height=h, maxval=maxval,
                    payload_len=len(payload), expected_len=expected,
                    zero_frac=(payload.count(0) / len(payload)) if payload else 1.0)
        if len(payload) != expected:
            info["reason"] = f"length {len(payload)} != {expected}"
        elif info["zero_frac"] > 0.995:
            info["reason"] = f"all-black ({info['zero_frac']:.1%} zero bytes)"
        else:
            info["valid"] = True
            info["reason"] = "VALID"
    except Exception as exc:
        info["reason"] = f"parse error: {exc}"
    return info


def image_info_cache(records):
    cache = {}
    for r in records:
        p = r["image"]
        if p and p not in cache:
            cache[p] = parse_netpbm(p)
    return cache


def convert_png(info):
    p = Path(info["path"])
    out = PREVIEWS / (p.stem + ".png")
    data = p.read_bytes()
    tokens, i = [], 0
    while len(tokens) < 4 and i < len(data):
        while i < len(data) and data[i] in b" \t\r\n":
            i += 1
        if i < len(data) and data[i] == 0x23:
            while i < len(data) and data[i] != 0x0A:
                i += 1
            continue
        s = i
        while i < len(data) and data[i] not in b" \t\r\n":
            i += 1
        if i > s:
            tokens.append((data[s:i], i))
    magic = tokens[0][0].decode()
    end = (tokens[3][1] if magic in ("P5", "P6") else tokens[2][1]) + 1
    raw = data[end:]
    w, h = info["width"], info["height"]
    if magic == "P4":
        pixels = bytearray()
        stride = (w + 7) // 8
        for y in range(h):
            row = raw[y * stride:(y + 1) * stride]
            for x in range(w):
                bit = (row[x // 8] >> (7 - x % 8)) & 1
                pixels.append(0 if bit else 255)
        im = Image.frombytes("L", (w, h), bytes(pixels))
    elif magic == "P5":
        im = Image.frombytes("L", (w, h), raw[:w * h])
    else:
        im = Image.frombytes("RGB", (w, h), raw[:3 * w * h])
    im.save(out)
    return out


def grouped(records, cache):
    groups = {}
    for r in records:
        key = (r["variant"], r["threads"])
        g = groups.setdefault(key, {"variant": r["variant"], "threads": r["threads"],
                                    "times": [], "records": [], "image": None})
        g["records"].append(r)
        if r["time_s"] is not None:
            g["times"].append(r["time_s"])
        if r["image"] and (g["image"] is None or cache.get(r["image"], {}).get("valid")):
            g["image"] = r["image"]
    base = {}
    for g in groups.values():
        g["median"] = statistics.median(g["times"]) if g["times"] else None
        info = cache.get(g["image"]) if g["image"] else None
        g["info"] = info
        g["pixels"] = info["width"] * info["height"] if info else None
        g["throughput"] = (g["pixels"] / g["median"]) if (info and g["median"]) else None
        base.setdefault(g["variant"], {})
        if g["threads"] == 1 and g["median"]:
            base[g["variant"]]["t1"] = g["median"]
    for g in groups.values():
        t1 = base.get(g["variant"], {}).get("t1")
        g["speedup"] = (t1 / g["median"]) if (t1 and g["median"]) else None
    return groups


def stage3(records, cache, groups):
    made = []
    for path, info in cache.items():
        if info["valid"]:
            try:
                made.append(convert_png(info))
            except Exception as exc:
                print(f"  PNG conversion failed for {path}: {exc}")
    print(f"  converted {len(made)} image(s) -> {PREVIEWS}")

    # representative image per variant (prefer highest thread count)
    picks = {}
    for g in sorted(groups.values(), key=lambda x: x["threads"]):
        if g["image"]:
            picks[g["variant"]] = g
    items = [(DISPLAY_NAME.get(v, v), g) for v, g in picks.items()]
    cols = 3
    rows = max(1, math.ceil(len(items) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(5.2 * cols, 4.6 * rows), squeeze=False)
    for ax in axes.flat:
        ax.axis("off")
    for ax, (name, g) in zip(axes.flat, items):
        info = g["info"]
        status = "VALID" if info and info["valid"] else "BLACK/INVALID" if info else "NO IMAGE"
        title = f"{name}\n{info['width']}x{info['height']} | {info['format']} | {status}" if info else f"{name}\nNO IMAGE"
        try:
            im = Image.open(g["image"])
            ax.imshow(im, cmap="gray" if im.mode in ("1", "L") else None)
        except Exception:
            ax.text(0.5, 0.5, status, ha="center", va="center", transform=ax.transAxes)
        ax.set_title(title, fontsize=10)
        ax.axis("off")
    fig.suptitle("Rendered Mandelbrot sets - Netpbm verification", fontsize=14)
    fig.tight_layout()
    grid = OUT / "rendered_mandelbrot_grid.png"
    save_figure(fig, grid, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"  grid -> {grid}")
    return grid


# ---------------------------------------------------------------------------
# Stage 4: publication-grade charts
# ---------------------------------------------------------------------------
def stage4(groups, threads):
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    ax = axes.flat[0]
    for name in SHARED:
        xs = [t for t in threads if (name, t) in groups and groups[(name, t)]["throughput"]]
        ys = [groups[(name, t)]["throughput"] for t in xs]
        label = DISPLAY_NAME[name]
        if xs:
            ax.plot(xs, ys, marker="o", linewidth=2, label=label)
            if len(ys) > 1 and max(ys) / min(ys) < 1.05:
                ax.annotate(f"{label}: -t ignored", (xs[-1], ys[-1]),
                            xytext=(-110, 18), textcoords="offset points", fontsize=8,
                            arrowprops=dict(arrowstyle="->", lw=0.8))
        else:
            ax.text(0.03, 0.90 - 0.07 * SHARED.index(name), f"{label}: HANG / no data",
                    transform=ax.transAxes, fontsize=9, color="firebrick")
    ax.set(title="A. Strong scaling throughput", xlabel="Threads", ylabel="Pixel updates / s")
    ax.set_xticks(threads)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

    ax = axes.flat[1]
    for name in SHARED:
        xs = [t for t in threads if (name, t) in groups and groups[(name, t)]["speedup"]]
        ys = [groups[(name, t)]["speedup"] for t in xs]
        if xs:
            ax.plot(xs, ys, marker="s", linewidth=2, label=DISPLAY_NAME[name])
    ax.plot(threads, threads, "k--", linewidth=1.5, label="Ideal linear (y = x)")
    ax.set(title="B. Parallel speedup  S_p = T_1 / T_p", xlabel="Threads", ylabel="Speedup")
    ax.set_xticks(threads)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

    ax = axes.flat[2]
    ranks = sorted({t for (name, t) in groups if name == "mpi"})
    vals = [groups[("mpi", p)]["throughput"] or 0 for p in ranks]
    if ranks:
        bars = ax.bar([str(p) for p in ranks], vals, color="#2b7bba")
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v, f"{v:,.0f}", ha="center",
                    va="bottom", fontsize=8)
    ax.set(title="C. Hybrid MPI + OpenMP scaling", xlabel="MPI ranks (P)",
           ylabel="Pixel updates / s")
    ax.grid(alpha=0.3, axis="y")

    ax = axes.flat[3]
    for name in SHARED:
        xs = [t for t in threads if (name, t) in groups and groups[(name, t)]["median"] is not None]
        ys = [groups[(name, t)]["median"] for t in xs]
        label = DISPLAY_NAME[name]
        if xs:
            ax.plot(xs, ys, marker="o", linewidth=2, label=label)
            dy = 7 if SHARED.index(name) % 2 == 0 else -14
            for x, y in zip(xs, ys):
                ax.annotate(f"{y:.4f}s", (x, y), xytext=(0, dy), textcoords="offset points",
                            ha="center", va="bottom" if dy > 0 else "top", fontsize=7)
        else:
            ax.text(0.03, 0.90 - 0.07 * SHARED.index(name), f"{label}: HANG / no data",
                    transform=ax.transAxes, fontsize=9, color="firebrick")
    ax.set(title="D. Execution time (seconds vs. Threads)", xlabel="Threads",
           ylabel="Median time (s, log scale)")
    ax.set_yscale("log")
    ax.set_xticks(threads)
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8)

    fig.suptitle("HPC Mandelbrot benchmark - shared-memory and hybrid scaling", fontsize=15)
    fig.tight_layout()
    path = OUT / "hpc_benchmark_charts.png"
    save_figure(fig, path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print(f"  charts -> {path}")
    return path


# ---------------------------------------------------------------------------
# Stage 5: CSV, Markdown report, terminal table, instant display
# ---------------------------------------------------------------------------
def fmt(v, spec=".4f"):
    return "N/A" if v is None else format(v, spec)


def variant_rows(groups, compiled, threads, machines):
    rows = []
    for name in [*SHARED, "mpi"]:
        e = compiled[name]
        info = next((g["info"] for g in sorted(groups.values(), key=lambda x: x["threads"])
                     if g["variant"] == name and g["info"]), None)
        axes = [t for t in threads if (name, t) in groups] if name != "mpi" else \
               [t for t in (1, 2, 4) if t <= machines and (name, t) in groups]
        ts = [groups[(name, t)]["median"] for t in axes]
        good = [x for x in ts if x is not None]
        ths = [groups[(name, t)]["throughput"] for t in axes if groups[(name, t)]["throughput"]]
        sps = [groups[(name, t)]["speedup"] for t in axes if groups[(name, t)]["speedup"]]
        t1 = groups[(name, axes[0])]["median"] if axes else None
        tmax = groups[(name, axes[-1])]["median"] if axes else None

        status = []
        if e["status"] != "PASS":
            status.append("COMPILE FAIL")
        if not good:
            status.append("HANG/TIMEOUT")
        if any(r["status"] == "HANG/TIMEOUT"
               for g in groups.values() if g["variant"] == name
               for r in g["records"]):
            status.append("partial HANG")
        if info and not info["valid"]:
            status.append("BLACK/INVALID")
        if len(ths) > 1 and max(ths) / min(ths) < 1.05:
            status.append("-t ignored (flat)")
        rows.append({
            "variant": DISPLAY_NAME[name], "loc": e["loc"]["total"],
            "compile": ("PASS" if e["status"] == "PASS" else "FAIL")
                       + (f" ({len(e['warnings'])} warn)" if e["warnings"] else ""),
            "format": f"{info['format']} ({info['width']}x{info['height']})" if info else "N/A",
            "t1": fmt(t1), "tmax": fmt(tmax),
            "throughput": fmt(max(ths), ",.0f") if ths else "N/A",
            "speedup": fmt(max(sps), ".2f") if sps else "N/A",
            "status": ", ".join(status) if status else "OK",
            "_name": name,
        })
    return rows


COLUMNS = ["Variant", "LOC", "Compile", "Format (W×H)", "T_1 (s)", "T_max (s)",
           "Max Throughput (px/s)", "Max Speedup", "Status"]


def markdown_table(rows):
    out = ["| " + " | ".join(COLUMNS) + " |",
           "|" + "|".join("---" for _ in COLUMNS) + "|"]
    for r in rows:
        out.append("| " + " | ".join([
            r["variant"], str(r["loc"]), r["compile"], r["format"],
            r["t1"], r["tmax"], r["throughput"], r["speedup"], r["status"],
        ]) + " |")
    return "\n".join(out)


def export_csv(records, groups, compiled):
    path = OUT / "benchmark_summary.csv"
    fields = ["variant", "threads", "trial", "time_s", "median_s", "status",
              "format", "width", "height", "valid", "throughput_px_s",
              "speedup", "loc", "compile", "note"]
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in records:
            info = next((g["info"] for g in groups.values() if g["variant"] == r["variant"]
                         and g["info"]), None)
            w.writerow({
                "variant": r["variant"], "threads": r["threads"], "trial": r["trial"],
                "time_s": fmt(r["time_s"], ".6f"), "median_s": "", "status": r["status"],
                "format": info["format"] if info else "", "width": info["width"] if info else "",
                "height": info["height"] if info else "", "valid": info["valid"] if info else "",
                "throughput_px_s": "", "speedup": "",
                "loc": compiled[r["variant"]]["loc"]["total"],
                "compile": compiled[r["variant"]]["status"], "note": r["note"],
            })
        for g in sorted(groups.values(), key=lambda x: (x["variant"], x["threads"])):
            info = g["info"]
            w.writerow({
                "variant": g["variant"], "threads": g["threads"], "trial": "MEDIAN",
                "time_s": "", "median_s": fmt(g["median"], ".6f"),
                "status": "OK" if g["median"] is not None else "HANG/TIMEOUT",
                "format": info["format"] if info else "", "width": info["width"] if info else "",
                "height": info["height"] if info else "", "valid": info["valid"] if info else "",
                "throughput_px_s": fmt(g["throughput"], ".2f"),
                "speedup": fmt(g["speedup"], ".4f"),
                "loc": compiled[g["variant"]]["loc"]["total"],
                "compile": compiled[g["variant"]]["status"], "note": "aggregate",
            })
    return path


def export_report(rows, groups, records, compiled, threads, machines, cache, csv_path, charts, grid):
    path = OUT / "benchmark_report.md"
    lines = [
        "# HPC Mandelbrot benchmark report", "",
        f"- Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Machine: {machines} logical CPUs; Python {sys.version.split()[0]}",
        f"- Compiler: g++ (MinGW-W64 UCRT64); flags `-O3 -Wall -Wextra`",
        f"- Trials: {TRIALS} per thread count; per-run timeout: {int(TIMEOUT_S)} s",
        f"- Thread sweep: {threads}", "",
        "## Summary", "", markdown_table(rows), "",
        "## Per-thread medians", "",
        "| Variant | Threads | Median time (s) | Throughput (px/s) | Speedup | Image |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for g in sorted(groups.values(), key=lambda x: (x["variant"], x["threads"])):
        info = g["info"]
        label = DISPLAY_NAME.get(g["variant"], g["variant"])
        lines.append(f"| {label} | {g['threads']} | {fmt(g['median'])} | "
                     f"{fmt(g['throughput'], ',.0f')} | {fmt(g['speedup'], '.2f')} | "
                     f"{info['format'] + ' ' + str(info['width']) + 'x' + str(info['height']) if info else 'N/A'} |")
    lines += ["", "## Image verification details", "",
              "| File | Format | W x H | Payload bytes | Zero bytes | Status |",
              "|---|---|---:|---:|---:|---|"]
    for p, info in sorted(cache.items()):
        lines.append(f"| {Path(p).name} | {info['format'] or '?'} | "
                     f"{info['width']}x{info['height']} | {info['payload_len']} | "
                     f"{info['zero_frac']:.2%} | {info['reason']} |")
    lines += ["", "## Notes", ""]
    notes = sorted({r["note"] for r in records if r["note"]})
    lines += [f"- {n}" for n in notes] or ["- No argument fallbacks were required."]
    if any(r["timeout"] for r in records):
        lines.append("- At least one run hit the 30 s timeout and was marked HANG/TIMEOUT.")
    warn = sum(len(e["warnings"]) for e in compiled.values())
    lines.append(f"- Compiler warnings captured: {warn}.")
    lines += ["", "## Artifacts", "",
              f"- Raw + aggregate metrics: `{csv_path.relative_to(ROOT)}`",
              f"- Charts: `{charts.relative_to(ROOT)}`",
              f"- Render grid: `{grid.relative_to(ROOT)}`",
              f"- Converted previews: `{PREVIEWS.relative_to(ROOT)}/`", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def show(rows, charts, grid):
    """Build a single-file HTML dashboard and open it in the default browser."""
    path = OUT / "dashboard.html"
    keys = ["variant", "loc", "compile", "format", "t1", "tmax",
            "throughput", "speedup", "status"]

    def image_tag(p, alt):
        data = base64.b64encode(Path(p).read_bytes()).decode("ascii")
        return f'<img src="data:image/png;base64,{data}" alt="{html.escape(alt)}">'

    thead = "".join(f"<th>{html.escape(c)}</th>" for c in COLUMNS)
    tbody = "\n".join(
        "<tr>" + "".join(f"<td>{html.escape(str(r[k]))}</td>" for k in keys) + "</tr>"
        for r in rows
    )
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HPC Mandelbrot Benchmark Dashboard</title>
<style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; margin: 2rem auto; max-width: 1300px;
          color: #1a1a1a; background: #f7f8fa; padding: 0 1rem; }}
  h1 {{ font-size: 1.8rem; }} h2 {{ font-size: 1.3rem; margin-top: 2rem; }}
  table {{ border-collapse: collapse; width: 100%; background: #fff; box-shadow: 0 1px 4px #0001; }}
  th, td {{ border: 1px solid #d0d5dd; padding: .55rem .7rem; text-align: left; font-size: .9rem; }}
  th {{ background: #1f4e79; color: #fff; }}
  tr:nth-child(even) td {{ background: #f2f6fa; }}
  img {{ display: block; width: 100%; height: auto; background: #fff; border: 1px solid #d0d5dd; }}
</style>
</head>
<body>
<h1>HPC Mandelbrot Benchmark Dashboard</h1>
<h2>Summary metrics</h2>
<table>
<thead><tr>{thead}</tr></thead>
<tbody>
{tbody}
</tbody>
</table>
<h2>Scaling &amp; execution time</h2>
{image_tag(charts, "HPC benchmark charts: throughput, speedup, MPI scaling, execution time")}
<h2>Rendered Mandelbrot verification grid</h2>
{image_tag(grid, "Rendered Mandelbrot sets with Netpbm validity status")}
</body>
</html>
"""
    path.write_text(doc, encoding="utf-8")
    url = path.resolve().as_uri()
    opened = False
    for attempt in (lambda: webbrowser.open(url, new=2), lambda: webbrowser.open_new(url)):
        try:
            if attempt():
                opened = True
                break
        except Exception:
            pass
    if not opened:
        try:  # last resort on Windows; HTML only, never a PNG
            subprocess.Popen(["cmd", "/c", "start", "", url])
            opened = True
        except Exception as exc:
            print(f"  could not auto-open dashboard: {exc}")
    print(f"  dashboard {'opened' if opened else 'written (open manually)'}: {path}")
    return path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=== Stage 1: compilation & static metrics ===")
    compiled = stage1()
    print("\n=== Stage 2: scaling benchmark & hang detection ===")
    shared_records, threads, machines = stage2_shared(compiled)
    mpi_records = stage2_mpi(compiled, machines)
    records = shared_records + mpi_records
    print("\n=== Stage 3: Netpbm verification & conversion ===")
    cache = image_info_cache(records)
    groups = grouped(records, cache)
    for g in sorted(groups.values(), key=lambda x: (x["variant"], x["threads"])):
        if g["info"] and not g["info"]["valid"]:
            print(f"  {g['variant']} t={g['threads']}: INVALID ({g['info']['reason']})")
    grid = stage3(records, cache, groups)
    print("\n=== Stage 4: publication-grade charts ===")
    charts = stage4(groups, threads)
    print("\n=== Stage 5: summary report & display ===")
    csv_path = export_csv(records, groups, compiled)
    rows = variant_rows(groups, compiled, threads, machines)
    report = export_report(rows, groups, records, compiled, threads, machines,
                           cache, csv_path, charts, grid)
    table = markdown_table(rows)
    print("\n" + table + "\n")
    print(f"CSV:    {csv_path}")
    print(f"Report: {report}")
    print("\nAll stages complete - opening dashboard...")
    dashboard = show(rows, charts, grid)
    print(f"Dashboard: {dashboard}")


if __name__ == "__main__":
    main()
