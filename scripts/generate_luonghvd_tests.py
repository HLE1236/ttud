"""Generate reproducible local judge cases for ProgrammingTrainingLuongHvd."""

import argparse
from collections import Counter, deque
from datetime import datetime, timedelta
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
import json
from pathlib import Path
import random
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from luonghvd_checkers import matches, walsh_edges

DATA = ROOT / "data"
CONTEST = DATA / "ProgrammingTrainingLuongHvd_problems.json"
DUPLICATES = DATA / "ProgrammingTrainingLuongHvd_duplicates.json"
TEST_PACKS = DATA / "ProgrammingTrainingLuongHvd_tests.json"


def lines(*rows):
    return "".join(
        (" ".join(map(str, row)) if isinstance(row, (tuple, list)) else str(row)) + "\n"
        for row in rows
    )


def tree(rng, n, shape):
    order = [0, *rng.sample(range(1, n), n - 1)]
    parents = [-1] * n
    for i, node in enumerate(order[1:], 1):
        parent_index = (i - 1, 0, rng.randrange(i))[shape % 3]
        parents[node] = order[parent_index]
    return parents


def ancestry(rng, case, kth=False):
    n = (1, 2, 9, 30, 80, 250, 1000, 700)[case]
    parents = tree(rng, n, case)
    paths = []
    for node in range(n):
        ancestors = []
        while node != -1:
            ancestors.append(node)
            node = parents[node]
        paths.append(ancestors)
    nodes = [rng.randrange(n) for _ in range(min(n * 2, 600))]
    if kth:
        queries = [(0, 1), (n - 1, 10**9)]
        queries += [(u, rng.randint(1, len(paths[u]) + 1)) for u in nodes]
        output = [paths[u][k] if k < len(paths[u]) else -1 for u, k in queries]
    else:
        queries = [(0, n - 1), (n - 1, n - 1)]
        queries += [(u, rng.randrange(n)) for u in nodes]
        ancestor_sets = [set(path) for path in paths]
        output = [next(x for x in paths[u] if x in ancestor_sets[v]) for u, v in queries]
    return lines((n, len(queries)), parents, *queries), lines(*output)


def central_hub(rng, case):
    n = (1, 2, 9, 20, 35, 60, 90, 550)[case]
    parents = tree(rng, n, case)
    edges = [(u, v) for u, v in enumerate(parents) if v != -1]
    rng.shuffle(edges)
    graph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)
    sums = []
    for start in range(n):
        stack = [(start, -1, 0)]
        total = 0
        while stack:
            u, parent, depth = stack.pop()
            total += depth
            stack.extend((v, u, depth + 1) for v in graph[u] if v != parent)
        sums.append(total)
    return lines(n, *edges), lines(sums)


def next_date_time(rng, case):
    start = datetime.fromisoformat((
        "2020-02-27", "2023-02-27", "2021-12-30", "2000-02-26",
        "2100-02-27", "2025-04-29", "2025-06-15", "2024-02-28",
    )[case])
    calendar = [(start + timedelta(days=i)).date().isoformat() for i in range(8)]
    queries = [(0, 1), (86399, 1), (3600, 86400 * 2), (86399, 86400 * 3 + 1)]
    queries += [(rng.randrange(5 * 86400), rng.randint(1, 2 * 86400)) for _ in range(case)]
    inputs, outputs = [], []
    for seconds, duration in queries:
        time = start + timedelta(seconds=seconds)
        inputs.append((time.isoformat(sep=" "), duration))
        outputs.append((time + timedelta(seconds=duration)).isoformat(sep=" "))
    return lines(*calendar, "*", *inputs, "***"), lines(*outputs)


def telco(rng, case):
    phones = ["0012345678", "0912345678", "0123456789", "0000000000"]
    calls = []
    count, duration = Counter(), Counter()
    valid = True
    for i in range(1 + case * 13):
        u, v = rng.sample(phones, 2)
        if i == 0 and case % 3 == 1:
            v = "a123456789"
        if i == 0 and case % 3 == 2:
            u = "01234z6789"
        valid &= u.isdigit() and v.isdigit()
        start = datetime(2025, 2, 1) + timedelta(seconds=rng.randrange(85000))
        seconds = rng.randint(1, 1200)
        end = start + timedelta(seconds=seconds)
        calls.append(("call", u, v, start.date(), start.time(), end.time()))
        count[u] += 1
        duration[u] += seconds
    queries = ["?check_phone_number", "?number_total_calls"]
    results = [int(valid), len(calls)]
    for phone in phones + ["0999999999"]:
        queries.extend([("?number_calls_from", phone), ("?count_time_calls_from", phone)])
        results.extend([count[phone], duration[phone]])
    return lines(*calls, "#", *queries, "#"), lines(*results)


