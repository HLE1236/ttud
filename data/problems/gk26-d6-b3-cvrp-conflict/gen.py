import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202663)
cases = [
    "3 2 7\n3 2 3\n0 2 3 1\n4 0 1 3\n2 3 0 4\n3 2 4 0\n1\n1 2\n",
    "3 2 10\n2 2 2\n0 1 1 1\n1 0 1 1\n1 1 0 1\n1 1 1 0\n3\n1 2\n2 3\n1 3\n",
    "4 2 10\n4 4 4 4\n0 5 6 7 8\n5 0 3 4 5\n6 3 0 2 4\n7 4 2 0 3\n8 5 4 3 0\n0\n",
]
specs = [
    (5, 2, 15, 2),
    (6, 3, 18, 3),
    (7, 3, 20, 4),
    (8, 3, 25, 5),
    (9, 4, 25, 6),
    (10, 3, 12, 4),
    (10, 4, 30, 8),
]
for n, K, Q, m_edges in specs:
    d = [rng.randint(2, max(3, Q // 3)) for _ in range(n)]
    mat = []
    for i in range(n + 1):
        mat.append(" ".join(str(0 if i == j else rng.randint(1, 30)) for j in range(n + 1)))
    all_pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
    rng.shuffle(all_pairs)
    edges = all_pairs[:m_edges]
    lines = [f"{n} {K} {Q}", " ".join(map(str, d))] + mat + [str(len(edges))] + [f"{u} {v}" for u, v in edges]
    cases.append("\n".join(lines) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
