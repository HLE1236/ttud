import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202622)
cases = [
    "4\n3 1 4 2\nCCHSCHH\n",
    "4\n3 1 4 2\nCCHCCHHH\n",
    "3\n1 2 3\nCCC\n",
    "1\n1\nSHCH\n",
    "5\n5 4 3 2 1\nSCSCSCHHH\n",
]
for n, slen in [(20, 100), (500, 3000), (5000, 30000), (50000, 300000), (100000, 1000000)]:
    p = list(range(1, n + 1))
    rng.shuffle(p)
    ops = [rng.choice("CCHHS") for _ in range(slen)]
    cases.append(f"{n}\n" + " ".join(map(str, p)) + "\n" + "".join(ops) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
