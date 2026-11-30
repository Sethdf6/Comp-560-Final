"""Draw results/chart.png and results/fig_2048.pdf.

python3 -m experiments.plots

Needs matplotlib.
"""

import argparse
import os

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
import matplotlib.pyplot as plt

from experiments.data import RESULTS_FILE, ROOT, load_rows, require_all_agents, wilson
from solver.agents import AGENTS, PAPER_NAMES

# Row order of the figure in the paper.
PAPER_ORDER = [
    "random",
    "greedy",
    "expectimax d1",
    "expectimax d2",
    "expectimax d3",
    "d2 empty only",
    "d2 snake only",
    "d3 snake only",
]

SURFACE = "#fcfcfb"
BAR = "#2a78d6"
INK = "#0b0b0b"
MUTED = "#898781"
GRID = "#e1e0d9"


def _panel(axis, names, values, title, label, limit):
    spots = range(len(names))
    axis.barh(spots, values, height=0.55, color=BAR)
    axis.set_yticks(spots)
    axis.set_yticklabels(names, color=INK, fontsize=11)
    axis.set_xlim(0, limit)
    axis.set_title(title, loc="left", color=INK, fontsize=12, pad=10)

    for spot, value in zip(spots, values):
        axis.text(value + limit * 0.015, spot, label(value), va="center", color=INK, fontsize=10)

    axis.set_facecolor(SURFACE)
    axis.xaxis.grid(True, color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)
    axis.tick_params(axis="x", colors=MUTED, labelsize=9, length=0)
    axis.tick_params(axis="y", length=0)
    for side in ("top", "right", "bottom"):
        axis.spines[side].set_visible(False)
    axis.spines["left"].set_color("#c3c2b7")


def draw_chart(rows, out):
    """Share of games that reached 2048 and average score, one bar per agent."""
    names, shares, scores = [], [], []
    for name in AGENTS:
        games = [row for row in rows if row["agent"] == name]
        count = len(games)
        names.append(name)
        shares.append(100 * sum(int(row["max_tile"]) >= 2048 for row in games) / count)
        scores.append(sum(int(row["score"]) for row in games) / count)

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    figure.patch.set_facecolor(SURFACE)

    _panel(left, names, shares,
           "games that reached 2048 (%)", lambda value: f"{int(value + 0.5)}%", 100)
    _panel(right, names, scores,
           "average score", lambda value: f"{round(value):,}", 34000)

    # The panels share the y axis, so one flip puts the first agent on top.
    left.invert_yaxis()

    games_per_agent = sum(row["agent"] == names[0] for row in rows)
    figure.text(0.01, 0.01, f"{games_per_agent} games per agent, 4x4 board", color=MUTED, fontsize=9)
    figure.tight_layout(rect=(0, 0.04, 1, 1))
    figure.savefig(out, dpi=160, facecolor=SURFACE)
    print("saved to", out)


def draw_paper_figure(rows, out):
    """Share of games that reached 2048 with 95% Wilson intervals."""
    labels, shares, lows, highs = [], [], [], []
    for name in PAPER_ORDER:
        games = [row for row in rows if row["agent"] == name]
        hits = sum(int(row["max_tile"]) >= 2048 for row in games)
        low, high = wilson(hits, len(games))
        share = 100 * hits / len(games)
        labels.append(PAPER_NAMES[name])
        shares.append(share)
        lows.append(share - low)
        highs.append(high - share)

    figure, axis = plt.subplots(figsize=(3.25, 2.2))
    spots = range(len(labels))
    axis.barh(spots, shares, height=0.6, color=BAR,
              xerr=[lows, highs], error_kw={"elinewidth": 0.8, "capsize": 2, "ecolor": INK})
    axis.set_yticks(spots)
    axis.set_yticklabels(labels, fontsize=7)
    axis.invert_yaxis()
    axis.set_xlim(0, 80)
    axis.set_xlabel("games that reached 2048 (%)", fontsize=7)
    axis.tick_params(axis="x", labelsize=7)
    axis.tick_params(axis="y", length=0)
    axis.xaxis.grid(True, color=GRID, linewidth=0.6)
    axis.set_axisbelow(True)
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)

    figure.tight_layout(pad=0.3)
    figure.savefig(out)
    print("saved to", out)


def main():
    parser = argparse.ArgumentParser(description="Draw the results chart and the paper figure.")
    parser.add_argument("--csv", default=RESULTS_FILE)
    parser.add_argument("--chart", default=os.path.join(ROOT, "results", "chart.png"))
    parser.add_argument("--figure", default=os.path.join(ROOT, "results", "fig_2048.pdf"))
    args = parser.parse_args()

    rows = load_rows(args.csv)
    require_all_agents(rows, args.csv)
    draw_chart(rows, args.chart)
    draw_paper_figure(rows, args.figure)


if __name__ == "__main__":
    main()
