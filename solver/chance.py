"""Chance node of expectimax: the random tile that follows every move."""

# Same odds as GameState.add_random_tile.
SPAWN_ODDS = ((2, 0.9), (4, 0.1))


def spawn_outcomes(board):
    """Return (probability, board) for every tile the next spawn can produce."""
    empty_cells = board.get_empty_cells()
    if not empty_cells:
        return []

    cell_odds = 1 / len(empty_cells)
    outcomes = []

    for row, col in empty_cells:
        for value, value_odds in SPAWN_ODDS:
            new_board = board.copy()
            new_board.set_tile(row, col, value)
            outcomes.append((cell_odds * value_odds, new_board))

    return outcomes


def chance_value(board, value_fn):
    """Expected value_fn(board) over every spawn on a board that waits for its tile."""
    outcomes = spawn_outcomes(board)

    # Full board, nothing can spawn.
    if not outcomes:
        return value_fn(board)

    return sum(odds * value_fn(new_board) for odds, new_board in outcomes)
