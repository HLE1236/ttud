import sys, os, random

tdir = sys.argv[1]
rng = random.Random(202614)

cases = [
    "6 2 2\n3 8 4 9 1 7\n",
    "5 3 2\n-5 4 -2 6 -1\n",
    "4 2 2\n-10 -20 -30 -40\n",
    "5 5 1\n10 20 -5 30 40\n",
    "5 3 5\n10 50 20 80 30\n",
]

for n, K, D, lo, hi in [
    (20, 5, 3, -50, 100),
    (100, 20, 4, -1000, 2000),
    (500, 100, 5, -10**6, 10**6),
    (1500, 300, 7, -10**9, 10**9),
    (2000, 500, 3, -10**9, 10**9),
]:
    arr = [str(rng.randint(lo, hi)) for _ in range(n)]
    cases.append(f"{n} {K} {D}\n" + " ".join(arr) + "\n")

for idx, content in enumerate(cases, 1):
    with open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8") as f:
        f.write(content)
