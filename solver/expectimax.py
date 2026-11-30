"""Expectimax search for the next 2048 move."""

from game.game_mechanics import legal_moves
from solver.chance import chance_value


def _max_node(board, depth, evaluate):
    if depth == 0:
        return None, evaluate(board)

    best_direction = None
    best_value = float("-inf")
    for direction, moved, gained in legal_moves(board):
        # One depth level is one player move followed by its random spawn.
        value = gained + chance_value(
            moved, lambda spawned: _max_node(spawned, depth - 1, evaluate)[1]
        )
        # Strict comparison: a tie keeps the earlier move.
        if value > best_value:
            best_direction, best_value = direction, value

    if best_direction is None:
        return None, evaluate(board)
    return best_direction, best_value


def best_move(board, evaluate, depth=2):
    """Return the legal move with the highest expected value, or None at game over.

    Depth counts player moves, including the one returned.
    evaluate scores leaf and terminal boards.
    """
    if not isinstance(depth, int) or depth < 1:
        raise ValueError("depth must be a positive integer")
    return _max_node(board, depth, evaluate)[0]
