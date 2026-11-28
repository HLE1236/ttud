import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202621)
cases = [
    "6 4\n3 6 1 5 8 2\n",
    "5 2\n1 4 5 5 7\n",
    "1 0\n42\n",
    "5 0\n1 2 3 4 5\n",
    "6 10\n1 3 6 10 15 21\n",
]
for n, D, maxv in [(50, 10, 100), (1000, 50, 1000), (20000, 500, 100000), (200000, 10**7, 10**9), (1000000, 10**8, 10**9)]:
    arr = []
    cur = rng.randint(0, maxv // 2)
    for _ in range(n):
        if rng.random() < 0.7:
            cur = min(maxv, cur + rng.randint(1, max(1, D)))
        else:
            cur = rng.randint(0, maxv)
        arr.append(str(cur))
    cases.append(f"{n} {D}\n" + " ".join(arr) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
