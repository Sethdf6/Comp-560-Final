"""Play many games with each agent and save one csv row per game.

python3 -m experiments.run --summary                          print the table only
python3 -m experiments.run --games 200 --out results/rerun.csv
python3 -m experiments.run --games 5 --agents random greedy

Games already in the output file are skipped, so a run can be resumed.
"""

import argparse
import csv
import os
import time
from multiprocessing import Pool

from experiments.data import FIELDS, RESULTS_FILE, load_rows, summary_table
from solver.agents import AGENTS, play_game


def play(job):
    """Play one (agent name, seed) game and return its csv row."""
    name, seed = job
    start = time.time()
    game, moves = play_game(AGENTS[name], seed)
    return {
        "agent": name,
        "seed": seed,
        "score": game.score,
        "max_tile": game.board.get_max_tile(),
        "moves": moves,
        "seconds": round(time.time() - start, 2),
    }


def run(names, games, workers, path=RESULTS_FILE):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    done = {(row["agent"], int(row["seed"])) for row in load_rows(path)}
    jobs = [
        (name, seed)
        for name in names
        for seed in range(games)
        if (name, seed) not in done
    ]
    print(len(jobs), "games to play")
    if not jobs:
        return

    is_new = not os.path.exists(path)
    with open(path, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()

        with Pool(workers) as pool:
            for count, row in enumerate(pool.imap_unordered(play, jobs), 1):
                writer.writerow(row)
                file.flush()
                print(f"{count}/{len(jobs)} {row['agent']} seed {row['seed']}: "
                      f"score {row['score']}, max tile {row['max_tile']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Run the experiments and print the results table.")
    parser.add_argument("--games", type=int, default=50, help="seeds 0 to N-1 for every agent")
    parser.add_argument("--agents", nargs="+", default=list(AGENTS), choices=list(AGENTS))
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    parser.add_argument("--out", "--csv", dest="out", default=RESULTS_FILE,
                        help="csv to append to and summarize (default results/games.csv)")
    parser.add_argument("--summary", action="store_true", help="play nothing, only print the table")
    args = parser.parse_args()

    if not args.summary:
        run(args.agents, args.games, args.workers, args.out)

    print(summary_table(load_rows(args.out)))


if __name__ == "__main__":
    main()
