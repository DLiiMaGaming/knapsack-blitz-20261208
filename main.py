"""Exact 0/1 knapsack solver for a batch of cases (v2).

Reads the batch from /input/<id>.in (stdin is closed, stdout is not
read) and writes one answer line per case to /output/<id>.out.

Per case, cheapest exact route first: all-items-fit sum; tiny cases go
straight to a packed-integer (SWAR) DP over capacities; everything else
tries branch-and-bound with a fractional-knapsack bound under a node
budget, falling back to the bound-guaranteed exact method (SWAR DP over
capacities, SWAR DP over values, or meet-in-the-middle frontier) if the
budget runs out.  Every route is exact; the budget only bounds wasted
work, never correctness.
"""

import os
from bisect import bisect_right

LIMIT = 2000000


def _repunit(fields, width):
    """Integer with a 1 in the low bit of each of `fields` fields."""
    r = 1
    covered = 1
    while covered < fields:
        r |= r << (covered * width)
        covered *= 2
    return r


def dp_capacity(ws, vs, W, total_v):
    """DP over capacities packed into one big integer.

    Field c (width F bits, top bit a guard) holds the best value using
    capacity at most c.  Adding an item is a shift, a packed add, and a
    fieldwise max done with guard-bit arithmetic, all in C big-int ops.
    Values stay below 2**(F-1) because F-1 > log2(total value).
    """
    F = total_v.bit_length() + 1
    mask = (1 << ((W + 1) * F)) - 1
    R = _repunit(W + 1, F) & mask
    H = R << (F - 1)
    dp = 0
    for wt, val in zip(ws, vs):
        cand = ((dp + val * R) << (wt * F)) & mask
        m = (cand + H - dp) & H          # guard bit set where cand >= dp
        sel = m - (m >> (F - 1))         # expand to a full-field mask
        dp ^= (dp ^ cand) & sel
    return (dp >> (W * F)) & ((1 << F) - 1)


def dp_value(ws, vs, W, total_w, total_v):
    """DP over values packed into one big integer (fieldwise min)."""
    INF = total_w + 1
    F = (total_w + max(ws) + 1).bit_length() + 1
    mask = (1 << ((total_v + 1) * F)) - 1
    R = _repunit(total_v + 1, F) & mask
    H = R << (F - 1)
    inf_r = INF * R
    dp = inf_r - INF                     # dp[0] = 0, rest INF
    low = {}
    for wt, val in zip(ws, vs):
        cand = ((dp + wt * R) << (val * F)) & mask
        fill = low.get(val)
        if fill is None:
            fill = inf_r & ((1 << (val * F)) - 1)
            low[val] = fill
        cand |= fill                     # fields below val stay INF
        m = (dp + H - cand) & H          # guard bit set where dp >= cand
        sel = m - (m >> (F - 1))
        dp ^= (dp ^ cand) & sel
    m = ((W * R) + H - dp) & H           # guard bit set where dp <= W
    return (m.bit_length() - 1 - (F - 1)) // F


def frontier(ws, vs, W):
    """Nondominated (weight, value) pairs, sorted by weight."""
    fr = [(0, 0)]
    for w, v in zip(ws, vs):
        cand = [(a + w, b + v) for a, b in fr if a + w <= W]
        merged = sorted(fr + cand)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                pruned.append((a, b))
                best = b
        fr = pruned
    return fr


def meet_in_middle(ws, vs, W):
    h = len(ws) // 2
    left = frontier(ws[:h], vs[:h], W)
    right = frontier(ws[h:], vs[h:], W)
    bw = [w for w, _ in right]
    bv = [v for _, v in right]
    ans = 0
    for w, v in left:
        j = bisect_right(bw, W - w) - 1
        if j >= 0:
            s = v + bv[j]
            if s > ans:
                ans = s
    return ans


