import os, zlib, base64
NB = []
for i in range(16):
    r, c = divmod(i, 4); n = []
    if r > 0: n.append(i - 4)
    if r < 3: n.append(i + 4)
    if c > 0: n.append(i - 1)
    if c < 3: n.append(i + 1)
    NB.append(tuple(n))
MD = [None] + [[abs(p // 4 - (t - 1) // 4) + abs(p % 4 - (t - 1) % 4) for p in range(16)] for t in range(1, 16)]
GROUPS = [(1,2,3,4,8),(5,6,7,9,10),(11,12,13,14,15),
          (1,2,3,5,6),(4,7,8,11,12),(9,10,13,14,15),
          (1,2,5,6,9),(3,4,7,8,12),(10,11,13,14,15)]
_here = os.path.dirname(os.path.abspath(__file__))
_raw = zlib.decompress(base64.b85decode(open(os.path.join(_here, "table.txt"), "rb").read()))
T = [_raw[i << 20:(i + 1) << 20] for i in range(9)]
GT = [[] for _ in range(16)]
for gi, g in enumerate(GROUPS):
    for i, t in enumerate(g):
        GT[t].append((gi, 4 * i))
def solve(board):
    pos = [0] * 16
    for i, t in enumerate(board):
        pos[t] = i
    blank = pos[0]
    codes = []
    for g in GROUPS:
        code = 0
        for i, t in enumerate(g):
            code |= pos[t] << (4 * i)
        codes.append(code)
    man = sum(MD[t][pos[t]] for t in range(1, 16))
    T0,T1,T2,T3,T4,T5,T6,T7,T8 = T
    def heur(c, m):
        a = T0[c[0]] + T1[c[1]] + T2[c[2]]
        b = T3[c[3]] + T4[c[4]] + T5[c[5]]
        d = T6[c[6]] + T7[c[7]] + T8[c[8]]
        return m + (a if a >= b and a >= d else (b if b >= d else d))
    h0 = heur(codes, man)
    if h0 == 0:
        return 0
    state0 = 0
    for i, t in enumerate(board):
        state0 |= t << (4 * i)
    def dfs(blank, prev, g, bound, h, state, tt, man):
        if h == 0:
            return -1
        best = 999; moves = []; ng = g + 1
        for nb in NB[blank]:
            if nb == prev:
                continue
            t = board[nb]
            ns = (state & ~(15 << (4 * nb)) & ~(15 << (4 * blank))) | (t << (4 * blank))
            if tt.get(ns, 999) <= ng:
                continue
            nc = codes[:]
            for gi, sh in GT[t]:
                nc[gi] = (nc[gi] & ~(15 << sh)) | (blank << sh)
            nman = man + MD[t][blank] - MD[t][nb]
            nh = heur(nc, nman); f = ng + nh
            if f > bound:
                if f < best:
                    best = f
                continue
            tt[ns] = ng
            moves.append((nh, nb, t, nc, ns, nman))
        moves.sort()
        for nh, nb, t, nc, ns, nman in moves:
            oc = codes[:]; codes[:] = nc
            board[blank] = t; board[nb] = 0
            r = dfs(nb, blank, ng, bound, nh, ns, tt, nman)
            board[nb] = t; board[blank] = 0; codes[:] = oc
            if r == -1:
                return -1
            if r < best:
                best = r
        return best
    bound = h0
    while True:
        r = dfs(blank, -1, 0, bound, h0, state0, {state0: 0}, man)
        if r == -1:
            return bound
        bound = r
def main():
    name = os.listdir("/input")[0]
    nums = [int(x) for x in open(os.path.join("/input", name)).read().split()]
    ans = [str(solve(nums[i:i + 16])) for i in range(0, len(nums), 16)]
    out = os.path.join("/output", name[:-3] + ".out" if name.endswith(".in") else name + ".out")
    open(out, "w").write("\n".join(ans) + "\n")
main()
