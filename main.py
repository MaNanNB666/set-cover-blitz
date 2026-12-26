"""Exact minimum set cover, branch and bound over bit masks.

Input: T, then per case U M and M subsets, each given as
k followed by k element indices in [0, U).  Output: the exact
minimum number of subsets covering all U elements, or -1.
"""
import sys

sys.setrecursionlimit(100000)


def popcount(x):
    return bin(x).count("1")


def greedy(full, masks):
    """Greedy cover size, an upper bound for the search."""
    uncovered = full
    taken = 0
    while uncovered:
        best = max(masks, key=lambda m: popcount(m & uncovered))
        gain = popcount(best & uncovered)
        if gain == 0:
            return None
        uncovered &= ~best
        taken += 1
    return taken


def solve_one(universe, masks):
    full = (1 << universe) - 1
    if full == 0:
        return 0
    # Dedupe, drop empties, and drop any mask contained in another.
    uniq = sorted({m & full for m in masks if m & full}, key=popcount, reverse=True)
    kept = []
    for m in uniq:
        if not any(m | other == other for other in kept):
            kept.append(m)
    masks = kept
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    upper = greedy(full, masks)  # feasible, since union == full
    best = [upper]
    seen = {}

    def search(uncovered, depth):
        if uncovered == 0:
            if depth < best[0]:
                best[0] = depth
            return
        if depth + 1 >= best[0]:
            return
        # Lower bound: even the largest remaining gain needs this many.
        max_gain = max(popcount(m & uncovered) for m in masks)
        if max_gain == 0:
            return
        need = -(-popcount(uncovered) // max_gain)
        if depth + need >= best[0]:
            return
        if seen.get(uncovered, 10 ** 9) <= depth:
            return
        seen[uncovered] = depth
        # Branch on the uncovered element covered by fewest masks.
        pivot, options = None, None
        rest = uncovered
        while rest:
            bit = rest & -rest
            rest ^= bit
            covering = [m for m in masks if m & bit]
            if options is None or len(covering) < len(options):
                pivot, options = bit, covering
                if len(options) <= 1:
                    break
        options.sort(key=lambda m: popcount(m & uncovered), reverse=True)
        for m in options:
            search(uncovered & ~m, depth + 1)

    search(full, 0)
    return best[0]


def main():
    data = list(map(int, sys.stdin.read().split()))
    if not data:
        return
    it = iter(data)
    cases = next(it)
    out = []
    for _ in range(cases):
        universe = next(it)
        count = next(it)
        masks = []
        for _ in range(count):
            size = next(it)
            mask = 0
            for _ in range(size):
                mask |= 1 << next(it)
            masks.append(mask)
        out.append(str(solve_one(universe, masks)))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
