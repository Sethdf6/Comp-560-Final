"""Play 2048 in the terminal, or let the solver play.

python3 play.py                              play by hand
python3 play.py --auto                       watch the solver play one game
python3 play.py --auto --games 20 --depth 3  play 20 games and print a summary
"""

import argparse
import random
import time

from game.game_mechanics import MOVES
from game.game_state import GameState
from solver.agents import expectimax_agent, play_game
from solver.heuristic import evaluate


def play_by_hand():
    directions = [direction for direction, _ in MOVES]
    game = GameState()
    print(game.board)

    while not game.game_over:
        try:
            direction = input(f"move ({', '.join(directions)}): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if direction not in directions:
            print("Invalid direction. Try again.")
            continue
        if not game.move(direction):
            print("No movement possible in that direction.")
            continue

        print(game.board)
        print("Score:", game.score)
        print("Maximum Tile:", game.board.get_max_tile())

    print("Game Over" if game.game_over else "Stopped")
    print("Final Score:", game.score)
    print("Highest Tile:", game.board.get_max_tile())


def show_step(direction, game):
    if direction is None:
        print(game.board)
        return
    print(direction)
    print(game.board)
    print("Score:", game.score)


def watch_game(agent):
    game, moves = play_game(agent, on_step=show_step)
    print("Game Over")
    print("Final Score:", game.score)
    print("Highest Tile:", game.board.get_max_tile())
    print("Moves:", moves)


def play_many(agent, games):
    scores, tiles = [], []
    total_moves = 0
    start = time.time()

    for number in range(1, games + 1):
        game, moves = play_game(agent)
        scores.append(game.score)
        tiles.append(game.board.get_max_tile())
        total_moves += moves
        print(f"game {number}: score {scores[-1]}, max tile {tiles[-1]}")

    seconds = time.time() - start
    print("games:", games)
    print("average score:", round(sum(scores) / games))
    print("best score:", max(scores))
    print("ms per move:", round(1000 * seconds / max(total_moves, 1), 1))
    for goal in (512, 1024, 2048, 4096):
        print(f"reached {goal}: {sum(tile >= goal for tile in tiles)}/{games}")


def main():
    parser = argparse.ArgumentParser(description="Play 2048 by hand or watch the solver.")
    parser.add_argument("--auto", action="store_true", help="let the solver play")
    parser.add_argument("--games", type=int, default=1, help="with --auto: number of games")
    parser.add_argument("--depth", type=int, default=2, help="with --auto: search depth")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    # Seeded once, so a run of several games is repeatable as a whole.
    if args.seed is not None:
        random.seed(args.seed)

    if not args.auto:
        play_by_hand()
        return

    agent = expectimax_agent(args.depth, evaluate)
    if args.games == 1:
        watch_game(agent)
    else:
        play_many(agent, args.games)


if __name__ == "__main__":
    main()
