import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202652)
cases = [
    "3\n101\n010\n110\n3\n10\n101\n111\n",
    "1\n0\n2\n0\n1\n",
    "4\n0000\n0000\n0000\n0000\n3\n0\n00\n000\n",
]
for n, m in [(10, 50), (25, 500), (50, 5000), (70, 20000), (85, 50000), (100, 80000), (100, 100000)]:
    grid = ["".join(rng.choice("01") for _ in range(n)) for _ in range(n)]
    words = []
    for _ in range(m):
        if rng.random() < 0.35:
            r = rng.randint(0, n - 1)
            c1 = rng.randint(0, n - 1)
            ln = rng.randint(1, min(50, n - c1))
            words.append(grid[r][c1:c1 + ln])
        else:
            ln = rng.randint(1, 50)
            words.append("".join(rng.choice("01") for _ in range(ln)))
    cases.append(f"{n}\n" + "\n".join(grid) + f"\n{m}\n" + "\n".join(words) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
