"""Print the intervals and tests used in the paper from results/games.csv.

python3 -m experiments.stats

Standard library only. The bootstrap is seeded, so the output is the same on every run.
"""

import argparse
import math
import random
import statistics

from experiments.data import RESULTS_FILE, load_rows, require_all_agents, wilson
from solver.agents import AGENTS

# (agent a, agent b) pairs compared in the paper.
COMPARISONS = [
    ("expectimax d2", "greedy"),
    ("expectimax d3", "expectimax d2"),
    ("d3 snake only", "d2 snake only"),
    ("d2 snake only", "expectimax d2"),
    ("d3 snake only", "expectimax d3"),
]


def load(path=RESULTS_FILE):
    """Return {agent: {seed: (score, max_tile, moves)}}."""
    rows = load_rows(path)
    require_all_agents(rows, path)
    games = {name: {} for name in AGENTS}
    for row in rows:
        games[row["agent"]][int(row["seed"])] = (
            int(row["score"]), int(row["max_tile"]), int(row["moves"]))
    return games


def bootstrap_mean(values, rounds=4000):
    """95% percentile bootstrap interval for the mean."""
    size = len(values)
    means = sorted(sum(random.choices(values, k=size)) / size for _ in range(rounds))
    return means[int(0.025 * rounds)], means[int(0.975 * rounds) - 1]


def fisher(a, b, c, d):
    """Two sided Fisher exact test for the table [[a, b], [c, d]]."""
    def log_prob(x):
        return (math.lgamma(a + b + 1) + math.lgamma(c + d + 1)
                + math.lgamma(a + c + 1) + math.lgamma(b + d + 1)
                - math.lgamma(a + b + c + d + 1)
                - math.lgamma(x + 1) - math.lgamma(a + b - x + 1)
                - math.lgamma(a + c - x + 1) - math.lgamma(d - a + x + 1))

    seen = log_prob(a)
    low = max(0, a - d)
    high = min(a + b, a + c)
    return min(1.0, sum(math.exp(log_prob(x)) for x in range(low, high + 1)
                        if log_prob(x) <= seen + 1e-9))


def mann_whitney(first, second):
    """Two sided p value, normal approximation with tie and continuity correction."""
    both = sorted([(value, 0) for value in first] + [(value, 1) for value in second])
    ranks = [0.0] * len(both)
    ties = 0
    start = 0
    while start < len(both):
        end = start
        while end + 1 < len(both) and both[end + 1][0] == both[start][0]:
            end += 1
        for spot in range(start, end + 1):
            ranks[spot] = (start + end) / 2 + 1
        count = end - start + 1
        ties += count ** 3 - count
        start = end + 1

    n1, n2 = len(first), len(second)
    total = n1 + n2
    rank_sum = sum(rank for rank, (_, group) in zip(ranks, both) if group == 0)
    u = rank_sum - n1 * (n1 + 1) / 2
    spread = math.sqrt(n1 * n2 / 12 * (total + 1 - ties / (total * (total - 1))))
    z = (abs(u - n1 * n2 / 2) - 0.5) / spread
    return min(1.0, math.erfc(max(z, 0.0) / math.sqrt(2)))


def correlation(first, second):
    mean_a, mean_b = statistics.mean(first), statistics.mean(second)
    top = sum((a - mean_a) * (b - mean_b) for a, b in zip(first, second))
    bottom = math.sqrt(sum((a - mean_a) ** 2 for a in first) * sum((b - mean_b) ** 2 for b in second))
    return top / bottom


def reached(games, tile, seeds=None):
    return sum(max_tile >= tile for seed, (_, max_tile, _) in games.items()
               if seeds is None or seed in seeds)


def main():
    parser = argparse.ArgumentParser(description="Print the statistics used in the paper.")
    parser.add_argument("--csv", default=RESULTS_FILE)
    args = parser.parse_args()

    random.seed(0)
    games = load(args.csv)

    print("per agent: mean score [95% bootstrap], share reaching 2048 and 4096 [95% wilson]")
    for name in AGENTS:
        rows = games[name]
        count = len(rows)
        scores = [score for score, _, _ in rows.values()]
        low, high = bootstrap_mean(scores)
        line = f"{name:14s} mean {sum(scores) / count:6.0f} [{low:.0f}, {high:.0f}]"
        for tile in (2048, 4096):
            hits = reached(rows, tile)
            w_low, w_high = wilson(hits, count)
            line += f"  {tile}: {hits}/{count} = {100 * hits / count:.1f}% [{w_low:.1f}, {w_high:.1f}]"
        line += f"  best tile {max(tile for _, tile, _ in rows.values())}"
        print(line)

    print()
    print("comparisons, samples treated as independent, p values not corrected")
    for name_a, name_b in COMPARISONS:
        rows_a, rows_b = games[name_a], games[name_b]
        count_a, count_b = len(rows_a), len(rows_b)
        print(f"{name_a} vs {name_b}")
        for tile in (2048, 4096):
            hits_a, hits_b = reached(rows_a, tile), reached(rows_b, tile)
            p = fisher(hits_a, count_a - hits_a, hits_b, count_b - hits_b)
            print(f"  reached {tile}: {hits_a} vs {hits_b}, fisher p = {p:.2g}")
        p = mann_whitney([row[0] for row in rows_a.values()], [row[0] for row in rows_b.values()])
        seeds = sorted(set(rows_a) & set(rows_b))
        r = correlation([rows_a[seed][0] for seed in seeds], [rows_b[seed][0] for seed in seeds])
        print(f"  score: mann whitney p = {p:.2g}, same seed score correlation = {r:.3f}")

    print()
    print("depth 3, snake only vs snake with bonus, games that reached 2048")
    first = set(range(50))
    rest = set(range(50, 200))
    for label, seeds in (("seeds 0 to 49", first), ("seeds 50 to 199", rest)):
        print(f"  {label}: {reached(games['d3 snake only'], 2048, seeds)} vs "
              f"{reached(games['expectimax d3'], 2048, seeds)}")

    greedy, depth_1 = games["greedy"], games["expectimax d1"]
    shared = set(greedy) & set(depth_1)
    same = sum(greedy[seed] == depth_1[seed] for seed in shared)
    print()
    print(f"greedy and expectimax d1 played the identical game in {same} of {len(shared)} seeds")


if __name__ == "__main__":
    main()
