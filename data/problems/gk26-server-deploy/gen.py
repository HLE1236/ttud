import sys, os, random

tdir = sys.argv[1]
rng = random.Random(202613)

cases = [
    "5 2 2\n4 6 5 3 2\n1 2\n3 4\n",
    "3 2 3\n5 5 5\n1 2\n2 3\n1 3\n",
    "4 1 0\n10 20 30 40\n",
    "6 3 4\n7 8 5 6 4 9\n1 2\n2 3\n4 5\n5 6\n",
]

# Generate realistic Branch & Bound cases (including feasible and infeasible)
specs = [
    (10, 3, 0.25, 100),
    (12, 4, 0.30, 500),
    (14, 3, 0.20, 1000),
    (15, 4, 0.35, 2000),
    (16, 5, 0.25, 5000),
    (18, 6, 0.25, 10000),
]

for idx_s, (n, m, p, maxc) in enumerate(specs):
    c = [rng.randint(1, maxc) for _ in range(n)]
    edges = []
    # For test 7 (idx_s == 2), create a K4 clique with M=3 -> guaranteed -1
    if idx_s == 2:
        clique = [1, 2, 3, 4]
        for i in range(len(clique)):
            for j in range(i + 1, len(clique)):
                edges.append((clique[i], clique[j]))
    else:
        # Make graph m-colorable with high probability by assigning random color groups
        groups = [rng.randint(0, m - 1) for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                if groups[i] != groups[j] and rng.random() < p:
                    edges.append((i + 1, j + 1))
    lines = [f"{n} {m} {len(edges)}", " ".join(map(str, c))]
    for u, v in edges:
        lines.append(f"{u} {v}")
    cases.append("\n".join(lines) + "\n")

for idx, content in enumerate(cases, 1):
    with open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8") as f:
        f.write(content)
