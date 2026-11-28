import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202653)
cases = [
    "3 3 15\n1 3 1\n2 5 3\n4 2 1\n",
    "2 2 3\n2 2\n2 2\n",
    "2 3 100\n1 2 3\n4 5 6\n",
]
specs = [(4, 4), (5, 5), (6, 6), (7, 7), (8, 8), (9, 9), (10, 10)]
for m, n in specs:
    g = [[rng.randint(5, 50) for _ in range(n)] for _ in range(m)]
    # Compute min path sum so E allows a reasonable number of paths (~10..500)
    dp = [[0]*n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            if i == 0 and j == 0:
                dp[i][j] = g[i][j]
            elif i == 0:
                dp[i][j] = dp[i][j-1] + g[i][j]
            elif j == 0:
                dp[i][j] = dp[i-1][j] + g[i][j]
            else:
                dp[i][j] = min(dp[i-1][j], dp[i][j-1]) + g[i][j]
    E = dp[m-1][n-1] + rng.randint(15, 45)
    rows = [" ".join(map(str, row)) for row in g]
    cases.append(f"{m} {n} {E}\n" + "\n".join(rows) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
