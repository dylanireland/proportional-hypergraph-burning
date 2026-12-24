"""Second program for the paper "Counterexamples and a sharp bound for proportional hypergraph burning".

Python 3.8 or later, no other packages. Run:  python3 second_check.py   (designs.json must be in the same folder)
It shares no code with verify.py. Lazy burning numbers are found by a search through the sets in which the fire has
stopped, automorphism groups by orbits of stabilizers, and the designs are read as lists of blocks.
The last line is CONFIRMED, or the program stops with an error.
"""
import itertools
import json
import os
import random
from fractions import Fraction


def need(p, s):
    """The least integer that is at least p * s."""
    return -((-p.numerator * s) // p.denominator)


# ---------------------------------------------------------------- hypergraphs: lists of frozensets
def final_set(edges, p, start):
    """Count the burning vertices of every edge and work through a list of new fires."""
    count = [0] * len(edges)
    where = {}
    for i, e in enumerate(edges):
        for v in e:
            where.setdefault(v, []).append(i)
    fire, waiting = set(start), list(start)
    while waiting:
        for i in where.get(waiting.pop(), ()):
            count[i] += 1
            if count[i] == need(p, len(edges[i])):
                fresh = edges[i] - fire
                fire |= fresh
                waiting.extend(fresh)
    return frozenset(fire)


def lazy(vertices, edges, p):
    """Breadth-first search: from a set in which the fire has stopped, light one more vertex and let it burn."""
    vertices = frozenset(vertices)
    level, steps = {frozenset()}, 0
    while vertices not in level:
        level = {final_set(edges, p, fire | {v}) for fire in level for v in vertices - fire}
        steps += 1
    return steps


def game(vertices, edges, p):
    """Burning number: least r such that sources in rounds 1, ..., r can burn everything."""
    vertices = frozenset(vertices)

    def spread(fire):
        return fire.union(*[e for e in edges if len(e & fire) >= need(p, len(e))])

    def possible(fire, rounds):
        if rounds == 0:
            return fire == vertices
        return any(possible(spread(fire) | {v}, rounds - 1) for v in vertices - fire) if fire != vertices else True

    r = 1
    while not possible(frozenset(), r):
        r += 1
    return r


def connected(vertices, edges):
    seen = {min(vertices)}
    while True:
        more = seen.union(*[e for e in edges if e & seen])
        if more == seen:
            return seen == set(vertices)
        seen = more


def theorem_value(p, n):
    if 2 * p <= 1:
        m = 1
        while p * (m + 1) <= 1:
            m += 1
        return (n + m - 1) // m
    r = 1
    while (1 - p) * (r + 1) < 2:
        r += 1
    return n - (n - 1 + r - 2) // (r - 1)


def star(p, n):
    """A connected hypergraph with n vertices in which all edges contain the vertex 0. For p <= 1/2 the edges have the
    smallest size that needs two burning vertices, for p > 1/2 the largest size from which the fire can reach only one."""
    if 2 * p <= 1:
        s = next(s for s in itertools.count(2) if need(p, s) == 2)
        starts = range(1, n - s + 2, s - 1)
        rest = range(1 + len(starts) * (s - 1), n)
        return [frozenset([0, *range(i, i + s - 1)]) for i in starts] + [frozenset((0, v)) for v in rest]
    s = min(n, max(s for s in range(2, 200) if s - need(p, s) == 1))
    return [frozenset([0, *range(min(i, n - s + 1), min(i, n - s + 1) + s - 1)]) for i in range(1, n, s - 1)]


def test_bound():
    # all sets of edges on at most 4 vertices
    seen = 0
    for n in (2, 3, 4):
        subsets = [frozenset(s) for k in range(2, n + 1) for s in itertools.combinations(range(n), k)]
        for p in sorted({Fraction(a, s) for s in range(2, n + 1) for a in range(1, s)}):
            usable = [e for e in subsets if need(p, len(e)) < len(e)]
            best = 0
            for code in range(1, 1 << len(usable)):
                edges = [e for i, e in enumerate(usable) if code >> i & 1]
                if connected(range(n), edges):
                    seen += 1
                    best = max(best, lazy(range(n), edges, p))
            assert best == theorem_value(p, n)
            assert best <= need(p, n)          # no counterexample with fewer than five vertices
    print("all connected hypergraphs without non-flammable edges on 2 to 4 vertices:", seen, "cases, largest values as in Theorem 1.1")
    # hypergraphs that reach the largest value, of another shape than in the paper
    cases = 0
    for p in sorted({Fraction(a, b) for b in range(2, 8) for a in range(1, b)}):
        for n in range(2, 11):
            if n * (1 - p) >= 1:
                edges = star(p, n)
                assert connected(range(n), edges) and all(need(p, len(e)) < len(e) for e in edges)
                assert lazy(range(n), edges, p) == theorem_value(p, n), (p, n)
                cases += 1
    print("the largest values are reached for all p = a/b with b <= 7 and n <= 10:", cases, "cases", flush=True)
    # random connected hypergraphs, and the set that the proof of the upper bound lights
    rng = random.Random(20261224)
    tested = above = 0
    while tested < 4000:
        n = rng.randint(5, 9)
        d = rng.randint(2, 12)
        p = Fraction(rng.randint(1, d - 1), d)
        sizes = [s for s in range(2, n + 1) if need(p, s) < s]
        if not sizes:
            continue
        edges = [frozenset(rng.sample(range(n), rng.choice(sizes))) for _ in range(rng.randint(1, 5))]
        if not connected(range(n), edges):
            continue
        b = lazy(range(n), edges, p)
        assert n - sum(len(e) - need(p, len(e)) for e in edges) <= b <= theorem_value(p, n)
        above += b > need(p, n)
        done, light = set(), set()
        while done != set(range(n)):
            e = next(e for e in edges if e - done and (e & done or not done))
            new = sorted(e - done)
            gain = min(len(new), len(e) - need(p, len(e)))
            light |= set(new[gain:])
            done |= e
        assert len(light) <= theorem_value(p, n) and final_set(edges, p, light) == frozenset(range(n))
        tested += 1
    print("random connected hypergraphs with 5 to 9 vertices:", tested, "cases, bounds hold; above ceil(pn):", above)
    # the arithmetic of Lemma 2.2: smallest value of g(s)/(s-1), where g(s) = s - ceil(ps) >= 1
    cases = 0
    for b in range(2, 41):
        for a in range(1, b):
            p = Fraction(a, b)
            smallest = min(Fraction(s - need(p, s), s - 1) for s in range(2, 12 * b) if need(p, s) < s)
            if 2 * p <= 1:
                expected = 1 - Fraction(1, p.denominator // p.numerator)
            else:
                expected = 1 / (Fraction(need(Fraction(2) / (1 - p), 1)) - 2)
            assert smallest == expected, (p, smallest, expected)
            cases += 1
    print("Lemma 2.2 for all p = a/b with b <= 40:", cases, "cases")
    # Corollary 1.2: the conjectured bound survives for all n up to 3000 exactly if p = 1/m
    for b in range(2, 31):
        for a in range(1, b):
            p = Fraction(a, b)
            holds = all(theorem_value(p, n) <= need(p, n) for n in range(2, 3000) if n * (1 - p) >= 1)
            assert holds == (p.numerator == 1)
    print("Corollary 1.2 for all p = a/b with b <= 30 and n < 3000")


def test_burning_numbers():
    half, quarter = Fraction(1, 2), Fraction(1, 4)
    edges = [frozenset((1, 2)), frozenset((1, 2, 3, 4))]
    found = [(lazy(range(1, 5), edges, p), game(range(1, 5), edges, p)) for p in (quarter, half)]
    assert found == [(1, 2), (1, 3)]
    # with at most three vertices equal lazy burning numbers give equal burning numbers
    cases = 0
    for n in (1, 2, 3):
        subsets = [frozenset(s) for k in range(2, n + 1) for s in itertools.combinations(range(n), k)]
        for code in range(1 << len(subsets)):
            edges = [e for i, e in enumerate(subsets) if code >> i & 1]
            table = {}
            for p in (Fraction(1, 3), half, Fraction(2, 3), Fraction(9, 10)):
                table.setdefault(lazy(range(n), edges, p), set()).add(game(range(n), edges, p))
            assert all(len(v) == 1 for v in table.values())
            cases += 1
    print("four vertices, edges {1,2} and {1,2,3,4}: lazy 1 and 1, burning numbers 2 and 3; no example among the", cases,
          "hypergraphs with fewer vertices")


# ---------------------------------------------------------------- triple systems, original rule
class Triples:
    """A system of triples; T[x][y] is the set of all z for which {x, y, z} is a block."""

    def __init__(self, blocks, lam):
        self.points = sorted(set(itertools.chain.from_iterable(blocks)))
        self.T = {x: {y: frozenset() for y in self.points} for x in self.points}
        degree = {}
        for x, y, z in blocks:
            assert len({x, y, z}) == 3
            for u, v, w in itertools.permutations((x, y, z)):
                self.T[u][v] |= {w}
                degree[u, v] = degree.get((u, v), 0) + 1
        assert all(degree.get((x, y)) == lam for x in self.points for y in self.points if x != y)

    def hull(self, start):
        inside = set(start)
        while True:
            more = set().union(*[self.T[x][y] for x, y in itertools.combinations(inside, 2)]) - inside
            if not more:
                return frozenset(inside)
            inside |= more

    def lazy(self):
        full = frozenset(self.points)
        level, steps = {frozenset()}, 0
        while full not in level:
            level = {self.hull(s | {x}) for s in level for x in full - s}
            steps += 1
        return steps

    def extendable(self, image):
        """Is there an automorphism with the given images? image is a dictionary of points."""
        allowed = {x: set(self.points) for x in self.points}

        def assign(allowed, image, x, y):
            """Give x the image y and draw all direct conclusions. None if this is impossible."""
            allowed = {z: set(s) for z, s in allowed.items()}
            image = dict(image)
            todo = [(x, y)]
            while todo:
                x, y = todo.pop()
                if x in image:
                    if image[x] != y:
                        return None
                    continue
                if y not in allowed[x]:
                    return None
                for z, w in image.items():
                    thirds, targets = self.T[x][z], self.T[y][w]
                    if len(thirds) != len(targets):
                        return None
                    for t in self.points:
                        if t != x and t != z:
                            allowed[t] = allowed[t] & targets if t in thirds else allowed[t] - targets
                image[x] = y
                allowed[x] = {y}
                for t in self.points:
                    if t != x:
                        allowed[t].discard(y)
                    if not allowed[t]:
                        return None
                    if len(allowed[t]) == 1 and t not in image:
                        todo.append((t, next(iter(allowed[t]))))
            return allowed, image

        def search(allowed, image):
            free = [x for x in self.points if x not in image]
            if not free:
                return all(frozenset(image[z] for z in self.T[x][y]) == self.T[image[x]][image[y]]
                           for x, y in itertools.combinations(self.points, 2))
            x = min(free, key=lambda t: len(allowed[t]))
            for y in sorted(allowed[x]):
                state = assign(allowed, image, x, y)
                if state and search(*state):
                    return True
            return False

        done = {}
        for x, y in image.items():
            state = assign(allowed, done, x, y)
            if not state:
                return False
            allowed, done = state
        return search(allowed, done)

    def group_order(self):
        """Product of the lengths of the orbits in a chain of stabilizers."""
        colour = {}
        for x in self.points:
            sizes = {}
            for y, z in itertools.combinations([t for t in self.points if t != x], 2):
                s = len(self.hull((x, y, z)))
                sizes[s] = sizes.get(s, 0) + 1
            colour[x] = tuple(sorted(sizes.items()))
        fixed, order = {}, 1
        for x in self.points:
            orbit = [y for y in self.points if colour[y] == colour[x] and y not in fixed
                     and (y == x or self.extendable({**fixed, x: y}))]
            order *= len(orbit)
            fixed[x] = x
        return order


def test_designs():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "designs.json")) as f:
        data = json.load(f)
    h, g = Triples(data["H31"], 1), Triples(data["G31"], 1)
    result = (h.lazy(), h.group_order(), g.lazy(), g.group_order())
    print("31 points: lazy burning number and group order of H:", result[:2], "and of G:", result[2:], flush=True)
    assert result == (3, 465, 4, 256)

    # steps of the proof for G: the points are 1, ..., 31, the sum is the exclusive or, the special block is {1, 2, 3}
    special = frozenset((1, 2, 3))
    for block in map(frozenset, data["G31"]):
        with_seven = sum(1 for x in g.points if x not in block and len(g.hull(block | {x})) == 7)
        assert (with_seven == 28) == (block == special)
    for t in itertools.combinations(g.points, 3):       # the subsystem that the proof names for three points
        span = {0}
        for v in (1, 2) + t:
            span |= {v ^ s for s in span}
        if len(span) < 32:
            closed = span - {0}
        else:
            closed = {0}
            for v in t:
                closed |= {v ^ s for s in closed}
            closed -= {0}
        assert len(closed) < 31 and g.hull(closed) == closed
    blocks = {frozenset(b) for b in data["G31"]}
    maps = 0
    for p4, p8, p16 in itertools.product(range(4, 8), range(8, 12), range(16, 32)):
        image = {}
        for x in g.points:
            image[x] = x & 3 ^ (p4 if x & 4 else 0) ^ (p8 if x & 8 else 0) ^ (p16 if x & 16 else 0)
        assert {frozenset(image[x] for x in b) for b in blocks} == blocks
        maps += 1
    print("the steps of the proof for G hold, and", maps, "linear maps are automorphisms", flush=True)

    h, g = Triples(data["H25"], 2), Triples(data["G25"], 2)
    result = (h.lazy(), h.group_order(), g.lazy(), g.group_order())
    print("25 points, no repeated blocks: H", result[:2], "G", result[2:], flush=True)
    assert len(set(map(tuple, data["H25"]))) == len(set(map(tuple, data["G25"]))) == 200
    assert result == (2, 1200, 3, 150)

    h, g = Triples(data["H13"], 2), Triples(data["double D13"], 2)
    result = (h.lazy(), h.group_order(), g.lazy(), g.group_order())
    print("13 points, permutations of the points: H", result[:2], "G", result[2:])
    assert result == (2, 156, 3, 39)

    h, g = Triples(data["D13 and switched D13"], 2), Triples(data["G13"], 2)
    repeated = len(data["D13 and switched D13"]) - len(set(map(tuple, data["D13 and switched D13"])))
    result = (h.lazy(), h.group_order() * 2 ** repeated, g.lazy(), g.group_order())
    print("13 points, permutations of points and blocks: H", result[:2], "with", repeated, "repeated blocks, G", result[2:])
    assert repeated == 22 and result == (2, 3 * 2 ** 22, 3, 5616) and len(set(map(tuple, data["G13"]))) == 52


test_bound()
test_burning_numbers()
test_designs()
print("CONFIRMED")
