import sys, os, random, itertools
tdir = sys.argv[1]
rng = random.Random(202623)

# Precompute valid sums with positive counts so tests are rich
valid_sums = []
seen = set()
for p in itertools.permutations(range(10), 7):
    if p[0] == 0 or p[4] == 0:
        continue
    s = (1000*p[0] + 100*p[1] + 10*p[2] + p[3]) + (10000*p[4] + 1000*p[5] + 100*p[6] + 10*p[3] + p[2])
    if s not in seen:
        seen.add(s)
        valid_sums.append(s)

# Verify sample value 48797 or pick exact sample!
cases = [
    "4\n29199\n15000\n1000000\n48797\n",
]
for q in [5, 10, 15, 20, 25, 30, 40, 50, 50]:
    qs = []
    for _ in range(q):
        if rng.random() < 0.7:
            qs.append(str(rng.choice(valid_sums)))
        else:
            qs.append(str(rng.randint(1000, 150000)))
    cases.append(f"{q}\n" + "\n".join(qs) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
