import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202633)
cases = [
    "3 2 5\n0 8 5 1 10 5 9\n9 0 5 6 6 2 8\n2 2 0 3 8 7 2\n5 3 4 0 3 2 7\n9 6 8 7 0 9 10\n3 8 10 6 5 0 2\n3 4 4 5 2 2 0\n",
    "2 1 100\n0 2 3 4 5\n2 0 3 4 5\n3 3 0 4 5\n4 4 4 0 5\n5 5 5 5 0\n",
]
specs = [
    (3, 2, 10, 5, 25),
    (4, 2, 15, 5, 30),
    (5, 3, 20, 8, 40),
    (6, 3, 25, 10, 50),
    (7, 2, 18, 10, 45),
    (8, 3, 22, 10, 50),
    (8, 1, 50, 10, 30), # k=1 -> passenger i must go directly i -> i+n, so if c[i][i+n] < D -> -1!
    (9, 3, 20, 12, 40),
]
for n, k, D, lo, hi in specs:
    mat = []
    for i in range(2 * n + 1):
        row = [0 if i == j else rng.randint(lo, hi) for j in range(2 * n + 1)]
        mat.append(" ".join(map(str, row)))
    cases.append(f"{n} {k} {D}\n" + "\n".join(mat) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
