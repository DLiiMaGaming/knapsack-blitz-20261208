"""Exact 0/1 knapsack solver for a batch of cases.

Reads the batch from /input/<id>.in (stdin is closed, stdout is not read)
and writes one answer line per case to /output/<id>.out.

Per case the solver picks the cheapest exact method the case's bound
allows: all-items-fit sum, meet-in-the-middle (n <= 30), DP over
capacities (n*W small), or DP over values (n*total-value small).
"""

import os
from bisect import bisect_right

LIMIT = 2000000


def dp_capacity(ws, vs, W):
    dp = [0] * (W + 1)
    for wt, val in zip(ws, vs):
        dp[wt:] = [a if a >= b + val else b + val
                   for a, b in zip(dp[wt:], dp)]
    return dp[W]


def dp_value(ws, vs, W):
    total_v = sum(vs)
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wt, val in zip(ws, vs):
        dp[val:] = [a if a <= b + wt else b + wt
                    for a, b in zip(dp[val:], dp)]
    ok = [w <= W for w in dp]
    return len(ok) - 1 - ok[::-1].index(True)


def meet_in_middle(ws, vs, W):
    n = len(ws)
    h = n // 2

    left = [(0, 0)]
    for i in range(h):
        w = ws[i]
        v = vs[i]
        left += [(a + w, b + v) for a, b in left if a + w <= W]
    left.sort()
    pa = []
    best = -1
    for w, v in left:
        if v > best:
            pa.append((w, v))
            best = v

    right = [(0, 0)]
    for i in range(h, n):
        w = ws[i]
        v = vs[i]
        right += [(a + w, b + v) for a, b in right if a + w <= W]
    right.sort()
    pb = []
    best = -1
    for w, v in right:
        if v > best:
            pb.append((w, v))
            best = v

    bw = [w for w, _ in pb]
    bv = [v for _, v in pb]
    ans = 0
    for w, v in pa:
        j = bisect_right(bw, W - w) - 1
        if j >= 0:
            s = v + bv[j]
            if s > ans:
                ans = s
    return ans


def pareto(ws, vs, W):
    """Fallback exact solver: nondominated (weight, value) frontier."""
    frontier = [(0, 0)]
    for w, v in zip(ws, vs):
        cand = [(a + w, b + v) for a, b in frontier if a + w <= W]
        merged = sorted(frontier + cand)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                pruned.append((a, b))
                best = b
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def solve_case(ws, vs, W, tw, tv):
    n = len(ws)
    if n == 0:
        return 0
    if tw <= W:
        return tv
    cap_cost = n * W
    val_cost = n * tv
    method = None
    cost = None
    if cap_cost <= LIMIT:
        method = 0
        cost = cap_cost
    if val_cost <= LIMIT and (cost is None or val_cost < cost):
        method = 1
        cost = val_cost
    if n <= 30:
        mitm_cost = 1 << (n // 2 + 3)
        if cost is None or mitm_cost < cost:
            method = 2
            cost = mitm_cost
    if method == 0:
        return dp_capacity(ws, vs, W)
    if method == 1:
        return dp_value(ws, vs, W)
    if method == 2:
        return meet_in_middle(ws, vs, W)
    return pareto(ws, vs, W)


def main():
    names = os.listdir("/input")
    if not names:
        return
    name = names[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    p = 0
    T = nums[0]
    p = 1
    out = []
    for _ in range(T):
        N = nums[p]
        W = nums[p + 1]
        p += 2
        ws = []
        vs = []
        tw = 0
        tv = 0
        for _ in range(N):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v:
                ws.append(w)
                vs.append(v)
                tw += w
                tv += v
        out.append(str(solve_case(ws, vs, W, tw, tv)))
    os.makedirs("/output", exist_ok=True)
    out_id = name[:-3] if name.endswith(".in") else name
    with open("/output/" + out_id + ".out", "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
