"""The recorded games in results/games.csv and the numbers derived from them."""

import csv
import math
import os
import statistics

from solver.agents import AGENTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_FILE = os.path.join(ROOT, "results", "games.csv")
FIELDS = ["agent", "seed", "score", "max_tile", "moves", "seconds"]


def load_rows(path=RESULTS_FILE):
    """Return one dict of strings per game, or an empty list if the file is missing."""
    if not os.path.exists(path):
        return []
    with open(path, newline="") as file:
        return list(csv.DictReader(file))


def require_all_agents(rows, path):
    """Exit with a one line message unless every agent has at least one game."""
    played = {row["agent"] for row in rows}
    missing = [name for name in AGENTS if name not in played]
    if missing:
        raise SystemExit(f"{path}: no games for {', '.join(missing)}; all {len(AGENTS)} agents are needed")


def wilson(hits, total, z=1.96):
    """95% Wilson interval for a share, in percent."""
    share = hits / total
    scale = 1 + z * z / total
    middle = (share + z * z / (2 * total)) / scale
    half = z * math.sqrt(share * (1 - share) / total + z * z / (4 * total * total)) / scale
    return 100 * (middle - half), 100 * (middle + half)


def summary_table(rows):
    """Markdown table with one line per agent, in the order of AGENTS."""
    lines = [
        "| agent | games | avg score | median score | 512 | 1024 | 2048 | 4096 | avg moves |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    for name in AGENTS:
        games = [row for row in rows if row["agent"] == name]
        if not games:
            continue

        count = len(games)
        scores = [int(row["score"]) for row in games]
        tiles = [int(row["max_tile"]) for row in games]
        moves = sum(int(row["moves"]) for row in games)

        # int(x + 0.5) rounds a half up; round() would send 0.5 to 0.
        reached = [
            f"{int(100 * sum(tile >= goal for tile in tiles) / count + 0.5)}%"
            for goal in (512, 1024, 2048, 4096)
        ]
        lines.append(
            f"| {name} | {count} | {round(sum(scores) / count)} | {round(statistics.median(scores))} | "
            + " | ".join(reached)
            + f" | {round(moves / count)} |"
        )

    return "\n".join(lines)
