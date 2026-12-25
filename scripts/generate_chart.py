"""Generate the equity curve image for each portfolio on the research page.

Usage: python scripts/generate_chart.py
Input:  data/<portfolio>/<simulation file>.csv
Output: assets/images/<portfolio>.svg
"""
import csv
from calendar import monthrange
from datetime import date
from math import ceil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "assets" / "images"

# Portfolio folder -> simulation file, in the order shown on the research page
PORTFOLIOS = {
    "institutional-conviction": "simulation.csv",
    "multi-asset-balanced-portfolio": "portfolio_simulation.csv",
    "momentum-quant": "simulation.csv",
    "quad-factor-30": "portfolio_simulation.csv",
}

BLUE = "#3b82f6"
DARK_BLUE = "#1e3a8a"
TEXT = "#374151"
MUTED = "#6b7280"
GRID = "#eef0f3"
BORDER = "#e5e7eb"

FIG_W, FIG_H = 8, 5
CORNER_RADIUS_IN = 0.25
MAX_YEAR_TICKS = 8
# Share of the timeline, from the right edge, that the end value label covers
LABEL_SPAN = 0.2


def month_start(label):
    year, month = label.split("_")
    return date(int(year), int(month), 1)


def month_end(label):
    start = month_start(label)
    return start.replace(day=monthrange(start.year, start.month)[1])


def load_curve(path):
    """Return (dates, equity) from a quarterly, monthly or daily simulation file."""
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    first = rows[0]

    if "period_end" in first:
        dates = [month_start(first["period_start"])] + [month_start(r["period_end"]) for r in rows]
    elif "month" in first:
        dates = [month_start(first["month"])] + [month_end(r["month"]) for r in rows]
    else:
        # Daily data: keep the starting value and each month's last value
        month_ends = {r["date"][:7]: r for r in rows}
        points = [first, *month_ends.values()]
        dates = [date.fromisoformat(r["date"]) for r in points]
        return dates, [float(r["portfolio_value"]) for r in points]

    equity = [float(first["capital_start"])] + [float(r["capital_end"]) for r in rows]
    return dates, equity


def plot_curve(dates, equity, out):
    fig = plt.figure(figsize=(FIG_W, FIG_H))
    fig.patch.set_alpha(0)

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
    ax.plot(dates, equity, color=BLUE, lw=2, solid_capstyle="round", solid_joinstyle="round")
    ax.plot(dates[-1], equity[-1], "o", color=DARK_BLUE, mew=0, ms=9, zorder=5, clip_on=False)
    # Round the top of the axis up to the next tick, leaving room for the end label
    ax.yaxis.set_major_locator(MaxNLocator(nbins="auto", steps=[1, 2, 5, 10]))
    y_max = ax.yaxis.get_major_locator().tick_values(0, max(equity) * 1.08)[-1]
    ax.set_ylim(0, y_max)
    ax.set_xlim(dates[0], dates[-1])

    # Raise the end label when a recent peak would otherwise cross it
    label_start = dates[-1] - (dates[-1] - dates[0]) * LABEL_SPAN
    recent_peak = max(v for d, v in zip(dates, equity) if d >= label_start)
    points_per_rupee = ax.get_position().height * FIG_H * 72 / y_max
    label_offset = max(12, (recent_peak - equity[-1]) * points_per_rupee + 6)
    ax.annotate(
        f"₹{equity[-1] / 100000:.2f}L",
        (dates[-1], equity[-1]), xytext=(-8, label_offset), textcoords="offset points",
        ha="right", fontsize=11, fontweight="bold", color=DARK_BLUE,
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda v, _: "0" if v == 0 else f"₹{v / 100000:g}L")
    )
    year_step = ceil((dates[-1].year - dates[0].year) / MAX_YEAR_TICKS) or 1
    ax.xaxis.set_major_locator(mdates.YearLocator(year_step))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    ax.set_xlabel("Timeline", labelpad=10)
    ax.set_ylabel("Portfolio Value", labelpad=10)

    ax.grid(color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.tick_params(length=0, pad=8)

    fig.savefig(out, format="svg", transparent=True)
    plt.close(fig)
    print(f"wrote {out}")


def main():
    plt.rcParams.update({
        "font.family": ["Segoe UI", "Arial", "DejaVu Sans"],
        "font.size": 11,
        "text.color": TEXT,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
    })
    for name, filename in PORTFOLIOS.items():
        dates, equity = load_curve(DATA_DIR / name / filename)
        plot_curve(dates, equity, OUT_DIR / f"{name}.svg")


if __name__ == "__main__":
    main()
