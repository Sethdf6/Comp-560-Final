"""Leaf heuristics: each takes a board and returns a number, higher is better."""

# Worth of one empty cell in snake_with_bonus.
EMPTY_WEIGHT = 0.1

_weights_cache = {}


def snake_weights(size):
    """Powers of two that fall along a snake path from the top left corner.

    Row 0 runs left to right, row 1 right to left, and so on.
    """
    if size not in _weights_cache:
        weights = [[0] * size for _ in range(size)]
        rank = size * size - 1

        for row in range(size):
            cols = range(size) if row % 2 == 0 else range(size - 1, -1, -1)
            for col in cols:
                weights[row][col] = 2 ** rank
                rank -= 1

        _weights_cache[size] = weights

    return _weights_cache[size]


def snake_score(board):
    """Weighted tile sum: big tiles should sit early on the snake path, in order."""
    weights = snake_weights(board.size)
    total = 0

    for row in range(board.size):
        for col in range(board.size):
            total += board.grid[row][col] * weights[row][col]

    # Scale so the best cell has weight 1.
    return total / weights[0][0]


def snake_with_bonus(board):
    """Our first heuristic: the snake score times a bonus for every empty cell."""
    empty = len(board.get_empty_cells())
    return snake_score(board) * (1 + EMPTY_WEIGHT * empty)


def empty_cells(board):
    return len(board.get_empty_cells())


# Default heuristic of the solver; it beat snake_with_bonus in the experiments.
evaluate = snake_score
