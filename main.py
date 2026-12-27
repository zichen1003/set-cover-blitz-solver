"""Exact minimum set cover, solved as fast as possible.

Per instance:
  * subsets are bitmasks; duplicates, empty and dominated subsets go;
  * essential subsets (sole cover of some element) are forced, repeatedly;
  * elements are renumbered rarest-first, so the branching element is
    the lowest set bit of the uncovered mask;
  * a lower bound from the largest subset sizes and from a greedy
    packing (elements no two of which share a subset), a greedy upper
    bound, then a depth-first decision search "cover in k subsets?"
    for k = lower bound, lower bound + 1, ...  The search branches on
    the rarest uncovered element, tries its subsets by decreasing gain
    (skipping gain-dominated ones), prunes by size and packing bounds,
    and memoises failed uncovered masks.
"""
import os
import sys
from bisect import bisect_left


def _undominated(masks):
    """Drop subsets that are contained in another subset."""
    masks.sort(key=int.bit_count, reverse=True)
    keep = []
    for m in masks:
        for k in keep:
            if m | k == k:
                break
        else:
            keep.append(m)
    return keep


def solve_instance(U, masks):
    full = (1 << U) - 1
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if full in masks:
        return 1
    masks = _undominated(masks)

    # Force essential subsets until none remain.
    answer = 0
    uncovered = full
    while True:
        cnt = [0] * U
        owner = [-1] * U
        for i, m in enumerate(masks):
            mm = m & uncovered
            while mm:
                b = mm & -mm
                e = b.bit_length() - 1
                cnt[e] += 1
                owner[e] = i
                mm ^= b
        forced = {owner[e] for e in range(U)
                  if uncovered >> e & 1 and cnt[e] == 1}
        if not forced:
            break
        for i in forced:
            uncovered &= ~masks[i]
            answer += 1
        if not uncovered:
            return answer
        masks = _undominated(list(
            {m & uncovered for i, m in enumerate(masks)
             if i not in forced} - {0}))
    if not uncovered:
        return answer

    # Renumber uncovered elements rarest-first (bit 0 = rarest).
    deg = [0] * U
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            deg[b.bit_length() - 1] += 1
            mm ^= b
    elems = sorted((e for e in range(U) if uncovered >> e & 1),
                   key=lambda e: deg[e])
    newbit = {e: 1 << i for i, e in enumerate(elems)}
    renumbered = []
    for m in masks:
        nm = 0
        mm = m
        while mm:
            b = mm & -mm
            nm |= newbit[b.bit_length() - 1]
            mm ^= b
        renumbered.append(nm)
    masks = renumbered
    n = len(elems)
    uncovered = (1 << n) - 1
    masks.sort(key=int.bit_count, reverse=True)

    # pref[k] = total size of the k largest subsets.
    pref = [0]
    for m in masks:
        pref.append(pref[-1] + m.bit_count())
    lb = bisect_left(pref, n)

    elem_sets = [[] for _ in range(n)]
    conflict = [0] * n  # elements sharing a subset with e
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            e = b.bit_length() - 1
            elem_sets[e].append(m)
            conflict[e] |= m
            mm ^= b

    def packing(rem, cap):
        """Greedy packing bound, rarest elements first."""
        cnt = 0
        while rem:
            e = (rem & -rem).bit_length() - 1
            cnt += 1
            if cnt > cap:
                return cnt
            rem &= ~conflict[e]
        return cnt

    lb = max(lb, packing(uncovered, n))
    # Second packing order (smallest conflict first), consulted only
    # when the first packing is exactly tight: it often finds one more
    # packed element and prunes the node.
    pack2_order = [(1 << e, conflict[e]) for e in
                   sorted(range(n), key=lambda e: conflict[e].bit_count())]

    def packing2(rem, cap):
        cnt = 0
        for bit, conf in pack2_order:
            if rem & bit:
                cnt += 1
                if cnt > cap:
                    return cnt
                rem &= ~conf
                if not rem:
                    break
        return cnt

    # Greedy upper bound.
    rem = uncovered
    ub = 0
    while rem:
        best = max(masks, key=lambda m: (m & rem).bit_count())
        rem &= ~best
        ub += 1
    if lb >= ub:
        return answer + ub

    failed = {}

    def dfs(rem, k):
        if not rem:
            return True
        if k == 0 or rem.bit_count() > pref[k]:
            return False
        if failed.get(rem, -1) >= k:
            return False
        packed = packing(rem, k)
        if packed > k or (packed == k and packing2(rem, k) > k):
            failed[rem] = k
            return False
        e = (rem & -rem).bit_length() - 1
        scored = [(-(m & rem).bit_count(), i, m)
                  for i, m in enumerate(elem_sets[e])]
        scored.sort()
        kept = []
        for _, _, m in scored:
            gain = m & rem
            for other in kept:
                if gain | other == other:
                    break
            else:
                kept.append(gain)
                if dfs(rem & ~gain, k - 1):
                    return True
        if failed.get(rem, -1) < k:
            failed[rem] = k
        return False

    for k in range(lb, ub):
        if dfs(uncovered, k):
            return answer + k
    return answer + ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out = []
    for _ in range(nums[0]):
        U, M = nums[pos], nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(M):
            k = nums[pos]
            pos += 1
            m = 0
            for j in range(pos, pos + k):
                m |= 1 << nums[j]
            pos += k
            masks.append(m)
        out.append(str(solve_instance(U, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        result = solve(data)
        stem = name[:-3] if name.endswith(".in") else name
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", stem + ".out"), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
