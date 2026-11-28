import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202643)
cases = [
    "4 12\n0 0\n0 3\n3 3\n3 0\n",
    "5 222\n41 67\n34 0\n69 24\n78 58\n62 64\n",
    "3 5\n0 0\n5 5\n10 10\n",
    "4 20\n0 0\n0 3\n3 3\n3 0\n",
]
specs = [(6, 100), (7, 200), (8, 500), (9, 800), (10, 1000), (11, 1000)]
for n, box in specs:
    pts = [(rng.randint(0, box), rng.randint(0, box)) for _ in range(n)]
    # Estimate a tour length and set L slightly above a short greedy tour
    cur = 0
    rem = set(range(1, n))
    tour_len = 0
    while rem:
        nxt = min(rem, key=lambda v: abs(pts[cur][0]-pts[v][0]) + abs(pts[cur][1]-pts[v][1]))
        tour_len += abs(pts[cur][0]-pts[nxt][0]) + abs(pts[cur][1]-pts[nxt][1])
        cur = nxt
        rem.remove(nxt)
    tour_len += abs(pts[cur][0]-pts[0][0]) + abs(pts[cur][1]-pts[0][1])
    L = int(tour_len * 1.15)
    lines = [f"{n} {L}"] + [f"{x} {y}" for x, y in pts]
    cases.append("\n".join(lines) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
