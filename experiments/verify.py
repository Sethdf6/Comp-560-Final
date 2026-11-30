"""Replay recorded games and check that the code still plays them move for move.

python3 -m experiments.verify          608 fast games and both demo recordings, about 2.5 minutes
python3 -m experiments.verify --all    every game in the csv, hours at depth 3

Exits with status 1 on any mismatch.
"""

import argparse
import json
import os
import random
import sys
from multiprocessing import Pool

from experiments.data import RESULTS_FILE, ROOT, load_rows
from experiments.run import play
from game.game_state import GameState
from solver.expectimax import best_move
from solver.heuristic import evaluate

# agent: number of seeds replayed by default. Depth 3 is left to the recordings.
FAST_GAMES = {
    "random": 200,
    "greedy": 200,
    "expectimax d1": 200,
    "expectimax d2": 3,
    "d2 snake only": 2,
    "d2 empty only": 3,
}

# (recording, steps to replay); None replays the whole game.
RECORDINGS = (
    (os.path.join("demo", "game_d2.json"), None),
    (os.path.join("demo", "game.json"), 60),
)

CHECKED = ("score", "max_tile", "moves")


def replay_csv(jobs, recorded, workers):
    """Replay (agent, seed) jobs and return the ones that differ from the csv."""
    mismatches = []
    with Pool(workers) as pool:
        for count, row in enumerate(pool.imap_unordered(play, jobs), 1):
            expected = recorded[row["agent"], row["seed"]]
            if any(row[field] != int(expected[field]) for field in CHECKED):
                mismatches.append((row["agent"], row["seed"]))
            if count % 100 == 0 or count == len(jobs):
                print(f"{count}/{len(jobs)} games replayed", flush=True)
    return mismatches


def replay_recording(path, limit=None):
    """Replay a game saved by demo.record; return the first step that differs, or None."""
    with open(os.path.join(ROOT, path)) as file:
        record = json.load(file)

    random.seed(record["seed"])
    game = GameState()
    if game.board.grid != record["start"]:
        return 0

    for number, step in enumerate(record["steps"][:limit], 1):
        direction = best_move(game.board, evaluate, record["depth"])
        game.move(direction)
        if (direction, game.board.grid, game.score) != (step["move"], step["board"], step["score"]):
            return number
    return None


def main():
    parser = argparse.ArgumentParser(description="Replay recorded games against the code.")
    parser.add_argument("--all", action="store_true", help="replay every game in the csv")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = parser.parse_args()

    recorded = {(row["agent"], int(row["seed"])): row for row in load_rows(RESULTS_FILE)}
    if args.all:
        jobs = list(recorded)
    else:
        jobs = [(name, seed) for name, games in FAST_GAMES.items() for seed in range(games)]

    mismatches = replay_csv(jobs, recorded, args.workers)
    for name, seed in sorted(mismatches):
        print(f"MISMATCH {name} seed {seed}")
    failed = bool(mismatches)

    for path, limit in RECORDINGS:
        step = replay_recording(path, limit)
        steps = "all steps" if limit is None else f"first {limit} steps"
        if step is None:
            print(f"{path}: {steps} match")
        else:
            print(f"MISMATCH {path} at step {step}")
            failed = True

    if failed:
        sys.exit(1)
    print(f"ok: {len(jobs)} games and {len(RECORDINGS)} recordings match")


if __name__ == "__main__":
    main()
