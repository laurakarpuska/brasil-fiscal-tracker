"""Draw the annual fiscal-impulse bridge from archived, unrounded inputs."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/impulse_chart_2023_2025.json"
OUT = ROOT / "results/impulse_note_2023_2025.svg"
COLORS = ["#306c9e", "#51a58a", "#c88b39", "#9169aa"]
KEYS = ["observed", "activity", "oil", "nonrec"]


def render():
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    for r in rows:
        if abs(sum(r[k] for k in KEYS) - r["total"]) > 1e-8:
            raise ValueError(f"Bridge does not close for {r['year']}")
    left, right, zero = 145, 745, 445
    scale = (right - left) / 7
    x = lambda v: zero + scale * v
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="360" viewBox="0 0 940 360" role="img" aria-labelledby="title desc">',
             '<title id="title">Fiscal impulse decomposition, 2023–25</title>',
             '<desc id="desc">Diverging stacked bars show the observed impulse and three adjustments. Diamonds show their sum.</desc>',
             '<rect width="940" height="360" fill="white"/>',
             '<g font-family="Arial, sans-serif" fill="#223344">',
             '<text x="24" y="29" font-size="19" font-weight="bold">Fiscal impulse and its components</text>',
             '<text x="24" y="50" font-size="13">Central government, percentage points of GDP</text>']
    for tick in range(-3, 4):
        xx = x(tick)
        parts.append(f'<line x1="{xx:.2f}" y1="69" x2="{xx:.2f}" y2="261" stroke="{ "#536575" if tick == 0 else "#e1e7ec" }" stroke-width="{2 if tick == 0 else 1}"/>')
        parts.append(f'<text x="{xx:.2f}" y="279" text-anchor="middle" font-size="12">{tick:+d}</text>')
    parts.append('<text x="822" y="76" font-size="12" font-weight="bold">Partial total</text>')
    for row, yy in zip(rows, (105, 170, 235)):
        parts.append(f'<text x="25" y="{yy+5}" font-size="16" font-weight="bold">{row["year"]}</text>')
        pos = neg = 0.0
        for key, color in zip(KEYS, COLORS):
            v = row[key]
            start, end = (pos, pos + v) if v >= 0 else (neg + v, neg)
            if v >= 0:
                pos += v
            else:
                neg += v
            parts.append(f'<rect x="{x(start):.2f}" y="{yy-13}" width="{(end-start)*scale:.2f}" height="26" fill="{color}"/>')
        xx = x(row["total"])
        parts.append(f'<path d="M {xx:.2f} {yy-8} l 8 8 -8 8 -8 -8 Z" fill="#172c40" stroke="white" stroke-width="1.5"/>')
        parts.append(f'<text x="822" y="{yy+5}" font-size="15" font-weight="bold">{row["total"]:+.2f}</text>')
    labels = ["Observed", "Activity", "Selected oil", "Nonrecurring"]
    for i, (label, color) in enumerate(zip(labels, COLORS)):
        xx = 25 + i * 190
        parts.append(f'<rect x="{xx}" y="306" width="14" height="14" fill="{color}"/><text x="{xx+20}" y="318" font-size="13">{label}</text>')
    parts.append('<path d="M 786 305 l 7 7 -7 7 -7 -7 Z" fill="#172c40"/><text x="801" y="318" font-size="13">Total</text>')
    parts.append('<text x="25" y="346" font-size="11">Positive values indicate easing. Components use actual GDP and may be small at this scale.</text></g></svg>')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    svg = render()
    if args.check:
        if OUT.read_text(encoding="utf-8") != svg:
            raise SystemExit("Archived chart differs")
    else:
        OUT.write_text(svg, encoding="utf-8")
