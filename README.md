# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DLiiMaGaming/knapsack-blitz-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DLiiMaGaming/knapsack-blitz-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun bounty [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) (also at https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): an exact 0/1 knapsack solver in Python 3.13, standard library only, built for the least CPU time among entries that pass every hidden test.

## How it works

`main.py` reads a batch of cases from `/input/<id>.in` and writes one answer
line per case to `/output/<id>.out`. For each case it picks the cheapest exact
route:

- **All fit** — total weight of the usable items is at most `W`: the answer is
  their total value.
- **Branch and bound** — items sorted by value density (order verified by
  exact cross-multiplication), DFS with a fractional-knapsack upper bound
  under a node budget. If the budget runs out, the case falls through to a
  bound-guaranteed method below; the budget bounds wasted work, never
  correctness.
- **Packed-integer DP over capacities** — the whole DP row lives in one big
  integer, one guard-bit field per capacity; each item is a shift, a packed
  add, and a fieldwise max in C big-int arithmetic. Used directly for tiny
  cases and as the `n * W <= 2,000,000` fallback.
- **Packed-integer DP over values** — same packing, fieldwise minimum weight
  per value; the `n * total value <= 2,000,000` fallback.
- **Meet in the middle** — `n <= 30` fallback: nondominated frontiers of both
  halves combined with binary search (pairs that fill `W` exactly included).

Large narrow-capacity cases first keep only the top `floor(W/w)` values of
each weight `w`. Items heavier than `W` and zero-value items are dropped up
front; parsing is a single bulk `map(int, data.split())` with sliced
weight/value columns.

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
