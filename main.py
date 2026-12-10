#!/usr/bin/env python3
"""Exact 0/1 knapsack solver for the make.fun Knapsack Blitz bounty.
Python 3.13, standard library only.

I/O: grader file mode reads the single case batch from /input/<id>.in and
writes answers to /output/<id>.out. Falls back to stdin/stdout when no
/input file exists (handy for local testing).
Env overrides (testing only): KNAPSACK_INPUT_DIR, KNAPSACK_OUTPUT_DIR.

Per case the solver picks the cheapest exact method:
  - all items fit -> sum of values (O(n))
  - n*W <= 2e6 -> DP over capacity (slice + comprehension inner step)
  - n*total_value <= 2e6 -> DP over value (min weight per value)
  - n <= 30 -> meet in the middle with Pareto pruning
  - otherwise -> the cheaper of the two dense DPs (outside the stated
    guarantee, still exact)
"""
import bisect
import os
import sys


def dp_capacity(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        # dp[c] = max(dp[c], dp[c-w] + v) for c in [w, W]
        # (slices are built from the pre-item dp, so each item is used once)
        shifted = [x + v for x in dp[:W + 1 - w]]
        tail = dp[w:]
        dp[w:] = [a if a > b else b for a, b in zip(tail, shifted)]
    return dp[W]


def dp_value(items, W, total_v):
    INF = 10 ** 30
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        shifted = [x + w for x in dp[:total_v + 1 - v]]
        tail = dp[v:]
        dp[v:] = [a if a < b else b for a, b in zip(tail, shifted)]
    for x in range(total_v, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _enum_pareto(part, W):
    res = [(0, 0)]
    for w, v in part:
        res += [(w0 + w, v0 + v) for (w0, v0) in res if w0 + w <= W]
    res.sort()
    pruned = []
    best = -1
    for w0, v0 in res:
        if v0 > best:
            pruned.append((w0, v0))
            best = v0
    return pruned


def mitm(items, W):
    half = len(items) // 2
    left = _enum_pareto(items[:half], W)
    right = _enum_pareto(items[half:], W)
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    ans = 0
    for w0, v0 in left:
        i = bisect.bisect_right(rw, W - w0) - 1
        if i >= 0:
            tot = v0 + rv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_one(n, W, items):
    usable = [(w, v) for (w, v) in items if w <= W and v > 0]
    if not usable or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    c_cap = n * W
    c_val = n * total_v
    options = []
    if c_cap <= 2_000_000:
        options.append((c_cap, 0))
    if c_val <= 2_000_000:
        options.append((c_val, 1))
    if n <= 30:
        options.append((1 << (n // 2 + 1), 2))
    if not options:
        # Outside the stated guarantee: still exact, pick the cheaper DP.
        if c_cap <= c_val:
            return dp_capacity(usable, W)
        return dp_value(usable, W, total_v)
    options.sort()
    kind = options[0][1]
    if kind == 0:
        return dp_capacity(usable, W)
    if kind == 1:
        return dp_value(usable, W, total_v)
    return mitm(usable, W)


def main():
    in_dir = os.environ.get('KNAPSACK_INPUT_DIR', '/input')
    out_dir = os.environ.get('KNAPSACK_OUTPUT_DIR', '/output')
    data = None
    out_path = None
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
        if names:
            in_path = os.path.join(in_dir, names[0])
            with open(in_path, 'rb') as f:
                data = f.read()
            base = os.path.splitext(names[0])[0]
            out_path = os.path.join(out_dir, base + '.out')
    if data is None:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    t = nums[0]
    idx = 1
    out_lines = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        out_lines.append(str(solve_one(n, W, items)))
    text = '\n'.join(out_lines) + ('\n' if out_lines else '')
    if out_path:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == '__main__':
    main()
