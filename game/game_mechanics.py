"""The rules of 2048: sliding, merging and the game over test.

Every move returns a new board and the points gained; the input is not changed.
"""

from game.board import Board


def move_row_left(row):
    tiles = [tile for tile in row if tile != 0]
    new_row = []
    score = 0
    i = 0

    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            new_tile = tiles[i] * 2
            score += new_tile
            new_row.append(new_tile)
            i += 2
        else:
            new_row.append(tiles[i])
            i += 1

    new_row.extend([0] * (len(row) - len(new_row)))
    return new_row, score


def move_left(board):
    new_grid = []
    total_score = 0

    for row in board.grid:
        new_row, score = move_row_left(row)
        new_grid.append(new_row)
        total_score += score

    return Board(board.size, new_grid), total_score


def move_right(board):
    new_grid = []
    total_score = 0

    for row in board.grid:
        new_row, score = move_row_left(row[::-1])
        new_grid.append(new_row[::-1])
        total_score += score

    return Board(board.size, new_grid), total_score


def _transpose(board):
    return Board(board.size, [list(column) for column in zip(*board.grid)])


def move_up(board):
    moved, total_score = move_left(_transpose(board))
    return _transpose(moved), total_score


def move_down(board):
    moved, total_score = move_right(_transpose(board))
    return _transpose(moved), total_score


# The order is part of the results: ties in the search go to the earlier move,
# and the random agent draws from the legal moves in this order.
MOVES = (
    ("left", move_left),
    ("right", move_right),
    ("up", move_up),
    ("down", move_down),
)


def legal_moves(board):
    """Return (direction, board after the move, points gained) for every move that changes the board."""
    options = []
    for direction, move in MOVES:
        moved, gained = move(board)
        if moved.grid != board.grid:
            options.append((direction, moved, gained))
    return options


def has_moves(board):
    """Return True if any move would change the board."""
    # An empty board has nothing to slide or merge.
    if board.get_max_tile() == 0:
        return False

    if not board.is_board_full():
        return True

    for i in range(board.size):
        for j in range(board.size):
            tile = board.get_tile(i, j)
            if i + 1 < board.size and tile == board.get_tile(i + 1, j):
                return True
            if j + 1 < board.size and tile == board.get_tile(i, j + 1):
                return True

    return False
