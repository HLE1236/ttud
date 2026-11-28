import sys, os, random

tdir = sys.argv[1]
rng = random.Random(202612)

cases = [
    "7 3 10 16\n4 3 5 2 6 4 1\n",
    "5 2 5 9\n1 2 3 4 5\n",
    "1 1 2 2\n2\n",
    "4 4 4000000000 4000000000\n1000000000 1000000000 1000000000 1000000000\n",
    "6 1 1 10\n1 2 3 4 5 6\n",
]

for n, k, maxv in [
    (50, 5, 100),
    (500, 25, 1000),
    (10000, 100, 100000),
    (200000, 1000, 10**9),
    (1000000, 500000, 10**9),
]:
    arr = [rng.randint(1, maxv) for _ in range(n)]
    # pick L, R around typical window sum
    sample_sum = sum(arr[:k])
    delta = max(10, sample_sum // 5)
    L = max(1, sample_sum - delta)
    R = sample_sum + delta
    cases.append(f"{n} {k} {L} {R}\n" + " ".join(map(str, arr)) + "\n")

for idx, content in enumerate(cases, 1):
    with open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8") as f:
        f.write(content)
