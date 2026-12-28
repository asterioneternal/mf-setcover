import os
import sys


def packing_groups(sets, rem, elem_lists):
    """Greedy disjoint packing: elements whose candidate-set families are disjoint.

    Returns list of groups; each group is (bit, blk) where blk is the union of
    elements covered by all sets containing bit. Valid lower bound: len(groups),
    and in a cover of exactly len(groups) sets, each group must be fully covered
    by one distinct set.
    """
    groups = []
    m = rem
    while m:
        b = m & -m
        blk = 0
        for i in elem_lists[b]:
            blk |= sets[i]
        blk &= rem
        groups.append((b, blk))
        m &= ~blk
    return groups


def solve_core(full, sets):
    """sets: list of masks, subsets of full, nonempty, all needed.
    Returns minimum cover size of full, or -1."""
    # union check done by caller
    if full in sets:
        return 1

    # forced sets: element covered by only one set forces that set
    n_forced = 0
    unc = full
    cur = sets
    while True:
        cur2 = []
        for s in cur:
            s2 = s & unc
            if s2:
                cur2.append(s2)
        cur = cur2
        if not cur:
            return -1
        counts = {}
        for s in cur:
            m = s
            while m:
                b = m & -m
                counts[b] = counts.get(b, 0) + 1
                m ^= b
        forced_bit = None
        for b, c in counts.items():
            if c == 1:
                forced_bit = b
                break
        if forced_bit is None:
            break
        for s in cur:
            if s & forced_bit:
                unc &= ~s
                n_forced += 1
                break
        if unc == 0:
            return n_forced
    # dedupe + keep maximal
    red = sorted({s & unc for s in cur}, key=lambda x: -x.bit_count())
    keep = []
    for s in red:
        if not any(s & ~t == 0 for t in keep):
            keep.append(s)
    sets = keep
    n = len(sets)
    if n == 0:
        return -1
    if unc in sets:
        return n_forced + 1

    # component decomposition: split by set-overlap connectivity
    comps = []
    comp_id = [-1] * n
    for i in range(n):
        if comp_id[i] >= 0:
            continue
        stack = [i]
        comp_id[i] = len(comps)
        members = [i]
        while stack:
            x = stack.pop()
            for j in range(n):
                if comp_id[j] < 0 and sets[j] & sets[x]:
                    comp_id[j] = comp_id[i]
                    members.append(j)
                    stack.append(j)
        comps.append(members)

    if len(comps) == 1:
        return n_forced + _search(full, unc, sets)
    total = 0
    for members in comps:
        celem = 0
        csets = []
        for i in members:
            celem |= sets[i]
            csets.append(sets[i])
        r = solve_core(celem, csets)
        if r < 0:
            return -1
        total += r
    return n_forced + total


def _search(full, unc, sets):
    n = len(sets)
    elem_lists = {}
    for i, s in enumerate(sets):
        m = s
        while m:
            b = m & -m
            elem_lists.setdefault(b, []).append(i)
            m ^= b
    for b in elem_lists:
        elem_lists[b] = tuple(elem_lists[b])
    for b in range(40):
        if (1 << b) & unc and (1 << b) not in elem_lists:
            return -1

    sizes = [s.bit_count() for s in sets]

    # greedy upper bound
    g = 0
    rem = unc
    while rem:
        best = 0
        best_i = -1
        for i in range(n):
            c = (sets[i] & rem).bit_count()
            if c > best:
                best = c
                best_i = i
        rem &= ~sets[best_i]
        g += 1

    sys.setrecursionlimit(100000)
    memo = {}

    def dfs(rem, k):
        if rem == 0:
            return True
        if k == 0:
            return False
        prev = memo.get(rem)
        if prev is not None and prev >= k:
            return False
        # packing groups
        groups = []
        m = rem
        while m:
            b = m & -m
            blk = 0
            for i in elem_lists[b]:
                blk |= sets[i]
            blk &= rem
            groups.append((b, blk))
            m &= ~blk
        g = len(groups)
        if g > k:
            memo[rem] = k if prev is None else max(prev, k)
            return False
        if g == k:
            # critical: each group must be fully covered by one distinct set
            # choose group with fewest fully-covering sets
            bg = None
            bcovs = None
            for b, blk in groups:
                covs = []
                for i in elem_lists[b]:
                    if sets[i] & rem == blk and blk & ~sets[i] == 0:
                        c = sets[i] & rem
                        dup = False
                        for c2 in covs:
                            if c & ~c2 == 0:
                                dup = True
                                break
                        if not dup:
                            covs.append(c)
                if not covs:
                    memo[rem] = k if prev is None else max(prev, k)
                    return False
                if bcovs is None or len(covs) < len(bcovs):
                    bg = b
                    bcovs = covs
            for c in bcovs:
                if dfs(rem & ~c, k - 1):
                    return True
            memo[rem] = k if prev is None else max(prev, k)
            return False
        # normal branch: min-degree element
        best_b = 0
        best_len = 1000
        m = rem
        while m:
            b = m & -m
            l = len(elem_lists[b])
            if l < best_len:
                best_len = l
                best_b = b
                if l <= 1:
                    break
            m ^= b
        cands = elem_lists[best_b]
        covs = []
        for i in cands:
            c = sets[i] & rem
            skip = False
            for c2 in covs:
                if c & ~c2 == 0:
                    skip = True
                    break
            if not skip:
                covs.append(c)
        # try larger coverage first (heuristic)
        covs.sort(key=lambda c: -c.bit_count())
        for c in covs:
            if dfs(rem & ~c, k - 1):
                return True
        memo[rem] = k if prev is None else max(prev, k)
        return False

    # lower bound from packing
    lb_groups = []
    m = unc
    while m:
        b = m & -m
        blk = 0
        for i in elem_lists[b]:
            blk |= sets[i]
        blk &= unc
        lb_groups.append((b, blk))
        m &= ~blk
    lb = len(lb_groups)

    for target in range(lb, g + 1):
        if dfs(unc, target):
            return target
    return g


def solve_instance(u, subsets):
    full = (1 << u) - 1
    union = 0
    for s in subsets:
        union |= s
    if union != full:
        return -1
    if full in subsets:
        return 1
    # keep only maximal, unique, non-empty subsets
    uniq = sorted({s & full for s in subsets if s}, key=lambda x: -x.bit_count())
    sets = []
    for s in uniq:
        dominated = False
        for t in sets:
            if s & ~t == 0:
                dominated = True
                break
        if not dominated:
            sets.append(s)
    if not sets:
        return 1
    return solve_core(full, sets)


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(indir):
        indir = "/input"
    if not os.path.isdir(outdir):
        os.makedirs(outdir, exist_ok=True)
    names = [f for f in os.listdir(indir) if f.endswith(".in")]
    if not names:
        names = os.listdir(indir)
    name = names[0]
    with open(os.path.join(indir, name), "r") as f:
        data = f.read().split("\n")
    idx = 0
    t = int(data[idx])
    idx += 1
    out = []
    for _ in range(t):
        um = data[idx].split()
        idx += 1
        u = int(um[0])
        m = int(um[1])
        subsets = []
        for _ in range(m):
            parts = data[idx].split()
            idx += 1
            mask = 0
            for x in parts[1:]:
                mask |= 1 << int(x)
            subsets.append(mask)
        out.append(str(solve_instance(u, subsets)))
    outname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(outdir, outname), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
