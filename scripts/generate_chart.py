"""Generate the Institutional Conviction equity curve from data/simulation.csv.

Usage: python scripts/generate_chart.py
Output: assets/images/institutional-conviction.svg
"""
import csv
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "simulation.csv"
OUT = ROOT / "assets" / "images" / "institutional-conviction.svg"

BLUE = "#3b82f6"
TEXT = "#374151"
MUTED = "#6b7280"
GRID = "#eef0f3"
BORDER = "#e5e7eb"


def month_start(label):
    year, month = label.split("_")
    return date(int(year), int(month), 1)


rows = list(csv.DictReader(SRC.open(newline="")))
dates = [month_start(rows[0]["period_start"])] + [month_start(r["period_end"]) for r in rows]
equity = [float(rows[0]["capital_start"])] + [float(r["capital_end"]) for r in rows]

plt.rcParams.update({
    "font.family": ["Segoe UI", "Arial", "DejaVu Sans"],
    "font.size": 11,
    "text.color": TEXT,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
})

FIG_W, FIG_H = 8, 5
fig = plt.figure(figsize=(FIG_W, FIG_H))
fig.patch.set_alpha(0)

CORNER_RADIUS_IN = 0.25
card = FancyBboxPatch(
    (0.004, 0.004), 0.992, 0.992,
    boxstyle=f"round,pad=0,rounding_size={CORNER_RADIUS_IN / FIG_W}",
    mutation_aspect=FIG_W / FIG_H,
    transform=fig.transFigure, facecolor="white", edgecolor=BORDER, linewidth=1.2, zorder=-1,
)
fig.add_artist(card)

ax = fig.add_axes([0.13, 0.17, 0.80, 0.75])
ax.patch.set_alpha(0)

ax.fill_between(dates, equity, 0, color=BLUE, alpha=0.08, linewidth=0)
ax.plot(dates, equity, color=BLUE, lw=2.6, solid_capstyle="round", solid_joinstyle="round")
ax.plot(dates[-1], equity[-1], "o", color="white", mec=BLUE, mew=2.4, ms=8, zorder=5, clip_on=False)
ax.annotate(
    f"₹{equity[-1] / 100000:.2f}L",
    (dates[-1], equity[-1]), xytext=(-8, 12), textcoords="offset points",
    ha="right", fontsize=11, fontweight="bold", color=BLUE,
)

ax.set_ylim(0, 600000)
ax.set_xlim(dates[0], dates[-1])
ax.yaxis.set_major_formatter(
    FuncFormatter(lambda v, _: "0" if v == 0 else f"₹{v / 100000:g}L")
)
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

ax.set_xlabel("Timeline", labelpad=10)
ax.set_ylabel("Portfolio Value", labelpad=10)

ax.grid(axis="y", color=GRID, lw=1)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(BORDER)
ax.tick_params(length=0, pad=8)

fig.savefig(OUT, format="svg", transparent=True)
print(f"wrote {OUT}")
