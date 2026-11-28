import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202661)
cases = [
    "3\n1 2\n2 4\n3 4\n",
    "4\n100 42\n42 100\n5 42\n100 5\n",
    "2\n1 2\n1 2\n",
    "4\n1 2\n2 1\n1 2\n2 1\n",
]
for n, cmax in [(30, 10), (500, 50), (5000, 200), (50000, 1000), (200000, 5), (200000, 1000000)]:
    lines = [str(n)]
    for _ in range(n):
        hi = rng.randint(1, cmax)
        gi = rng.randint(1, cmax - 1)
        if gi >= hi:
            gi += 1
        lines.append(f"{hi} {gi}")
    cases.append("\n".join(lines) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
