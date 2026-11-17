#!/usr/bin/env python3
"""bench/results.json -> bench/compile-time.svg and bench/compile-time.png (via rsvg-convert)."""
import json
import pathlib
import shutil
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1600, 900
BG, CARD, INK, DIM, BAR, ACCENT = "#F4F3EF", "#FFFFFF", "#1C1C1A", "#8A8983", "#D9D8D2", "#E8452C"
FONT = "Inter, 'Noto Sans', 'DejaVu Sans', sans-serif"


def fmt(sec):
    return f"{sec * 1000:.0f} ms" if sec < 1 else f"{sec:.2f} s"


def main():
    r = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    totals = sorted(((sum(v.values()), k) for k, v in r["seconds"].items()))
    tori = dict((k, t) for t, k in totals)["tori"]
    worst = max(t for t, _ in totals)
    n = len(r["programs"])

    x0, x1, top, row = 330, 1130, 262, 74
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" rx="36" fill="{BG}"/>',
         f'<rect x="40" y="40" width="{W - 80}" height="{H - 80}" rx="28" fill="{CARD}"/>',
         f'<text x="100" y="128" font-size="46" font-weight="700" fill="{INK}">Compile time</text>',
         f'<text x="100" y="178" font-size="25" fill="{DIM}">{n} programs · the same code in Tori, C++ and Rust · lower is better</text>']
    for i, (t, k) in enumerate(totals):
        y = top + i * row
        w = max(6, (x1 - x0) * t / worst)
        hot = k == "tori"
        s.append(f'<text x="{x0 - 28}" y="{y + 36}" font-size="28" text-anchor="end" '
                 f'font-weight="{700 if hot else 500}" fill="{INK}">{k}</text>')
        s.append(f'<rect x="{x0}" y="{y + 8}" width="{w:.1f}" height="40" rx="10" fill="{ACCENT if hot else BAR}"/>')
        label = fmt(t) if hot else f"{fmt(t)}  ·  {t / tori:.0f}× slower"
        s.append(f'<text x="{x0 + w + 18:.1f}" y="{y + 37}" font-size="26" '
                 f'font-weight="{700 if hot else 400}" fill="{ACCENT if hot else DIM}">{label}</text>')
    rest = min(t for t, k in totals if k != "tori")
    s.append(f'<text x="{W - 100}" y="132" font-size="76" font-weight="800" text-anchor="end" fill="{ACCENT}">{rest / tori:.0f}×</text>')
    s.append(f'<text x="{W - 100}" y="178" font-size="25" text-anchor="end" fill="{DIM}">faster than the fastest of the rest</text>')
    v = r["versions"]
    cpu = r["cpu"].replace(" 8-Core Processor", "")
    foot = f'{cpu} · {r["os"].split("-")[0]} · g++ {v["g++"].split()[2]} · ' \
           f'clang++ {v["clang++"].split()[-1]} · {v["rustc"].split(" (")[0]} · sum of {n} medians of {r["runs"]} runs'
    s.append(f'<text x="100" y="{H - 88}" font-size="21" fill="{DIM}">{foot}</text>')
    s.append("</svg>")
    svg = HERE / "compile-time.svg"
    svg.write_text("\n".join(s) + "\n", encoding="utf-8")
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", str(svg), "-o", str(HERE / "compile-time.png")], check=True)
    for t, k in totals:
        print(f"{k:12} {fmt(t):>9}  {t / tori:6.1f}x")


if __name__ == "__main__":
    main()