def distances(rng, n, limit=30):
    return [[rng.randint(1, limit) if i != j else 0 for j in range(n)] for i in range(n)]


def taxi(rng, case):
    n = (1, 2, 3, 4, 5, 6, 7, 8)[case]
    matrix = distances(rng, 2 * n + 1)
    best = min(
        matrix[0][route[0]] + sum(matrix[i][i + n] for i in route)
        + sum(matrix[i + n][j] for i, j in zip(route, route[1:])) + matrix[route[-1] + n][0]
        for route in permutations(range(1, n + 1))
    )
    return lines(n, *matrix), lines(best)


def course_assignments(rng, case, return_plan=False):
    n, m = ((2, 1), (3, 2), (3, 3), (4, 2), (5, 3), (6, 3), (7, 4), (8, 3))[case]
    preferences = [sorted(rng.sample(range(1, n + 1), rng.randint(1, n))) for _ in range(m)]
    if case == 0:
        preferences = [[1, 2]]
    if case == 1:
        preferences = [[1, 2, 3], [1, 2, 3]]
    if case >= 4:
        for i in range(1, n + 1):
            if not any(i in courses for courses in preferences):
                preferences[rng.randrange(m)].append(i)
    conflicts = [(i, j) for i, j in combinations(range(1, n + 1), 2) if rng.random() < 0.3]
    if case == 0:
        conflicts = [(1, 2)]
    elif case == 1:
        conflicts = [(1, 2)]
    choices = [[t for t, courses in enumerate(preferences, 1) if i in courses] for i in range(1, n + 1)]
    best, plan = n + 1, None
    for allocation in product(*choices):
        if all(allocation[i - 1] != allocation[j - 1] for i, j in conflicts):
            load = max(Counter(allocation).values())
            if load < best:
                best, plan = load, allocation
    if plan is None:
        output = lines(-1)
    else:
        output = lines(n, plan) if return_plan else lines(best)
    return lines((m, n), *((len(row), *row) for row in preferences), len(conflicts), *conflicts), output


def reviewers(rng, case):
    n, m, required = ((1, 1, 1), (2, 3, 2), (3, 4, 3), (3, 2, 1), (4, 4, 2), (5, 4, 2), (6, 4, 1), (6, 5, 3))[case]
    eligible = [sorted(rng.sample(range(1, m + 1), rng.randint(1, m))) for _ in range(n)]
    if case in (2, 4, 5, 7):
        minimum = required if case != 2 else 1
        eligible = [sorted(rng.sample(range(1, m + 1), rng.randint(minimum, m))) for _ in range(n)]
    choices = [combinations(row, required) for row in eligible]
    best = min((max(Counter(t for row in plan for t in row).values()) for plan in product(*choices)), default=-1)
    return lines((n, m, required), *((len(row), *row) for row in eligible)), lines(best)


def bounding_rectangle(rng, case):
    rects = []
    for _ in range((1, 2, 3, 8, 15, 80, 1000, 50)[case]):
        x1, x2 = sorted(rng.sample(range(1, 101), 2))
        y1, y2 = sorted(rng.sample(range(1, 101), 2))
        rects.append((x1, y1, x2, y2))
    if case == 2:
        rects = [(1, 1, 100, 100), (2, 3, 10, 20), (90, 91, 99, 100)]
    area = (max(r[2] for r in rects) - min(r[0] for r in rects)) * (max(r[3] for r in rects) - min(r[1] for r in rects))
    return lines(len(rects), *rects), lines(area)


