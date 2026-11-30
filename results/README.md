# Results

200 games per agent, seeds 0 to 199, 4x4 board.
Every row of `games.csv` is one game. The columns are explained in the [main README](../README.md#data).

Run from the repository root.

```
python3 -m experiments.run --summary     # the table below
python3 -m experiments.stats             # intervals and tests in the paper
python3 -m experiments.timing            # time per move
python3 -m experiments.plots             # chart.png and fig_2048.pdf, needs matplotlib
python3 -m experiments.verify            # replay 608 of the games against the csv
python3 -m experiments.run --games 200 --out results/rerun.csv   # play everything again, takes hours
```

## Agents

- random: any legal move
- greedy: best move by heuristic, no search
- expectimax d1, d2, d3: search depth in player moves
- d2 snake only, d2 empty only, d3 snake only: one part of the heuristic

Greedy and expectimax d1 to d3 use `snake_with_bonus`, the first heuristic we tried.
It is the snake score times a bonus for every empty cell.
The solver now uses the snake score alone, because it did better here.

The paper calls these agents random, "greedy, bonus", "depth 1, bonus", "depth 2, bonus", "depth 3, bonus", "depth 2, snake", "depth 2, empty" and "depth 3, snake". The full mapping is in the [main README](../README.md#agent-names).

## Table

The tile columns show the share of games that reached that tile.

| agent | games | avg score | median score | 512 | 1024 | 2048 | 4096 | avg moves |
|---|---|---|---|---|---|---|---|---|
| random | 200 | 1154 | 1152 | 0% | 0% | 0% | 0% | 122 |
| greedy | 200 | 3216 | 2778 | 17% | 2% | 0% | 0% | 260 |
| expectimax d1 | 200 | 3200 | 2768 | 14% | 2% | 0% | 0% | 261 |
| expectimax d2 | 200 | 15674 | 14788 | 97% | 75% | 26% | 0% | 888 |
| expectimax d3 | 200 | 23124 | 24660 | 99% | 94% | 59% | 2% | 1235 |
| d2 snake only | 200 | 21188 | 16870 | 95% | 78% | 46% | 6% | 1130 |
| d2 empty only | 200 | 9978 | 7710 | 94% | 47% | 1% | 0% | 624 |
| d3 snake only | 200 | 27575 | 27312 | 99% | 94% | 64% | 10% | 1431 |

The paper reports shares with one decimal, 58.5% and 9.5%, where this table rounds to 59% and 10%.

## Time per move

One x86-64 core, Python 3.13, measured by `python3 -m experiments.timing` on 97 boards from `demo/game_d2.json`.

| depth | snake score | snake with bonus |
|---|---|---|
| 1 | about 0.1 ms | about 0.16 ms |
| 2 | about 4.5 ms | about 6.6 ms |
| 3 | about 220 ms | about 380 ms |

Repeated runs vary by 20 to 25%.
The `seconds` column in the csv was measured with 14 games running at once, so it is slower than this.

## Statistics

`python3 -m experiments.stats` prints the intervals and tests in the paper.
It needs no packages, and its bootstrap is seeded, so the output is the same on every run.

## What we see

- Search depth matters most. 2048 is reached in 0% of games at depth 1, 26% at depth 2 and 59% at depth 3.
- Depth 1 is almost the same as greedy. They played the identical game in 108 of 200 seeds. One level of chance does not change the choice much.
- Each extra level costs roughly 40 to 60 times more time.
- The snake part of the heuristic does the work. Empty cells alone reached 2048 in 1 of 200 games.
- The empty cell bonus hurts. At depth 2 snake only reaches 2048 in 46% of games, snake with the bonus in 26%.
- At depth 3 the gap is smaller. 2048 is reached in 64% against 59%, which is close. The average score is 27575 against 23124, and 4096 is reached in 19 games against 3.
- The best agent is depth 3 with snake only. It reached 4096 in 19 of 200 games. No agent reached 8192.

The first run had 50 games per agent. The depth 3 gap for 2048 looked bigger there, 72% against 52%.
The other findings stayed the same with 200 games.
