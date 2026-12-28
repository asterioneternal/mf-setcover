import os
import sys


def solve_instance(u, subsets):
    full=(1<<u)-1
    union=0
    for s in subsets: union|=s
    if union!=full: return -1
    if full in subsets: return 1
    uniq=sorted({s for s in subsets if s}, key=lambda x:-x.bit_count())
    sets=[]
    for s in uniq:
        if not any(s&~t==0 for t in sets): sets.append(s)
    sets=[s for s in sets if s!=full]
    if not sets: return 1
    unc=full; n_forced=0; cur=sets
    while True:
        cur=[s&unc for s in cur if s&unc]
        counts={}
        for s in cur:
            m2=s
            while m2:
                b=m2&-m2; counts[b]=counts.get(b,0)+1; m2^=b
        if not counts: return -1
        fb=None
        for b,c in counts.items():
            if c==1: fb=b; break
        if fb is None: break
        for s in cur:
            if s&fb:
                unc&=~s; n_forced+=1; break
        if unc==0: return n_forced
    red=sorted({s&unc for s in cur if s&unc}, key=lambda x:-x.bit_count())
    keep=[]
    for s in red:
        if not any(s&~t==0 for t in keep): keep.append(s)
    sets=keep; n=len(sets)
    if n==0: return -1
    if unc in sets: return n_forced+1

    elem_lists={}
    for i,s in enumerate(sets):
        m2=s
        while m2:
            b=m2&-m2; elem_lists.setdefault(b,[]).append(i); m2^=b
    elem_lists={b:tuple(v) for b,v in elem_lists.items()}
    deg={}
    for b,lst in elem_lists.items(): deg[b]=len(lst)
    setsets=set(sets)

    g=0; rem=unc
    while rem:
        best=0; bi=-1
        for i in range(n):
            c=(sets[i]&rem).bit_count()
            if c>best: best=c; bi=i
        rem&=~sets[bi]; g+=1

    known_fail={}; known_ok={}
    sys.setrecursionlimit(100000)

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
        # packing LB: elements with pairwise-disjoint candidate families
        lb=0; pm=rem
        while pm:
            b2=pm&-pm; lb+=1; blk=0
            for i2 in elem_lists[b2]: blk|=sets[i2]
            blk&=rem
            pm&=~blk
        if lb>k:
            known_fail[rem]=k if f is None else max(f,k); return False
        # top-k coverage sum must reach pc
        if k<=n:
            cs=[]
            for i in range(n):
                cs.append((sets[i]&rem).bit_count())
            cs.sort(reverse=True)
            if sum(cs[:k])<pc:
                known_fail[rem]=k if f is None else max(f,k); return False
        bb=0; bl=1<<30; m2=rem
        while m2:
            b=m2&-m2; l=deg[b]
            if l<bl: bl=l; bb=b
            if l<=1: break
            m2^=b
        cands=elem_lists[bb]
        budget=(k-1)*mx
        covs=[]
        for i in cands:
            c=sets[i]&rem
            left=pc-c.bit_count()
            if left and left>budget: continue
            covs.append(c)
        covs.sort(key=lambda c:-c.bit_count())
        for c in covs:
            if dfs(rem&~c,k-1):
                known_ok[rem]=k if o is None else min(o,k); return True
        known_fail[rem]=k if f is None else max(f,k)
        return False

    # quick lb0 via ceil on unc
    pc0=unc.bit_count(); mx0=0
    for i in range(n):
        c=sets[i].bit_count()
        if c>mx0: mx0=c
    lb0=(pc0+mx0-1)//mx0
    opt=None
    for k in range(g,max(lb0,1)-1,-1):
        if dfs(unc,k): opt=k
    return n_forced+(opt if opt is not None else -1)



def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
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
