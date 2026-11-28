import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202651)
cases = [
    "6 20 50\n5 8 12 15 7 10\n4\n1 3\n2 5\n1 6\n5 6\n",
    "3 10 10\n5 5 5\n3\n1 1\n1 2\n1 3\n",
]
for n, m, maxv in [(20, 30, 50), (200, 500, 1000), (2000, 5000, 10000), (20000, 50000, 10**6), (100000, 200000, 10**9), (150000, 300000, 10**9), (200000, 400000, 10**9), (200000, 500000, 10**9)]:
    d = [rng.randint(1, maxv) for _ in range(n)]
    tot = sum(d)
    L = max(1, tot // 6)
    H = max(L, tot // 2)
    qs = []
    for _ in range(m):
        u = rng.randint(1, n)
        v = rng.randint(u, n)
        qs.append(f"{u} {v}")
    cases.append(f"{n} {L} {H}\n" + " ".join(map(str, d)) + f"\n{m}\n" + "\n".join(qs) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
