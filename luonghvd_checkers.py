"""Validate the ProgrammingTrainingLuongHvd outputs that have multiple correct answers."""

from collections import Counter
import math
import re


def ints(text):
    return list(map(int, text.split()))


def matrix(values, size):
    return [values[i:i + size] for i in range(0, size * size, size)]


def solution_rows(text, width):
    count, *values = ints(text)
    if count < 0 or len(values) != count * width:
        raise ValueError("Wrong solution length")
    return [tuple(values[i:i + width]) for i in range(0, len(values), width)]


def walsh_edges(statement):
    return [(ord(a) - ord("A"), ord(b) - ord("A")) for a, b in re.findall(r"\(([A-H]),([A-H])\)", statement)]


def queens(input_text, expected, actual):
    n = int(input_text)
    count, *rows = ints(actual)
    return (
        count == n and len(rows) == n and set(rows) == set(range(1, n + 1))
        and len({row + col for col, row in enumerate(rows)}) == n
        and len({row - col for col, row in enumerate(rows)}) == n
    )


def walsh(input_text, expected, actual, statement):
    values = ints(actual)
    return (
        sorted(values) == list(range(1, 9)) and values[6] < values[7] and values[1] < values[5]
        and all(abs(values[a] - values[b]) > 1 for a, b in walsh_edges(statement))
    )


def fleet(input_text, expected, actual, maintenance=False):
    n, vehicles, *data = ints(input_text)
    durations = [0] + (data[:n] if maintenance else [0] * n)
    costs = matrix(data[n:] if maintenance else data, n + 1)

    def score(answer):
        count, *values = ints(answer)
        if count != vehicles:
            raise ValueError("Wrong number of routes")
        offset, clients, times = 0, [], []
        for _ in range(vehicles):
            length = values[offset]
            route = values[offset + 1:offset + 1 + length]
            offset += 1 + length
            if length < (2 if maintenance else 1) or len(route) != length or route[0] != 0:
                raise ValueError("Invalid route")
            if maintenance and route[-1] != 0:
                raise ValueError("Route does not return to the depot")
            visits = route[1:-1] if maintenance else route[1:]
            if any(not 1 <= v <= n for v in visits):
                raise ValueError("Invalid stop")
            clients.extend(visits)
            times.append(sum(costs[a][b] + durations[b] for a, b in zip(route, route[1:])))
        if offset != len(values) or sorted(clients) != list(range(1, n + 1)):
            raise ValueError("Each client must be visited exactly once")
        return max(times)

    return score(actual) == score(expected)


def timetable(input_text, expected, actual):
    n, m, *data = ints(input_text)
    classes = [tuple(data[i:i + 3]) for i in range(0, 3 * n, 3)]
    rooms = data[3 * n:]
    scheduled = solution_rows(actual, 3)
    if len(scheduled) != int(expected.split()[0]):
        return False
    seen, busy_teachers, busy_rooms = set(), set(), set()
    for class_id, start, room in scheduled:
        if not 1 <= class_id <= n or not 1 <= room <= m or class_id in seen:
            return False
        duration, teacher, size = classes[class_id - 1]
        if size > rooms[room - 1] or not 1 <= start <= 61 - duration:
            return False
        if (start - 1) // 12 != (start + duration - 2) // 12:
            return False
        for slot in range(start, start + duration):
            if (teacher, slot) in busy_teachers or (room, slot) in busy_rooms:
                return False
            busy_teachers.add((teacher, slot))
            busy_rooms.add((room, slot))
        seen.add(class_id)
    return True


def tour(input_text, expected, actual, time_windows=False):
    n, *data = ints(input_text)
    if time_windows:
        windows = [tuple(data[i:i + 3]) for i in range(0, 3 * n, 3)]
        costs = matrix(data[3 * n:], n + 1)
    else:
        costs = matrix(data, n)

    def score(answer):
        count, *route = ints(answer)
        if count != n or sorted(route) != list(range(1, n + 1)):
            raise ValueError("Invalid tour")
        if time_windows:
            clock, travel, previous = 0, 0, 0
            for v in route:
                early, late, service = windows[v - 1]
                leg = costs[previous][v]
                travel += leg
                clock = max(early, clock + leg)
                if clock > late:
                    raise ValueError("Missed time window")
                clock += service
                previous = v
            return travel
        if route[0] != 1:
            raise ValueError("The tour must start at city 1")
        return sum(costs[a - 1][b - 1] for a, b in zip(route, route[1:] + route[:1]))

    return score(actual) == score(expected)