def branch_and_bound(ws, vs, W, node_cap):
    """Exact DFS with fractional bound; None if the node budget runs out."""
    items = sorted(zip(ws, vs), key=lambda x: -x[1] / x[0])
    # The fractional bound is only an upper bound if efficiencies are in
    # true descending order; float keys can misorder near-equal ratios,
    # so verify adjacently by cross-multiplication and repair if needed.
    for i in range(len(items) - 1):
        w1, v1 = items[i]
        w2, v2 = items[i + 1]
        if v1 * w2 < v2 * w1:
            from fractions import Fraction
            items.sort(key=lambda x: -Fraction(x[1], x[0]))
            break
    n = len(items)
    pw = [0] * (n + 1)
    pv = [0] * (n + 1)
    for i, (w, v) in enumerate(items):
        pw[i + 1] = pw[i] + w
        pv[i + 1] = pv[i] + v
    # Greedy feasible solution as the first lower bound.
    cap = W
    best = 0
    for w, v in items:
        if w <= cap:
            cap -= w
            best += v
    nodes = 0
    stack = [(0, W, 0)]
    while stack:
        i, cap, val = stack.pop()
        nodes += 1
        if nodes > node_cap:
            return None
        if val > best:
            best = val
        if i >= n:
            continue
        k = bisect_right(pw, pw[i] + cap) - 1
        bound = val + (pv[k] - pv[i])
        if k < n:
            bound += items[k][1] * (cap - (pw[k] - pw[i])) / items[k][0]
        # Prune only when even the (float-rounded) bound cannot reach
        # best+1; the 0.01 margin dwarfs float error at these sizes.
        if bound < best + 0.99:
            continue
        w, v = items[i]
        stack.append((i + 1, cap, val))
        if w <= cap:
            stack.append((i + 1, cap - w, val + v))
    return best


def prune_by_weight(ws, vs, W):
    """Keep only the top floor(W/w) values of each weight w.

    No feasible set uses more than floor(W/w) items of weight w, and
    swapping in the largest values of that weight never hurts.
    """
    groups = {}
    for w, v in zip(ws, vs):
        groups.setdefault(w, []).append(v)
    nws = []
    nvs = []
    for w, vals in groups.items():
        keep = W // w
        if len(vals) > keep:
            vals.sort(reverse=True)
            del vals[keep:]
        nws += [w] * len(vals)
        nvs += vals
    return nws, nvs


def solve_case(ws, vs, W, total_w, total_v):
    n = len(ws)
    if n == 0:
        return 0
    if total_w <= W:
        return total_v
    if n > 400 and W <= 100000:
        ws, vs = prune_by_weight(ws, vs, W)
        n = len(ws)
        total_w = sum(ws)
        total_v = sum(vs)
        if total_w <= W:
            return total_v
    cap_cost = n * W
    val_cost = n * total_v
    # Tiny cases: packed DP beats any search overhead.
    if cap_cost <= 2500:
        return dp_capacity(ws, vs, W, total_v)
    if n <= 30:
        node_cap = 25000
    elif val_cost <= LIMIT and val_cost < cap_cost:
        node_cap = 12000
    elif W >= 2000:
        # Wide-capacity DP is the fallback and correlated cases make the
        # search explode; waste at most ~1500 nodes before switching.
        node_cap = 1500
    else:
        node_cap = 4000
    ans = branch_and_bound(ws, vs, W, node_cap)
    if ans is not None:
        return ans
    # Fall back to the method the case's bound guarantees is fast.
    if n <= 30:
        return meet_in_middle(ws, vs, W)
    if cap_cost <= LIMIT and cap_cost <= val_cost:
        return dp_capacity(ws, vs, W, total_v)
    if val_cost <= LIMIT:
        return dp_value(ws, vs, W, total_w, total_v)
    if cap_cost <= LIMIT:
        return dp_capacity(ws, vs, W, total_v)
    return frontier(ws, vs, W)[-1][1]


def main():
    names = os.listdir("/input")
    if not names:
        return
    name = names[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    p = 1
    out = []
    for _ in range(nums[0]):
        N = nums[p]
        W = nums[p + 1]
        p += 2
        ws = nums[p:p + 2 * N:2]
        vs = nums[p + 1:p + 2 * N:2]
        p += 2 * N
        if ws and max(ws) <= W and min(vs) > 0:
            out.append(str(solve_case(ws, vs, W, sum(ws), sum(vs))))
        else:
            pairs = [(w, v) for w, v in zip(ws, vs) if w <= W and v]
            ws = [w for w, _ in pairs]
            vs = [v for _, v in pairs]
            out.append(str(solve_case(ws, vs, W, sum(ws), sum(vs))))
    os.makedirs("/output", exist_ok=True)
    out_id = name[:-3] if name.endswith(".in") else name
    with open("/output/" + out_id + ".out", "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
