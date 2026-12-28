import os
import sys


def solve_instance(u, subsets):
    full = (1 << u) - 1
    union = 0
    for s in subsets:
        union |= s
    if union != full:
        return -1
    if full in subsets:
        return 1
    uniq = sorted({s for s in subsets if s}, key=lambda x: -x.bit_count())
    sets = []
    for s in uniq:
        if not any(s & ~t == 0 for t in sets):
            sets.append(s)
    sets = [s & full for s in sets if s != full]
    if not sets:
        return 1
    # component decomposition: solve disjoint set-families independently
    n0 = len(sets)
    cid = [-1] * n0
    ncomps = 0
    for i in range(n0):
        if cid[i] >= 0:
            continue
        cid[i] = ncomps
        stack = [i]
        while stack:
            x = stack.pop()
            for j in range(n0):
                if cid[j] < 0 and sets[j] & sets[x]:
                    cid[j] = ncomps
                    stack.append(j)
        ncomps += 1
    if ncomps > 1:
        total = 0
        for c in range(ncomps):
            celem = 0
            csets = []
            for i in range(n0):
                if cid[i] == c:
                    celem |= sets[i]
                    csets.append(sets[i])
            r = _solve_core(celem, csets)
            if r < 0:
                return -1
            total += r
        return total
    return _solve_core(full, sets)


def _solve_core(full, sets):
    if full in sets:
        return 1
    # forced sets: element covered by only one remaining set forces that set
    unc = full
    cur = sets
    n_forced = 0
    while True:
        cur = [s & unc for s in cur if s & unc]
        counts = {}
        for s in cur:
            m2 = s
            while m2:
                b = m2 & -m2
                counts[b] = counts.get(b, 0) + 1
                m2 ^= b
        if not counts:
            return -1
        fb = None
        for b, c in counts.items():
            if c == 1:
                fb = b
                break
        if fb is None:
            break
        for s in cur:
            if s & fb:
                unc &= ~s
                n_forced += 1
                break
        if unc == 0:
            return n_forced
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

    elem = {}
    for i, s in enumerate(sets):
        m2 = s
        while m2:
            b = m2 & -m2
            elem.setdefault(b, []).append(i)
            m2 ^= b
    for b in elem:
        elem[b] = tuple(elem[b])

    # greedy upper bound
    g = 0
    rem = unc
    while rem:
        best = 0
        bi = -1
        for i in range(n):
            c = (sets[i] & rem).bit_count()
            if c > best:
                best = c
                bi = i
        rem &= ~sets[bi]
        g += 1

    # packing lower bound on unc
    lb0 = 0
    pm = unc
    while pm:
        b = pm & -pm
        lb0 += 1
        blk = 0
        for i in elem[b]:
            blk |= sets[i]
        blk &= unc
        pm &= ~blk
    lb0 = max(lb0, (unc.bit_count() + max(s.bit_count() for s in sets) - 1)
              // max(s.bit_count() for s in sets))

<<<<<<< HEAD
    def dfs(rem,k,sets=sets,elem_lists=elem_lists,deg=deg,known_fail=known_fail,known_ok=known_ok,n=n):
        if rem==0: return True
        if k==0: return False
        f=known_fail.get(rem)
        if f is not None and f>=k: return False
        o=known_ok.get(rem)
        if o is not None and o<=k: return True
        pc=rem.bit_count()
        mx=0
        for i in range(n):
            c=(sets[i]&rem).bit_count()
            if c>mx: mx=c
        if mx==0:
            known_fail[rem]=k if f is None else max(f,k); return False
        if mx>=pc:
            known_ok[rem]=1 if o is None else min(o,1); return True
        if k==1:
            known_fail[rem]=1 if f is None else max(f,1); return False
        # ceil LB
        L=(pc+mx-1)//mx
        if L>k:
            known_fail[rem]=k if f is None else max(f,k); return False
        bb=0; bl=1<<30; m2=rem
=======
    memo = {}
    sol = {}

    def dfs(rem, k, sets=sets, elem=elem, n=n, memo=memo, sol=sol):
        if rem == 0:
            return True
        if k == 0:
            return False
        prev = memo.get(rem)
        if prev is not None and prev >= k:
            return False
        p = sol.get(rem)
        if p is not None and p <= k:
            return True
        pc = rem.bit_count()
        lb = 0
        pm = rem
        while pm:
            b = pm & -pm
            lb += 1
            blk = 0
            for i in elem[b]:
                blk |= sets[i]
            blk &= rem
            pm &= ~blk
        if lb > k:
            memo[rem] = k if prev is None else max(prev, k)
            return False
        if k <= n:
            cs = []
            for i in range(n):
                cs.append((sets[i] & rem).bit_count())
            cs.sort(reverse=True)
            mx = cs[0]
            if mx >= pc:
                sol[rem] = 1 if p is None else min(p, 1)
                return True
            if sum(cs[:k]) < pc:
                memo[rem] = k if prev is None else max(prev, k)
                return False
        else:
            mx = 0
            for i in range(n):
                c = (sets[i] & rem).bit_count()
                if c > mx:
                    mx = c
            if mx >= pc:
                sol[rem] = 1 if p is None else min(p, 1)
                return True
        bb = 0
        bl = 1 << 30
        m2 = rem
>>>>>>> 20eed83 (perf: ascending IDA* + packing/topk bounds, budget prune, component split (2x faster on public batches))
        while m2:
            b = m2 & -m2
            l = len(elem[b])
            if l < bl:
                bl = l
                bb = b
                if l <= 1:
                    break
            m2 ^= b
        covs = []
        budget = (k - 1) * mx
        for i in elem[bb]:
            c = sets[i] & rem
            left = pc - c.bit_count()
            if left and left > budget:
                continue
            skip = False
            for c2 in covs:
                if c & ~c2 == 0:
                    skip = True
                    break
            if not skip:
                covs.append(c)
        covs.sort(key=lambda c: -c.bit_count())
        for c in covs:
            if dfs(rem & ~c, k - 1):
                sol[rem] = k
                return True
        memo[rem] = k if prev is None else max(prev, k)
        return False

    sys.setrecursionlimit(100000)
    for target in range(lb0, g + 1):
        if dfs(unc, target):
            return n_forced + target
    return n_forced + g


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
