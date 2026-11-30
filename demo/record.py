"""Play one solver game and save every step so it can be replayed.

python3 -m demo.record --depth 3 --seed 29 --out demo/game.json
"""

import argparse
import json
import os
import time

from solver.agents import expectimax_agent, play_game
from solver.heuristic import evaluate


def record_game(depth, seed):
    record = {"depth": depth, "seed": seed, "start": None, "steps": []}

    def save_step(direction, game):
        grid = [row.copy() for row in game.board.grid]
        if direction is None:
            record["start"] = grid
            return
        record["steps"].append({"move": direction, "board": grid, "score": game.score})
        if len(record["steps"]) % 200 == 0:
            print(len(record["steps"]), "moves, score", game.score, flush=True)

    start = time.time()
    game, _ = play_game(expectimax_agent(depth, evaluate), seed, save_step)

    record["score"] = game.score
    record["max_tile"] = game.board.get_max_tile()
    record["seconds"] = round(time.time() - start, 1)
    return record


def main():
    parser = argparse.ArgumentParser(description="Record one solver game as json.")
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", default=os.path.join("demo", "game.json"))
    args = parser.parse_args()

    record = record_game(args.depth, args.seed)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as file:
        json.dump(record, file)

    print("moves:", len(record["steps"]))
    print("score:", record["score"])
    print("max tile:", record["max_tile"])
    print("saved to", args.out)


if __name__ == "__main__":
    main()
