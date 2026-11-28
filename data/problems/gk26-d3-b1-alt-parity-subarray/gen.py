import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202631)
cases = [
    "10\n1 2 3 4 5 9 8 5 8 10\n",
    "4\n2 4 6 8\n",
    "2\n7 9\n",
    "2\n7 8\n",
    "7\n1 3 2 5 4 7 6\n",
]
for n in [50, 1000, 20000, 200000, 1000000]:
    arr = [str(rng.randint(1, 10**9)) for _ in range(n)]
    cases.append(f"{n}\n" + " ".join(arr) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