def peaks(rng, case):
    arrays = [[1, 3, 2], [3, 2, 1], [1, 2, 2, 1], [6] * 20, list(range(1, 60))]
    values = arrays[case] if case < len(arrays) else [rng.randint(1, 12) for _ in range(10**case // 1000)]
    count = sum(a < b > c for a, b, c in zip(values, values[1:], values[2:]))
    return lines(len(values), values), lines(count)


def delivery_costs(rng, case):
    n = (2, 3, 4, 5, 5, 6, 6, 7)[case]
    trucks = (2, 1, 4, 2, 5, 2, 3, 3)[case]
    weights = [rng.randint(1, 10) for _ in range(n)]
    capacity = (50, sum(weights), 10, sum(weights[:3]), 10, 18, 16, 18)[case]
    capacity = max(capacity, max(weights), *(sum(weights[i::trucks]) for i in range(trucks)))
    matrix = distances(rng, n + 1)
    if case == 0:
        matrix = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    best = float("inf")
    for route in permutations(range(1, n + 1)):
        weight_prefix = [0]
        for v in route:
            weight_prefix.append(weight_prefix[-1] + weights[v - 1])
        for cuts in combinations(range(1, n), trucks - 1):
            ends = (0, *cuts, n)
            if any(weight_prefix[b] - weight_prefix[a] > capacity for a, b in zip(ends, ends[1:])):
                continue
            cost = sum(
                matrix[0][route[a]] + matrix[route[b - 1]][0]
                + sum(matrix[route[i]][route[i + 1]] for i in range(a, b - 1))
                for a, b in zip(ends, ends[1:])
            )
            best = min(best, cost)
    return lines((n, trucks, capacity), weights, *matrix), lines(best)


def check_tsp(rng, case):
    n = (2, 3, 4, 4, 6, 8, 25, 50)[case]
    matrix = distances(rng, n)
    route = rng.sample(range(1, n + 1), n)
    pairs = list(combinations(route, 2))
    constraints = rng.sample(pairs, min(case + 1, len(pairs)))
    answer = sum(matrix[a - 1][b - 1] for a, b in zip(route, route[1:] + route[:1]))
    if case in (1, 5):
        i, j = constraints[-1]
        constraints[-1] = j, i
        answer = -1
    elif case in (2, 6):
        route[-1] = route[0]
        answer = -1
    return lines(n, route, *matrix, len(constraints), *constraints), lines(answer)


def standard_keys(rng, case):
    width = (2, 2, 3, 6, 7, 19, 32, 50)[case]
    maximum = min(2_000_000, 10**width - 1)
    values = [1, maximum] + [rng.randint(1, maximum) for _ in range(case * case * 3)]
    return lines((len(values), width), *values), lines(*(str(value).zfill(width) for value in values))


def linear_equation(rng, case):
    weights = ([3], [4], [1, 1, 1], [1, 2, 3], [3, 4, 6], [2, 2, 2], [5, 4, 3, 2, 1], [3, 2, 4, 5, 7, 8])[case]
    target = (3, 3, 5, 18, 40, 11, 45, 89)[case] + (rng.randint(0, 5) if case > 5 else 0)

    @lru_cache(maxsize=None)
    def count(index, rest):
        if index == len(weights):
            return int(rest == 0)
        weight = weights[index]
        return sum(count(index + 1, rest - used) for used in range(weight, rest + 1, weight))

    return lines((len(weights), target), weights), lines(count(0, target))


def spanning_trees(rng, case):
    n = (2, 3, 4, 6, 7, 8, 9, 14)[case]
    parents = tree(rng, n, case)
    edges = {tuple(sorted((u, v))) for u, v in enumerate(parents) if v >= 0}
    available = sorted(set(combinations(range(n), 2)) - edges)
    edges.update(rng.sample(available, min(case, len(available))))

    def is_tree(selection):
        groups = list(range(n))
        for u, v in selection:
            if groups[u] == groups[v]:
                return False
            before, after = groups[u], groups[v]
            groups = [after if group == before else group for group in groups]
        return True

    answer = sum(is_tree(group) for group in combinations(edges, n - 1))
    listed = [(u + 1, v + 1) for u, v in sorted(edges)]
    rng.shuffle(listed)
    return lines((n, len(listed)), *listed), lines(answer)


@lru_cache(maxsize=1)
def digit_counts():
    return Counter(
        100 * i + 10 * c + t - (100 * k + 62) + 1000 * h + 100 * u + 10 * s + t
        for i, c, t, h, u, s, k in permutations(range(1, 10), 7)
    )


def digits(rng, case):
    counts = digit_counts()
    attainable = sorted(x for x in counts if x > 0)
    target = (1, 2000, 100000, attainable[0], attainable[-1], *rng.sample(attainable, 3))[case]
    return lines(target), lines(counts[target])


def combinations_case(rng, case):
    n, k = ((1, 1), (6, 1), (8, 8), (5, 2), (8, 3), (11, 4), (12, 2), (14, 5))[case]
    return lines((k, n)), lines(*combinations(range(1, n + 1), k))


def new_keys(rng, case):
    width = (1, 2, 3, 6, 10, 32, 4, 5)[case]
    n, m = ((3, 3), (5, 5), (7, 9), (10, 20), (11, 20), (8, 15), (300, 800), (500, 500))[case]
    kept = set(rng.sample(range(1, min(10**width, n + m * 3 + 1)), n))
    if case in (4, 5):
        kept.remove(min(kept))
        kept.add(10**width - 1)
    original = sorted(kept)
    rng.shuffle(original)
    candidate = 1
    while len(kept) < n + m:
        kept.add(candidate)
        candidate += 1
    return lines((n, width, m), *(str(x).zfill(width) for x in original)), lines(*(str(x).zfill(width) for x in sorted(kept)))


def summands(rng, case):
    k, n = ((1, 1), (1, 40), (8, 8), (3, 7), (5, 12), (2, 16), (6, 22), (6, 25))[case]

    def partitions(left, total, low):
        if left == 1:
            yield (total,)
        else:
            for first in range(low, total // left + 1):
                for tail in partitions(left - 1, total - first, first):
                    yield first, *tail

    return lines((k, n)), lines(*partitions(k, n, 1))


def max_subarray(rng, case):
    fixed = [[-500], [-4, -3, -10], [0, 0, 0], [3, -5, 2, 2, -1, 2], [-20, 5, 6, -30]]
    if case < len(fixed):
        array = fixed[case]
    else:
        array = [rng.randint(-500, 500) for _ in range(45 * case)]
    prefix = [0]
    for x in array:
        prefix.append(prefix[-1] + x)
    return lines(len(array), array), lines(max(b - a for a, b in combinations(prefix, 2)))


def maze_escape(rng, case):
    n, m = ((1, 1), (2, 10), (3, 3), (4, 5), (7, 9), (7, 9), (20, 30), (25, 80))[case]
    r, c = n // 2, m // 2
    grid = [[int(rng.random() < (0.6 if case in (2, 5) else 0.18)) for _ in range(m)] for _ in range(n)]
    grid[r][c] = 0
    if case == 2:
        grid = [[1] * 3, [1, 0, 1], [1] * 3]
    pending = deque([(r, c, 0)])
    visited = {(r, c)}
    answer = -1
    while pending:
        x, y, steps = pending.popleft()
        if x in (0, n - 1) or y in (0, m - 1):
            answer = steps + 1
            break
        for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (a, b) not in visited and not grid[a][b]:
                visited.add((a, b))
                pending.append((a, b, steps + 1))
    return lines((n, m, r + 1, c + 1), *grid), lines(answer)


def multiply(rng, case):
    def random_number(length):
        return str(rng.randint(1, 9)) + "".join(str(rng.randrange(10)) for _ in range(length - 1))

    pairs = [("1", "9"), ("999", "999"), ("100000000000000000", "123456789"), ("9" * 35, "9" * 37)]
    if case < len(pairs):
        a, b = pairs[case]
    else:
        a, b = random_number((40, 180, 1000, 10000)[case - 4]), random_number((72, 90, 500, 10000)[case - 4])
    return lines(a, b), lines(int(a) * int(b))


def partitions_count(rng, case):
    n = (1, 2, 4, 6, 30, 50, rng.randint(70, 120), 1000)[case]
    ways = [1] + [0] * n
    for step in range(1, n + 1):
        for total in range(step, n + 1):
            ways[total] = (ways[total] + ways[total - step]) % 1_000_000_007
    return lines(n), lines(ways[n])


def queens(rng, case):
    n = (10, 11, 14, 15, 22, 75, 1000, 10000)[case]
    evens = list(range(2, n + 1, 2))
    odds = list(range(1, n + 1, 2))
    if n % 6 == 2:
        odds = [3, 1, *odds[3:], 5]
    elif n % 6 == 3:
        evens = evens[1:] + evens[:1]
        odds = odds[2:] + odds[:2]
    return lines(n), lines(n, evens + odds)


def walsh(rng, case):
    # The graph has no input. Extract its fixed edges from the original statement.
    source = json.loads(CONTEST.read_text(encoding="utf-8"))
    statement = next(p["statementText"] for p in source["problems"] if p["problemId"] == "puzzle_8number_2")
    edges = walsh_edges(statement)
    assert len(edges) == 17
    for vals in permutations(range(1, 9)):
        if vals[6] < vals[7] and vals[1] < vals[5] and all(abs(vals[a] - vals[b]) > 1 for a, b in edges):
            return "", lines(vals)
    raise AssertionError("The fixed Walsh graph should have a solution")


def fleet(rng, case, maintenance=False):
    n, k = ((1, 1), (2, 2), (3, 1), (4, 2), (4, 3), (5, 2), (6, 3), (7, 3))[case]
    matrix = distances(rng, n + 1, limit=60)
    durations = [0] + [rng.randint(1, 30) if maintenance else 0 for _ in range(n)]
    best = float("inf")
    plan = None
    for permutation in permutations(range(1, n + 1)):
        for cuts in combinations_with_replacement(range(n + 1), k - 1):
            ends = (0, *cuts, n)
            routes = [(0, *permutation[a:b], *((0,) if maintenance else ())) for a, b in zip(ends, ends[1:])]
            cost = max(sum(matrix[a][b] + durations[b] for a, b in zip(route, route[1:])) for route in routes)
            if cost < best:
                best, plan = cost, routes
    extra = [durations[1:]] if maintenance else []
    return lines((n, k), *extra, *matrix), lines(k, *(row for route in plan for row in (len(route), route)))


def timetable(rng, case):
    room_count = (1, 1, 2, 2, 2, 3, 4, 4)[case]
    classes = [(rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 36)) for _ in range(min(10, 1 + case * 2))]
    rooms = [rng.randint(10, 35) for _ in range(room_count)]
    longest = max(rooms)
    classes[0] = 4, 1, longest
    if case in (3, 6):
        classes[-1] = 3, 1, longest + 1
    # Every eligible class fits in one room when run sequentially, so this reaches the upper bound.
    room = rooms.index(longest) + 1
    plan, slot = [], 1
    for i, (duration, _, size) in enumerate(classes, 1):
        if size <= longest:
            left_in_session = 6 - (slot - 1) % 6
            if duration > left_in_session:
                slot += left_in_session
            plan.append((i, slot, room))
            slot += duration
    assert slot <= 61
    return lines((len(classes), len(rooms)), *classes, rooms), lines(len(plan), *plan)


def tour_distance(matrix, route):
    return sum(matrix[a][b] for a, b in zip(route, route[1:] + route[:1]))


def exact_tour(rng, case):
    n = (1, 2, 3, 4, 5, 6, 7, 8)[case]
    matrix = distances(rng, n)
    route = min(((0, *tail) for tail in permutations(range(1, n))), key=lambda p: tour_distance(matrix, p))
    return lines(n, *matrix), lines(n, [i + 1 for i in route])


def time_windows(rng, case):
    n = (1, 2, 3, 4, 4, 5, 6, 7)[case]
    matrix = distances(rng, n + 1, limit=18)
    if case % 2 == 0:
        matrix = [[min(matrix[u][v], matrix[v][u]) for v in range(n + 1)] for u in range(n + 1)]
    # A constant last leg leaves the same optimal orders whether a tour returns to the depot.
    for city in range(1, n + 1):
        matrix[city][0] = 9
        if case % 2 == 0:
            matrix[0][city] = 9
    windows = [(0, 200, rng.randint(1, 5)) for _ in range(n)]
    if case in (2, 4, 6):
        order = rng.sample(range(n), n)
        for i, node in enumerate(order):
            windows[node] = (25 + 40 * i, 35 + 40 * i, windows[node][2])

    def cost(route):
        time, travel = 0, 0
        for u, v in zip((0, *route), route):
            earliest, latest, service = windows[v - 1]
            travel += matrix[u][v]
            time = max(earliest, time + matrix[u][v])
            if time > latest:
                return float("inf")
            time += service
        return travel

    route = min(permutations(range(1, n + 1)), key=cost)
    assert cost(route) < float("inf")
    return lines(n, *windows, *matrix), lines(n, route)


def project(rng, case):
    n = (2, 3, 3, 4, 5, 6, 7, 8)[case]
    edges = [(i, i + 2) for i in range(n - 2)] or [(0, 1)]
    if case in (3, 5, 7):
        edges.append((0, 1))
    durations = [rng.randint(1, 30) for _ in range(n)]
    availability = [rng.randint(1, 35) for _ in range(4)]
    choices = [[(i % 2, rng.randint(1, 15)), (i % 2 + 2, rng.randint(1, 15))] for i in range(n)]
    best, plan = (float("inf"), float("inf")), None
    for teams in product(*choices):
        end_times, assignment = [], []
        for i, (team, _) in enumerate(teams):
            start = max([availability[team], *(end_times[u] for u, v in edges if v == i)])
            end_times.append(start + durations[i])
            assignment.append((i + 1, team + 1, start))
        score = max(end_times), sum(value for _, value in teams)
        if score < best:
            best, plan = score, assignment
    expenses = [(i, team + 1, value) for i, row in enumerate(choices, 1) for team, value in row]
    return lines((n, len(edges)), *((u + 1, v + 1) for u, v in edges), durations, len(availability), availability, len(expenses), *expenses), lines(n, *plan)


def hull_vertices(points):
    def half(sequence):
        result = []
        for point in sequence:
            while len(result) >= 2:
                (ax, ay), (bx, by) = result[-2:]
                cx, cy = point
                if (bx - ax) * (cy - ay) > (by - ay) * (cx - ax):
                    break
                result.pop()
            result.append(point)
        return result

    ordered = sorted(set(points))
    return half(ordered)[:-1] + half(reversed(ordered))[:-1]


def convex_cases(rng, case):
    radius = 6 + case
    points = [(-radius, 0), (radius, 0), (0, -radius), (0, radius)]
    points.extend(rng.sample(list(product(range(-radius, radius + 1), repeat=2)), 12 + case * 3))
    hull = hull_vertices(points)
    contours = [hull, [hull[0], (0, 0), *hull[1:]], hull[::-1]]
    return lines(len(contours), *(row for contour in contours for row in (len(contour), *contour))), lines(1, 0, 1)


def convex_hull(rng, case):
    if case == 0:
        points = [(-2, 0), (2, 0), (0, 3)]
    elif case == 1:
        points = [(x, y) for x, y in product((-1000, 1000), repeat=2)] + [(0, 0)]
    else:
        points = rng.sample(list(product(range(-15, 16), repeat=2)), 10 * case)
    # Avoid the boundary-collinear convention, which the original statement leaves open.
    hull = hull_vertices(points)
    points = [p for p in points if p in hull or all(
        (b[0] - a[0]) * (p[1] - a[1]) > (b[1] - a[1]) * (p[0] - a[0])
        for a, b in zip(hull, hull[1:] + hull[:1])
    )]
    rng.shuffle(points)
    return lines(len(points), *points), lines(len(hull), *hull)


def simplex(rng, case):
    if case == 0:
        return lines((2, 3), (3, 2), (2, 1), (1, 2), (1, -1), (7, 8, 2)), lines(2, (2, 3))
    if case == 1:
        return lines((2, 1), (2, 1), (0, 1), 3), lines("UNBOUNDED")
    n = (2, 2, 1, 2, 3, 4, 5, 8)[case]
    objective = [rng.choice((-3, -1, 0, 1, 2, 5)) for _ in range(n)]
    constraints = [[(1 + i % 3) if i == j else 0 for j in range(n)] for i in range(n)]
    bounds = [rng.randint(0, 23) for _ in range(n)]
    solution = [bounds[i] / constraints[i][i] if objective[i] > 0 else 0 for i in range(n)]
    if case >= 4:
        constraints.append([1] * n)
        bounds.append(120)  # Redundant for the generated box.
    return lines((n, len(constraints)), objective, *constraints, bounds), lines(n, solution)


# Each key is the source problem ID. Named checkers validate answers with multiple correct outputs.
GENERATORS = {
    "QUEEN_LARGE": (queens, "queens"),
    "phienbanphattrienphanmem-luonghvd": (ancestry, "tokens"),
    "MIN_MAX_VRP_V2024": (fleet, "vrp"),
    "puzzle_8number_2": (walsh, "walsh"),
    "NEXT_DATE_TIME": (next_date_time, "tokens"),
    "TELCO_BASIC_QUERY": (telco, "tokens"),
    "TIMETABLE_ASSIGN_SLOT_ROOM_2_CLASS": (timetable, "timetable"),
    "TSP_TIME_WINDOWS": (time_windows, "time_windows"),
    "PROJECT_SCHED_ASSIGN": (project, "project"),
    "STAFF_ROUTE_MANTENANCE_LARGE": (lambda rng, i: fleet(rng, i, maintenance=True), "maintenance"),
    "onhiemnguonnuoc-luonghvd": (lambda rng, i: ancestry(rng, i, kth=True), "tokens"),
    "trungtamdieuphoi-luonghvd": (central_hub, "tokens"),
    "BCA_LARGE": (lambda rng, i: course_assignments(rng, i, return_plan=True), "courses"),
    "TSP_DYN_SEC": (exact_tour, "tour"),
    "PRAP": (reviewers, "tokens"),
    "TAXI": (taxi, "tokens"),
    "BCA": (course_assignments, "tokens"),
    "MIN_BOUNDING_RECT": (bounding_rectangle, "tokens"),
    "TOP_SIGNAL": (peaks, "tokens"),
    "CVRP_NOT_EMPTY_ROUTE": (delivery_costs, "tokens"),
    "CHECK_TSP_PRECEDENCE": (check_tsp, "tokens"),
    "CODE_GEN_STD_DBMS": (standard_keys, "tokens"),
    "COUNT_INTEGER_LINEAR_EQUATION": (linear_equation, "tokens"),
    "COUNT_SPANNING_TREE": (spanning_trees, "tokens"),
    "DIGITS_ICT_K62": (digits, "tokens"),
    "GEN_C_K_N": (combinations_case, "tokens"),
    "KEY_GEN_DB": (new_keys, "tokens"),
    "GEN_K_NUM_NON_DESC_SUM_EQ_N": (summands, "rows"),
    "GEOMETRY_CHECK_CONVEX_HULL": (convex_cases, "tokens"),
    "GEOMETRY_COMPUTE_CONVEX_HULL": (convex_hull, "hull"),
    "MAX_SBUSEQ": (max_subarray, "tokens"),
    "MAZE": (maze_escape, "tokens"),
    "MULTIPLICATION_BIG_NUM": (multiply, "tokens"),
    "REPRESENTATION_N_SUM": (partitions_count, "tokens"),
    "SIMPLEX_TABULAR": (simplex, "linear_program"),
}


def build_packs(seed):
    contest = json.loads(CONTEST.read_text(encoding="utf-8"))
    duplicates = json.loads(DUPLICATES.read_text(encoding="utf-8"))
    statements = {p["problemId"]: p["statementText"] for p in contest["problems"]}
    remaining = statements.keys() - duplicates.keys()
    if remaining != GENERATORS.keys():
        raise ValueError(f"Generator IDs differ from catalog: {remaining ^ GENERATORS.keys()}")
    packs = {}
    for problem_id, (generate, checker) in GENERATORS.items():
        rng = random.Random(f"{seed}:{problem_id}")
        case_count = 1 if generate is walsh else 8
        cases = [generate(rng, index) for index in range(case_count)]
        for index, (inp, out) in enumerate(cases, 1):
            if not matches(checker, inp, out, out, statements[problem_id]):
                raise ValueError(f"Invalid expected output for {problem_id} case {index}")
        packs[problem_id] = {"checker": checker, "cases": cases}
    return packs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=3170)
    args = parser.parse_args()
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)  # The multiplication exercise allows 10,000 digits per operand.
    packs = build_packs(args.seed)
    with TEST_PACKS.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(packs, f, indent=2)
        f.write("\n")
    print(f"Generated {sum(len(pack['cases']) for pack in packs.values())} cases across {len(packs)} problems.")


if __name__ == "__main__":
    main()
