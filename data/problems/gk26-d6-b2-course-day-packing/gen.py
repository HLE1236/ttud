import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202662)
cases = [
    "5 6\n4 3 2 3 2\n",
    "6 10\n5 5 5 5 5 5\n",
    "6 10\n4 4 3 3 3 3\n", # anti-greedy FFD case! 4+3+3=10 x 2 bins!
    "1 5\n5\n",
    "8 12\n5 5 4 4 4 3 3 8\n",
]
for n, C in [(10, 8), (12, 10), (14, 15), (15, 18), (16, 20)]:
    arr = [rng.randint(1, C - 1) for _ in range(n)]
    cases.append(f"{n} {C}\n" + " ".join(map(str, arr)) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
