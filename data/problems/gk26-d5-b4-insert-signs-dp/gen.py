import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202654)
cases = [
    "6 12\n3 2 7 5 2 3\n",
    "3 0\n0 0 0\n",
    "2 -5\n-2 3\n",
    "5 100\n1 2 3 4 5\n",
]
for n, lim in [(15, 50), (25, 200), (35, 500), (45, 800), (50, 1000), (50, 50)]:
    arr = [rng.randint(-lim, lim) for _ in range(n)]
    # Pick B reachable by a random sign assignment
    B = arr[0] + sum(x if rng.random() < 0.5 else -x for x in arr[1:])
    cases.append(f"{n} {B}\n" + " ".join(map(str, arr)) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
