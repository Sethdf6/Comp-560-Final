"""One game of 2048: the board, the score and the random tile spawns."""

import random

from game.board import Board
from game.game_mechanics import MOVES, has_moves

_MOVE_FUNCTIONS = dict(MOVES)


class GameState:
    def __init__(self, size=4):
        self.board = Board(size)
        self.score = 0
        self.game_over = False
        self.add_random_tile()
        self.add_random_tile()

    def add_random_tile(self):
        empty_cells = self.board.get_empty_cells()
        if not empty_cells:
            return
        # Two draws per spawn, cell first; the order fixes the game for a given seed.
        row, col = random.choice(empty_cells)
        value = 2 if random.random() < 0.9 else 4
        self.board.set_tile(row, col, value)

    def move(self, direction):
        """Apply a move and spawn a tile; return False if the move is not legal."""
        if self.game_over or direction not in _MOVE_FUNCTIONS:
            return False

        new_board, score = _MOVE_FUNCTIONS[direction](self.board)
        if new_board.grid == self.board.grid:
            return False

        self.board = new_board
        self.score += score
        self.add_random_tile()
        self.game_over = not has_moves(self.board)
        return True
