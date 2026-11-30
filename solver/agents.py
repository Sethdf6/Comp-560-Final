"""The agents compared in the paper and the loop that plays one game."""

import random

from game.game_mechanics import legal_moves
from game.game_state import GameState
from solver.expectimax import best_move
from solver.heuristic import empty_cells, snake_score, snake_with_bonus


def random_agent(board):
    options = legal_moves(board)
    return random.choice(options)[0] if options else None


def greedy_agent(board):
    """Best move by heuristic alone: no search and no chance node."""
    options = legal_moves(board)
    if not options:
        return None
    return max(options, key=lambda option: option[2] + snake_with_bonus(option[1]))[0]


def expectimax_agent(depth, value_fn):
    return lambda board: best_move(board, value_fn, depth)


# Keys are the agent names stored in results/games.csv.
AGENTS = {
    "random": random_agent,
    "greedy": greedy_agent,
    "expectimax d1": expectimax_agent(1, snake_with_bonus),
    "expectimax d2": expectimax_agent(2, snake_with_bonus),
    "expectimax d3": expectimax_agent(3, snake_with_bonus),
    "d2 snake only": expectimax_agent(2, snake_score),
    "d2 empty only": expectimax_agent(2, empty_cells),
    "d3 snake only": expectimax_agent(3, snake_score),
}

# Name in the csv to name in the paper.
PAPER_NAMES = {
    "random": "random",
    "greedy": "greedy, bonus",
    "expectimax d1": "depth 1, bonus",
    "expectimax d2": "depth 2, bonus",
    "expectimax d3": "depth 3, bonus",
    "d2 snake only": "depth 2, snake",
    "d2 empty only": "depth 2, empty",
    "d3 snake only": "depth 3, snake",
}


def play_game(agent, seed=None, on_step=None):
    """Play one game and return (game, number of moves).

    A seed fixes the whole game; None leaves the random generator as it is.
    on_step(direction, game) runs once for the start board, with direction None,
    and then after every move.
    """
    if seed is not None:
        random.seed(seed)
    game = GameState()
    moves = 0
    if on_step:
        on_step(None, game)

    while not game.game_over:
        direction = agent(game.board)
        if direction is None:
            break
        game.move(direction)
        moves += 1
        if on_step:
            on_step(direction, game)

    return game, moves