def project(input_text, expected, actual):
    data = iter(ints(input_text))
    n, q = next(data), next(data)
    edges = [(next(data), next(data)) for _ in range(q)]
    durations = [0] + [next(data) for _ in range(n)]
    m = next(data)
    availability = [0] + [next(data) for _ in range(m)]
    cost = {(next(data), next(data)): next(data) for _ in range(next(data))}

    def score(answer):
        rows = solution_rows(answer, 3)
        starts, ends, total = {}, {}, 0
        teams = [[] for _ in availability]
        for job, team, start in rows:
            if not 1 <= job <= n or not 1 <= team <= m or job in starts or start < availability[team]:
                raise ValueError("Invalid job assignment")
            starts[job], ends[job] = start, start + durations[job]
            teams[team].append((start, ends[job]))
            total += cost[job, team]
        for u, v in edges:
            if v in starts and (u not in ends or starts[v] < ends[u]):
                raise ValueError("Precedence not respected")
        for jobs in teams:
            jobs.sort()
            if any(end > start for (_, end), (start, _) in zip(jobs, jobs[1:])):
                raise ValueError("A team cannot do two jobs simultaneously")
        return len(rows), max(ends.values(), default=0), total

    return score(actual) == score(expected)


def courses(input_text, expected, actual):
    expected_values = ints(expected)
    if expected_values == [-1]:
        return ints(actual) == [-1]
    data = iter(ints(input_text))
    m, n = next(data), next(data)
    eligible = [set() for _ in range(m + 1)]
    for t in range(1, m + 1):
        eligible[t].update(next(data) for _ in range(next(data)))
    conflicts = [(next(data), next(data)) for _ in range(next(data))]
    count, *plan = ints(actual)
    return (
        count == n and len(plan) == n
        and all(1 <= t <= m and i in eligible[t] for i, t in enumerate(plan, 1))
        and all(plan[a - 1] != plan[b - 1] for a, b in conflicts)
        and max(Counter(plan).values()) == max(Counter(expected_values[1:]).values())
    )


def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def linear_program(input_text, expected, actual):
    expected = expected.split()
    actual = actual.split()
    if expected == ["UNBOUNDED"]:
        return actual == expected
    n_s, m_s, *data = input_text.split()
    n, m = int(n_s), int(m_s)
    c = list(map(float, data[:n]))
    coefficients = [list(map(float, data[i:i + n])) for i in range(n, n + n * m, n)]
    bounds = list(map(float, data[n + n * m:]))
    if len(actual) != n + 1 or int(actual[0]) != n:
        return False
    x = [float(value) for value in actual[1:]]
    if any(not math.isfinite(value) or value < -1e-6 for value in x):
        return False
    if any(dot(row, x) > bound + 1e-6 * max(1, abs(bound)) for row, bound in zip(coefficients, bounds)):
        return False
    return math.isclose(dot(c, x), dot(c, map(float, expected[1:])), rel_tol=1e-6, abs_tol=1e-5)


CHECKERS = {
    "queens": queens,
    "vrp": fleet,
    "maintenance": lambda inp, exp, act: fleet(inp, exp, act, maintenance=True),
    "timetable": timetable,
    "time_windows": lambda inp, exp, act: tour(inp, exp, act, time_windows=True),
    "project": project,
    "courses": courses,
    "tour": tour,
    "hull": lambda inp, exp, act: sorted(solution_rows(exp, 2)) == sorted(solution_rows(act, 2)),
    "linear_program": linear_program,
}


def matches(checker, input_text, expected, actual, statement=""):
    try:
        if checker == "tokens":
            return expected.split() == actual.split()
        if checker == "rows":
            rows = lambda text: Counter(tuple(line.split()) for line in text.splitlines() if line.strip())
            return rows(expected) == rows(actual)
        if checker == "walsh":
            return walsh(input_text, expected, actual, statement)
        return CHECKERS[checker](input_text, expected, actual)
    except (ValueError, IndexError, KeyError, StopIteration, OverflowError):
        return False
