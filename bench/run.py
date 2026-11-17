#!/usr/bin/env python3
"""Compile-time benchmark: Tori vs C++ vs Rust on the same 30 programs (Linux).

    python3 bench/gen.py && python3 bench/run.py     # -> bench/results.json
    RUNS=11 python3 bench/run.py                     # more runs per measurement

Every program is compiled RUNS times by every compiler; the median wall time
of a full compiler process (start to finished executable) is recorded. Before
timing, the three binaries of each program are run and must print the same.
"""
import json
import os
import pathlib
import platform
import shutil
import statistics
import subprocess
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
RUNS = int(os.environ.get("RUNS", "7"))
TORI = os.environ.get("TORI") or shutil.which("tori") or str(ROOT / "tori")

COMPILERS = [  # label, source extension, command (src, out)
    ("tori", "tr", lambda s, o: [TORI, "bld", s]),
    ("g++ -O0", "cpp", lambda s, o: ["g++", "-O0", s, "-o", o]),
    ("g++ -O2", "cpp", lambda s, o: ["g++", "-O2", s, "-o", o]),
    ("clang++ -O0", "cpp", lambda s, o: ["clang++", "-O0", s, "-o", o]),
    ("clang++ -O2", "cpp", lambda s, o: ["clang++", "-O2", s, "-o", o]),
    ("rustc", "rs", lambda s, o: ["rustc", "-C", "opt-level=0", s, "-o", o]),
    ("rustc -O", "rs", lambda s, o: ["rustc", "-O", s, "-o", o]),
]


def version(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True).stdout
        return out.split("\n")[0].strip()
    except OSError:
        return "?"


def cpu():
    try:
        for ln in open("/proc/cpuinfo"):
            if ln.startswith("model name"):
                return ln.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def timed(cmd, cwd):
    t = time.perf_counter()
    subprocess.run(cmd, cwd=cwd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return time.perf_counter() - t


def main():
    names = sorted(p.stem for p in (HERE / "programs").glob("*.tr"))
    with tempfile.TemporaryDirectory() as tmp:
        for f in (HERE / "programs").iterdir():
            shutil.copy(f, tmp)
        for n in names:                                    # same output from all three
            subprocess.run([TORI, "bld", f"{n}.tr"], cwd=tmp, check=True, capture_output=True)
            subprocess.run(["g++", "-O2", f"{n}.cpp", "-o", f"{n}.c"], cwd=tmp, check=True)
            subprocess.run(["rustc", "-O", f"{n}.rs", "-o", f"{n}.r"], cwd=tmp, check=True)
            outs = {subprocess.run([f"./{n}{x}"], cwd=tmp, capture_output=True, text=True).stdout
                    for x in ("", ".c", ".r")}
            if len(outs) != 1:
                raise SystemExit(f"bench: {n} prints different results: {outs}")
        res = {}
        for label, ext, cmd in COMPILERS:
            res[label] = {}
            for n in names:
                ts = [timed(cmd(f"{n}.{ext}", f"{n}.out"), tmp) for _ in range(RUNS)]
                res[label][n] = statistics.median(ts)
            tot = sum(res[label].values())
            print(f"{label:12} total {tot * 1000:9.1f} ms   median/program {statistics.median(res[label].values()) * 1000:7.2f} ms")
    info = {
        "cpu": cpu(),
        "os": f"{platform.system()} {platform.release()}",
        "runs": RUNS,
        "programs": names,
        "versions": {
            "tori": "tori v0.1",
            "g++": version(["g++", "--version"]),
            "clang++": version(["clang++", "--version"]),
            "rustc": version(["rustc", "--version"]),
        },
        "seconds": res,
    }
    (HERE / "results.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("bench: results -> bench/results.json")


if __name__ == "__main__":
    main()
