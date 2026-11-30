"""Measure the time of one solver move at each search depth.

python3 -m experiments.timing

No games are played; the boards come from the recorded game demo/game_d2.json.
"""

import json
import os
import platform
import time

from experiments.data import ROOT
from game.board import Board
from solver.expectimax import best_move
from solver.heuristic import snake_score, snake_with_bonus

# Every 25th board of the recorded depth 2 game.
STEP = 25

HEURISTICS = (
    ("snake only", snake_score),
    ("snake with bonus", snake_with_bonus),
)


def load_boards():
    with open(os.path.join(ROOT, "demo", "game_d2.json")) as file:
        record = json.load(file)
    grids = [step["board"] for step in record["steps"]][::STEP]
    return [Board(len(grid), grid) for grid in grids]


def main():
    boards = load_boards()
    empty = sum(len(board.get_empty_cells()) for board in boards) / len(boards)
    print(f"python {platform.python_version()}, {platform.system()} {platform.machine()}")
    print(f"{len(boards)} boards, {empty:.1f} empty cells on average")

    for name, heuristic in HEURISTICS:
        last = None
        for depth in (1, 2, 3):
            # Best of three passes at the cheap depths, one pass at depth 3.
            passes = []
            for _ in range(3 if depth < 3 else 1):
                start = time.perf_counter()
                for board in boards:
                    best_move(board, heuristic, depth)
                passes.append(time.perf_counter() - start)
            ms = 1000 * min(passes) / len(boards)
            ratio = "" if last is None else f", {ms / last:.0f} times depth {depth - 1}"
            print(f"{name}, depth {depth}: {ms:.2f} ms per move{ratio}")
            last = ms


if __name__ == "__main__":
    main()
