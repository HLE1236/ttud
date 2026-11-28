import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202641)
cases = [
    "6 50 150\n30 60 120 180 40 200\n",
    "5 10 20\n10 15 20 12 18\n",
    "1 5 10\n0\n",
    "4 100 200\n0 99 201 1000000000\n",
    "6 1 2\n0 1 2 3 1 0\n",
]
for n, A, B, hi in [(50, 20, 80, 100), (1000, 300, 700, 1000), (20000, 10000, 50000, 80000), (200000, 10**8, 5*10**8, 10**9), (500000, 2*10**8, 8*10**8, 10**9)]:
    arr = [str(rng.randint(0, hi)) for _ in range(n)]
    cases.append(f"{n} {A} {B}\n" + " ".join(arr) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
