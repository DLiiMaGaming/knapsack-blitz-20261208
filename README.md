# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DLiiMaGaming/knapsack-blitz-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DLiiMaGaming/knapsack-blitz-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun bounty [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) (also at https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): an exact 0/1 knapsack solver in Python 3.13, standard library only, built for the least CPU time among entries that pass every hidden test.

## How it works

`main.py` reads a batch of cases from `/input/<id>.in` and writes one answer
line per case to `/output/<id>.out`. For each case it picks the cheapest exact
method the case's bound allows:

- **All fit** — total weight of the usable items is at most `W`: the answer is
  their total value.
- **Meet in the middle** — `n <= 30`: subset sums of both halves, pruned to the
  nondominated frontier, combined with binary search (pairs that fill `W`
  exactly are included).
- **DP over capacities** — `n * W <= 2,000,000`: classic 0/1 DP with a
  list-comprehension inner step.
- **DP over values** — `n * total value <= 2,000,000`: DP for the minimum
  weight per value, then the largest value whose weight fits.

A Pareto-frontier DP stands by as a fallback. Items heavier than `W` and
zero-value items are dropped up front; parsing is a single bulk
`map(int, data.split())`.

## Run

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

## Verification

All four public examples pass (including the corrected second example,
answers `0` and `11`), plus 300 small random cases checked against brute
force, meet-in-the-middle cases at `n = 26/28/30`, 1,500 small cases, and
hidden-test-shaped stress cases (N = 20,000 / W = 4,000, N = 150 / W = 8,000,
N = 20,000 / W = 60, value-DP N = 500, 15,000 all-fit items). The practice
example runs in ~0.14 s locally.

## License

MIT — see [LICENSE](LICENSE).
