# 2048 expectimax solver

COMP 560 final project. We built the game 2048, an expectimax solver for it, and an experiment that measures how much search depth and the leaf heuristic matter, over 200 seeded games per agent.

- Slides: [`COMP560 Final Project Presentation.pptx`](COMP560%20Final%20Project%20Presentation.pptx)
- Demo video: [`demo/demo.mp4`](demo/demo.mp4), more in [`demo/`](demo)
- Paper: [Final Paper (PDF)](paper/COMP_560%20Paper.pdf)
- LaTeX source: [main.tex](paper/main.tex)

<p align="center">
  <img src="demo/preview.gif" alt="The solver playing one game at search depth 3" width="720">
</p>

The clip is a recorded game at depth 3 that reaches 4096. It is one of the best games, not a typical one. Typical numbers are in [Results](#results).

## Contents

1. [Requirements and setup](#requirements-and-setup)
2. [Quick start](#quick-start)
3. [Reproduce the results](#reproduce-the-results)
4. [Rerun the experiments from scratch](#rerun-the-experiments-from-scratch)
5. [Results](#results)
6. [Timing](#timing)
7. [Agent names](#agent-names)
8. [How it works](#how-it-works)
9. [Repository layout](#repository-layout)
10. [Data](#data)
11. [Credits](#credits)
12. [AI use](#ai-use)

## Requirements and setup

- Python 3. Tested with Python 3.13 on Linux x86-64.
- The game, solver, experiments, statistics, timing and tests use the standard library only. There is nothing to install.
- Optional: `matplotlib` for the plots, `pillow` and the `ffmpeg` program for the demo video.

```
git clone https://github.com/Sethdf6/Comp-560-Final.git
cd Comp-560-Final
python3 -m pip install -r requirements-optional.txt   # optional
```

Run every command from the repository root.

## Quick start

```
python3 -m unittest                    # 31 tests, about 1 second
python3 -m experiments.run --summary   # results table from the recorded games
python3 -m experiments.verify          # replays 608 recorded games, about 2.5 minutes
python3 play.py --auto                 # watch the solver play one game
```

## Reproduce the results

Every reported number comes from [`results/games.csv`](results/games.csv), one row per game. The commands below rebuild those numbers from that file. The last one shows that the code still plays the recorded games.

| Result | Command | Time |
|---|---|---|
| Mean scores and tile shares | `python3 -m experiments.run --summary` | under 1 s |
| Intervals, p values, the 108 of 200 identical games, the seed split | `python3 -m experiments.stats` | under 1 s |
| Time per move | `python3 -m experiments.timing` | about 1 min |
| `results/chart.png` and `results/fig_2048.pdf` | `python3 -m experiments.plots` | a few seconds, needs matplotlib |
| Unit tests | `python3 -m unittest` | about 1 s |
| The recorded games are reproducible | `python3 -m experiments.verify` | about 2.5 min |

Notes:

- `experiments.stats` seeds its bootstrap, so it prints the same text on every run.
- `experiments.verify` replays 608 of the 1600 games (random, greedy and depth 1 for all 200 seeds, a few depth 2 games) and compares score, largest tile and move count with the csv. It also replays two recorded games move for move: all of `demo/game_d2.json` at depth 2 and the first 60 moves of `demo/game.json` at depth 3. It exits with status 1 on any mismatch. `--all` replays all 1600 games and takes hours.
- `experiments.plots` overwrites the two image files. Use `--chart PATH --figure PATH` to write somewhere else.
- `stats`, `plots` and `run --summary` read another file with `--csv PATH`. `stats` and `plots` need all eight agents in that file.

## Rerun the experiments from scratch

```
python3 -m experiments.run --games 200 --out results/rerun.csv
python3 -m experiments.stats --csv results/rerun.csv
```

- The runner skips every game that is already in the output file, so a run can be stopped and resumed. With the default output, `results/games.csv`, there is nothing left to play. Give a new file with `--out` to start clean. The recorded data is then never touched.
- Seeds are 0 to N-1 for every agent. The same seed gives the same game, move for move, so a full rerun gives the same scores, tiles and move counts as `results/games.csv`. Only the `seconds` column differs.
- `--agents` picks agents by csv name, for example `--agents random greedy "expectimax d2"`. `--workers N` sets the number of processes (default: all cores but two).

Rough cost for 200 games, summed over all cores:

| Agents | Time |
|---|---|
| random, greedy, expectimax d1 | under 1 minute |
| expectimax d2, d2 snake only, d2 empty only | about 1 hour together |
| d3 snake only | about 22 hours |
| expectimax d3 | about 31 hours |

Depth 3 takes hours even on many cores: one game is about 1400 moves and several minutes.

## Results

200 games per agent, seeds 0 to 199, on a 4x4 board.

![Share of games that reached 2048 and average score for every agent](results/chart.png)

| Agent (csv name) | What it does | Avg score | Reached 2048 | Reached 4096 |
|---|---|---|---|---|
| random | any legal move | 1154 | 0% | 0% |
| greedy | best move by heuristic, no search | 3216 | 0% | 0% |
| expectimax d1 | depth 1, snake with empty cell bonus | 3200 | 0% | 0% |
| expectimax d2 | depth 2, snake with empty cell bonus | 15674 | 26% | 0% |
| expectimax d3 | depth 3, snake with empty cell bonus | 23124 | 59% | 2% |
| d2 snake only | depth 2, snake score | 21188 | 46% | 6% |
| d2 empty only | depth 2, empty cell count | 9978 | 1% | 0% |
| **d3 snake only** | **depth 3, snake score** | **27575** | **64%** | **10%** |

The paper reports shares with one decimal, 58.5% and 9.5%, where this table rounds to 59% and 10%.

Key findings:

- Search depth matters most. With the bonus heuristic, 2048 is reached in 0% of games at depth 1, 26% at depth 2 and 59% at depth 3.
- Depth 1 is almost the same as greedy. The two played the identical game in 108 of 200 seeds.
- The snake part of the heuristic does the work. Empty cells alone reached 2048 in 1 of 200 games.
- The empty cell bonus we started with hurts. At depth 2 the snake score alone reaches 2048 in 46% of games against 26%. At depth 3 the 2048 gap is within noise (64% against 59%), but the snake score alone still has the higher mean score and reaches 4096 in 19 games against 3.
- Deeper search is slow. See [Timing](#timing).

The full table (median, 512 and 1024 columns, moves) and more notes are in [`results/README.md`](results/README.md).

## Timing

Time for one move, measured by `python3 -m experiments.timing` on one x86-64 core with Python 3.13:

| Depth | Snake score | Snake with bonus |
|---|---|---|
| 1 | about 0.1 ms | about 0.16 ms |
| 2 | about 4.5 ms | about 6.6 ms |
| 3 | about 220 ms | about 380 ms |

Each extra level costs roughly 40 to 60 times more. Repeated runs vary by 20 to 25%, so expect numbers near these, not equal to them. The script times `best_move` on 97 boards taken from `demo/game_d2.json` and plays no games.

The `seconds` column of the csv was measured with 14 games running at once, so it is slower than these numbers.

## Agent names

The csv keeps the names we used while running the experiments. The paper uses shorter labels.

| Name in `games.csv` | Name in the paper | Depth | Leaf heuristic |
|---|---|---|---|
| random | random | none | none |
| greedy | greedy, bonus | no search | snake with bonus |
| expectimax d1 | depth 1, bonus | 1 | snake with bonus |
| expectimax d2 | depth 2, bonus | 2 | snake with bonus |
| expectimax d3 | depth 3, bonus | 3 | snake with bonus |
| d2 snake only | depth 2, snake | 2 | snake score |
| d2 empty only | depth 2, empty | 2 | number of empty cells |
| d3 snake only | depth 3, snake | 3 | snake score |

Both sets of names are defined in [`solver/agents.py`](solver/agents.py) (`AGENTS` and `PAPER_NAMES`).

## How it works

The player picks a move, then the game adds a tile at random. Expectimax follows the same two steps: a max node takes the best move, a chance node takes the weighted average over every tile that can spawn.

```mermaid
flowchart TD
    board["current board"] --> max{"max node<br>try left, right, up, down"}
    max -->|"each legal move"| chance(("chance node<br>every tile that can spawn"))
    chance -->|"2 with 90%, 4 with 10%<br>in each empty cell"| more{"depth left?"}
    more -->|"yes"| max
    more -->|"no"| leaf["heuristic<br>snake score of the board"]
```

- **Chance node** ([`solver/chance.py`](solver/chance.py)): a spawn is a 2 with 90% odds and a 4 with 10% odds, in any empty cell. The search does not guess the tile. `spawn_outcomes(board)` lists every option with its probability (12 boards for 6 empty cells) and `chance_value(board, value_fn)` returns the weighted average of `value_fn` over them. `value_fn` is a heuristic or the next level of the search.
- **Search** ([`solver/expectimax.py`](solver/expectimax.py)): `best_move(board, evaluate, depth)` returns `"left"`, `"right"`, `"up"`, `"down"`, or `None` when no move is legal. Depth counts player moves. A move that changes nothing is not legal. Ties go to the earlier move in that order.
- **Heuristic** ([`solver/heuristic.py`](solver/heuristic.py)): `snake_score` rewards big tiles that follow a snake path from the top left corner. `snake_with_bonus` multiplies it by a bonus for every empty cell; it was our first heuristic and did worse. `evaluate` is the solver's default and equals `snake_score`.

```python
from game.game_state import GameState
from solver.expectimax import best_move
from solver.heuristic import evaluate

game = GameState()
while not game.game_over:
    game.move(best_move(game.board, evaluate, depth=2))
print(game.score, game.board.get_max_tile())
```

## Repository layout

| Path | What is in it |
|---|---|
| `play.py` | play in the terminal, or watch the solver with `--auto` |
| `game/` | `board.py` (grid), `game_mechanics.py` (moves, merges, game over test), `game_state.py` (one game with score and random spawns) |
| `solver/` | `chance.py`, `expectimax.py`, `heuristic.py`, and `agents.py` (the eight agents and the loop that plays one game) |
| `experiments/` | the code behind the numbers: `run.py` (play games into a csv), `data.py` (csv loading, results table), `stats.py`, `timing.py`, `plots.py`, `verify.py` |
| `results/` | `games.csv` (the data), `chart.png`, notes |
| `tests/` | unit tests |
| `demo/` | recorded games, videos, and the scripts that make them |
| `requirements-optional.txt` | packages for the plots and the video |

Other commands:

| Command | What it does |
|---|---|
| `python3 play.py` | play by hand |
| `python3 play.py --auto --depth 3 --games 20 --seed 0` | let the solver play 20 games and print a summary |
| `python3 -m demo.record --depth 3 --seed 29 --out demo/game.json` | record one game; this overwrites `demo/game.json` |
| `python3 -m demo.render demo/game.json demo/demo.mp4 --seconds 45` | turn a recorded game into a video, needs pillow and ffmpeg |

## Data

[`results/games.csv`](results/games.csv) is the only data: 1600 games, 200 for each of the eight agents, all played by the code in this repository. No external data and no models are used.

| Column | Meaning |
|---|---|
| `agent` | agent name, see [Agent names](#agent-names) |
| `seed` | seed of the random generator, set once before the game starts |
| `score` | final score: the sum of all merged tiles |
| `max_tile` | largest tile on the final board |
| `moves` | number of moves played |
| `seconds` | wall time of the game, measured with 14 games running at once |

The two recorded games in `demo/` (`game.json`, `game_d2.json`) were also produced by this code. They are used for the video, for the timing boards and by `experiments.verify`.

## Credits

- The game 2048 is by Gabriele Cirulli. The game code here is our own implementation of its rules.
- No outside code, data or models are used. Every result comes from games played by this code.

## AI use

We used AI assistants (Claude and ChatGPT) for the parts below.

- **Experiment infrastructure**: the tooling around the experiments. Running games in parallel, saving every game to a csv, resuming an interrupted run, and scaling the evaluation to 200 games per agent.
- **Experiment runs**: running the agent and depth sweeps and collecting the results into the tables.
- **Figures, video and README**: the results chart, the demo videos and this README.
- **Testing and verification**: test scaffolding, debugging, and an end to end check of the code against an independent reference implementation.
- **Bug finding and code review**: reviewing the code for errors. This found the `has_moves` bug on an empty board.
- **Statistics checks**: checking the reported numbers, such as medians, rounding, and whether a gap is larger than sampling noise.
- **Cleanup**: naming, comments and small simplifications.
- **Statistics and timing**: the scripts that print the intervals, tests and time per move.
- **Proofreading**: spelling and wording of the written notes.
- **Final restructuring**: the reorganization of the code into the current layout, the replay check in `experiments/verify.py`, and the rewrite of this README.
- **LaTeX formatting and text condensation**: ChatGPT was used for LaTeX formatting and text condensation.

All numbers above come from `results/games.csv` and can be rebuilt with the commands in this README.
