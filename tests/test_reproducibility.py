"""A fast version of experiments.verify: the code still plays the recorded games."""

import random
import unittest

from experiments.data import load_rows
from experiments.run import play
from experiments.verify import replay_recording
from solver.agents import AGENTS, PAPER_NAMES, play_game, random_agent


class TestRecordedGames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recorded = {(row["agent"], int(row["seed"])): row for row in load_rows()}

    def test_agent_names_match_the_csv(self):
        self.assertEqual(set(AGENTS), {name for name, _ in self.recorded})
        self.assertEqual(list(PAPER_NAMES), list(AGENTS))

    def test_fast_agents_repeat_their_csv_rows(self):
        for name in ("random", "greedy", "expectimax d1"):
            for seed in (0, 1):
                with self.subTest(agent=name, seed=seed):
                    row = play((name, seed))
                    expected = self.recorded[name, seed]
                    for field in ("score", "max_tile", "moves"):
                        self.assertEqual(row[field], int(expected[field]))

    def test_depth_2_recording_replays_move_for_move(self):
        self.assertIsNone(replay_recording("demo/game_d2.json", 50))


class TestSeeding(unittest.TestCase):
    def result(self, seed=None):
        game, moves = play_game(random_agent, seed)
        return game.board.grid, game.score, moves

    def test_seed_fixes_the_game(self):
        self.assertEqual(self.result(seed=7), self.result(seed=7))

    def test_no_seed_leaves_the_generator_untouched(self):
        random.seed(7)
        first, second = self.result(), self.result()
        self.assertEqual(first, self.result(seed=7))
        # The second game continues the same random stream, so it is a different game.
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
