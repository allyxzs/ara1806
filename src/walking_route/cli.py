"""CLI: demo | plan <file.json> | grafico [path] | serve | --version."""
import json
import sys

from .core import chart_bars, demo_text, plan_route
from .server import serve

VERSION = "1.0.0"


def grafico_svg():
    bars = chart_bars()
    w, h = 760, 380
    maxv = max([abs(v) for _, v, _ in bars] + [1])
    bw = (w - 80) / len(bars)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" rx="18" fill="#170d06"/>',
        '<text x="40" y="42" fill="#f4f6fb" font-family="sans-serif" '
        'font-size="19" font-weight="700">Shade cover by segment (demo route)</text>',
    ]
    for i, (label, value, disp) in enumerate(bars):
        bh = max(4.0, abs(value) / maxv * 240)
        x = 40 + i * bw + 8
        y = 320 - bh
        color = "#fb923c" if i % 2 == 0 else "#f43f5e"
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-16:.1f}" '
                     f'height="{bh:.1f}" rx="8" fill="{color}"/>')
        parts.append(f'<text x="{x+(bw-16)/2:.1f}" y="{y-8:.1f}" fill="#fb923c" '
                     f'font-family="sans-serif" font-size="14" font-weight="700" '
                     f'text-anchor="middle">{disp}</text>')
        parts.append(f'<text x="{x+(bw-16)/2:.1f}" y="344" fill="#a7b0c2" '
                     f'font-family="sans-serif" font-size="13" text-anchor="middle">{label}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print("ara1806 Walking Route Planner — demo | plan <file.json> | grafico [path] | serve | --version")
        return 2
    cmd = args[0]
    if cmd in ("--version", "version"):
        print(f"ara1806 {VERSION}")
        return 0
    if cmd == "demo":
        lang = "en"
        if "--lang" in args:
            i = args.index("--lang")
            if i + 1 < len(args):
                lang = args[i + 1]
        if lang not in ("en", "pt", "es"):
            print("--lang must be en, pt or es", file=sys.stderr)
            return 2
        sys.stdout.write(demo_text(lang))
        return 0
    if cmd == "plan":
        if len(args) < 2:
            print("usage: ara1806 plan <file.json>", file=sys.stderr)
            return 2
        try:
            with open(args[1], encoding="utf-8") as fh:
                result = plan_route(json.load(fh))
        except (OSError, ValueError) as err:
            print(err, file=sys.stderr)
            return 1
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    if cmd == "grafico":
        out = args[1] if len(args) > 1 else "assets/grafico.svg"
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(grafico_svg())
        print(f"wrote {out}")
        return 0
    if cmd == "serve":
        serve()
        return 0
    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2
