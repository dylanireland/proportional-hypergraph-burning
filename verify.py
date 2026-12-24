"""First program for the paper "Counterexamples and a sharp bound for proportional hypergraph burning".

Python 3.8 or later, no other packages. Run:  python3 verify.py
It starts from the rules of the process and builds every example from its description in the paper.
All arithmetic is exact. The last line is CONFIRMED, or the program stops with an error.

  python3 verify.py --write designs.json     writes the block lists that second_check.py reads
"""
import json
import sys
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import ceil, floor

START = time.time()


def say(*words):
    print("%5.1f s " % (time.time() - START), *words, flush=True)


# ------------------------------------------------------------------ the process with proportion p
# A set of vertices of {0, ..., n-1} is an integer whose bits say which vertices belong to it.

def size(x):
    return bin(x).count("1")


def with_needs(edges, p):
    """Every edge together with the number of burning vertices that it needs."""
    return [(e, ceil(p * size(e))) for e in edges]


def burn(fire, needs):
    """The set that burns in the end if the set fire burns at the start."""
    spreading = True
    while spreading:
        spreading = False
        for e, need in needs:
            if e & ~fire and size(e & fire) >= need:
                fire |= e
                spreading = True
    return fire


def lazy_burning_number(n, edges, p):
    needs = with_needs(edges, p)
    for k in range(1, n + 1):
        for chosen in combinations(range(n), k):
            if burn(sum(1 << v for v in chosen), needs) == (1 << n) - 1:
                return k


def burning_number(n, edges, p):
    """The game: in every round one new vertex is chosen, and the fire spreads one step."""
    needs = with_needs(edges, p)
    states, rounds = {0}, 0
    while (1 << n) - 1 not in states:
        rounds += 1
        following = set()
        for fire in states:
            spread = fire
            for e, need in needs:
                if size(e & fire) >= need:
                    spread |= e
            for v in range(n):
                if not fire >> v & 1:
                    following.add(spread | 1 << v)
        states = following
    return rounds


# ------------------------------------------------------------------ Theorem 1.1
def maximum(p, n):
    """The number in Theorem 1.1."""
    if p <= Fraction(1, 2):
        return ceil(Fraction(n, floor(1 / p)))
    r = ceil(2 / (1 - p)) - 1
    return n - ceil(Fraction(n - 1, r - 1))


def edge_sequences(n):
    """Hypergraphs with n vertices whose edges can be ordered so that every edge after the first meets the
    union of the earlier ones and has a new vertex. Every connected hypergraph contains one of these with
    the same vertices (up to the names), and more edges can only make the lazy burning number smaller."""
    def add(j, edges):
        if j == n:
            yield tuple(sorted(edges))
            return
        for new in range(1, n - j + 1):
            for old in range(1, 1 << j):
                yield from add(j + new, edges + [old | ((1 << new) - 1) << j])
    for first in range(2, n + 1):
        yield from add(first, [(1 << first) - 1])


def check_theorem():
    for n in range(2, 7):
        hypergraphs = sorted(set(edge_sequences(n)))
        # all numbers ceil(p s) with s <= n are constant for p between two neighbors in this list
        proportions = sorted({Fraction(a, s) for s in range(2, n + 1) for a in range(1, s)})
        failures = []
        for p in proportions:
            allowed = [h for h in hypergraphs if all(ceil(p * size(e)) < size(e) for e in h)]
            largest = max(lazy_burning_number(n, h, p) for h in allowed)
            assert largest == maximum(p, n), (n, p, largest)
            if largest > ceil(p * n):
                failures.append(str(p))
        say("Theorem 1.1 for n = %d: %d hypergraphs, %d proportions; larger than ceil(pn) for p ="
            % (n, len(hypergraphs), len(proportions)), ", ".join(failures) or "none")
        assert failures == (["2/5"] if n == 5 else [])


def extremal(p, n):
    """The hypergraph in the last part of the proof of Theorem 1.1."""
    if p <= Fraction(1, 2):
        m = floor(1 / p)
        k = (n - 1) // m
        edges = [((1 << m + 1) - 1) << i * m for i in range(k)]
        return edges + [1 | 1 << v for v in range(k * m + 1, n)]
    r = ceil(2 / (1 - p)) - 1
    if n <= r:
        return [(1 << n) - 1]
    k = ceil(Fraction(n - 1, r - 1))
    return [((1 << r) - 1) << i * (r - 1) for i in range(k - 1)] + [((1 << r) - 1) << n - r]


def check_extremal():
    tested = 0
    for p in (Fraction(1, 5), Fraction(2, 9), Fraction(3, 10), Fraction(1, 3), Fraction(2, 5), Fraction(1, 2),
              Fraction(4, 7), Fraction(3, 5), Fraction(2, 3), Fraction(3, 4), Fraction(4, 5)):
        for n in range(2, 12):
            if n * (1 - p) < 1:
                continue
            h = extremal(p, n)
            assert all(ceil(p * size(e)) < size(e) for e in h)
            assert lazy_burning_number(n, h, p) == maximum(p, n), (p, n)
            tested += 1
    say("extremal hypergraphs of Theorem 1.1:", tested, "pairs p, n with n <= 11")
    row = []
    for p in (Fraction(3, 10), Fraction(2, 5), Fraction(4, 7), Fraction(3, 5), Fraction(2, 3), Fraction(3, 4), Fraction(4, 5)):
        n = next(n for n in range(2, 1000) if n * (1 - p) >= 1 and maximum(p, n) > ceil(p * n))
        row.append((str(p), n, maximum(p, n), ceil(p * n)))
    say("first n with a counterexample, largest value, ceil(pn):", row)
    assert row == [("3/10", 10, 4, 3), ("2/5", 5, 3, 2), ("4/7", 7, 5, 4), ("3/5", 10, 7, 6), ("2/3", 9, 7, 6),
                   ("3/4", 12, 10, 9), ("4/5", 15, 13, 12)]


# ------------------------------------------------------------------ the small examples
def check_small_examples():
    two_triples = [0b00111, 0b11100]
    assert lazy_burning_number(5, two_triples, Fraction(2, 5)) == 3
    say("two triples with a common vertex, p = 2/5: lazy burning number 3, conjectured at most", ceil(Fraction(2, 5) * 5))
    h = [0b0011, 0b1111]
    values = [(lazy_burning_number(4, h, p), burning_number(4, h, p)) for p in (Fraction(1, 4), Fraction(1, 2))]
    assert values == [(1, 2), (1, 3)]
    say("edges {1,2} and {1,2,3,4}: (lazy burning number, burning number) for p = 1/4 and p = 1/2:", values)
    row = []
    for n in range(3, 15):
        h = [3 << i for i in range(n - 1)] + [(1 << n) - 1]
        low, half = Fraction(1, n), Fraction(1, 2)
        assert lazy_burning_number(n, h, low) == lazy_burning_number(n, h, half) == 1
        assert burning_number(n, h, low) == 2
        b = burning_number(n, h, half)
        assert 2 * b * b >= n
        row.append(b)
    say("path with n vertices and one edge with all of them, burning numbers for p = 1/2, n = 3 to 14:", row)


# ------------------------------------------------------------------ designs, original rule
def is_design(blocks, points, k, lam):
    pairs = Counter(q for b in blocks for q in combinations(sorted(b), 2))
    n = len(points)
    return (all(len(b) == k and b <= points for b in blocks) and len(pairs) == n * (n - 1) // 2
            and set(pairs.values()) == {lam})


def third_points(blocks):
    """For every ordered pair of points the third points of the triples that contain it."""
    table = {}
    for b in blocks:
        for x in b:
            for y in b - {x}:
                table.setdefault((x, y), set()).update(b - {x, y})
    return table


def generated(start, table):
    """The points that burn in the end: two burning points of a triple set fire to the third one."""
    fire, queue = set(), list(start)
    while queue:
        x = queue.pop()
        if x not in fire:
            for y in fire:
                queue.extend(table[x, y] - fire)
            fire.add(x)
    return fire


def lazy_number(points, blocks):
    table = third_points(blocks)
    for k in range(1, len(points) + 1):
        for start in combinations(sorted(points), k):
            if len(generated(start, table)) == len(points):
                return k


def automorphisms_sts(points, blocks):
    """Number of automorphisms of a Steiner triple system. An automorphism is known as soon as the images of
    generating points are known; all choices are tried, and a contradiction stops a choice early."""
    table = {pair: next(iter(z)) for pair, z in third_points(blocks).items()}
    wide = third_points(blocks)
    points = sorted(points)
    base = []
    while len(generated(base, wide)) < len(points):
        inside = generated(base, wide)
        base.append(max((x for x in points if x not in inside), key=lambda x: len(generated(base + [x], wide))))

    def extend(image, x, y):
        image, used, queue = dict(image), set(image.values()), [(x, y)]
        while queue:
            x, y = queue.pop()
            if x in image:
                if image[x] != y:
                    return None
                continue
            if y in used:
                return None
            for u, v in image.items():
                queue.append((table[x, u], table[y, v]))
            image[x] = y
            used.add(y)
        return image

    def count(i, image):
        if i == len(base):
            return 1 if len(image) == len(points) else 0
        total = 0
        for y in points:
            if y not in image.values():
                longer = extend(image, base[i], y)
                if longer is not None:
                    total += count(i + 1, longer)
        return total

    return count(0, {})


def automorphisms_of_lines(points, lines):
    """Number of automorphisms of a linear space, by trying images point by point."""
    line = {(x, y): b for b in lines for x in b for y in b if x != y}
    points = sorted(points)
    order = points[:1]
    while len(order) < len(points):
        rest = [x for x in points if x not in order]
        order.append(max(rest, key=lambda x: (len(order) - len({line[x, y] for y in order}), -x)))
    image, total = {}, 0

    def place(i):
        nonlocal total
        if i == len(order):
            total += 1
            return
        x = order[i]
        # lines through x and two or more points that have images: their images must contain the image of x
        through = {}
        for y in order[:i]:
            through.setdefault(line[x, y], []).append(image[y])
        candidates = set(points) - set(image.values())
        for ends in through.values():
            if len(ends) > 1:
                candidates &= line[ends[0], ends[1]]
        for z in candidates:
            targets = {line[z, ends[0]] for ends in through.values()}
            if len(targets) == len(through) and all(set(ends) <= line[z, ends[0]] for ends in through.values()):
                image[x] = z
                place(i + 1)
                del image[x]

    place(0)
    return total


# ------------------------------------------------------------------ the designs of the paper
def netto_31():
    squares = {x * x % 31 for x in range(1, 31)}
    return {frozenset((x, y, (x + 6 * (y - x)) % 31)) for x in range(31) for y in range(31) if (y - x) % 31 in squares}


def twisted_31(sigma):
    """The points 1, ..., 31 are the nonzero vectors of F_2^5 in binary, the sum is the exclusive or; a, b, c are
    1, 2, 3, and the coset C_i consists of 4i, 4i+1, 4i+2, 4i+3. sigma[i] is a permutation of {1, 2, 3}."""
    blocks = {frozenset((1, 2, 3))}
    for i in range(1, 8):
        for x in range(4 * i, 4 * i + 4):
            for u in (1, 2, 3):
                blocks.add(frozenset((u, x, x ^ sigma[i][u])))
            for y in range(4, 32):
                if y // 4 != i:
                    blocks.add(frozenset((x, y, x ^ y)))
    return blocks


SAME = {1: 1, 2: 2, 3: 3}
SIGMA = {1: {1: 2, 2: 1, 3: 3}, 2: {1: 1, 2: 3, 3: 2}, 3: {1: 2, 2: 3, 3: 1}, 4: SAME, 5: SAME, 6: SAME, 7: SAME}


def field_25():
    """F_25 = F_5[w] with w^2 = w - 1; the element a + bw has the number 5a + b."""
    def mul(x, y):
        (a, b), (c, d) = divmod(x, 5), divmod(y, 5)
        return (a * c - b * d) % 5 * 5 + (a * d + b * c + b * d) % 5

    def lin(x, y, s):
        return (x // 5 + s * (y // 5)) % 5 * 5 + (x + s * y) % 5
    return mul, lin


def designs():
    d13 = [frozenset((i + x) % 13 for x in b) for b in ((0, 1, 4), (0, 2, 7)) for i in range(13)]
    old = [frozenset(b) for b in ((0, 1, 4), (0, 2, 7), (1, 7, 9), (2, 4, 9))]
    new = [frozenset(b) for b in ((0, 1, 7), (0, 2, 4), (1, 4, 9), (2, 7, 9))]
    assert all(b in d13 for b in old)
    switched = [b for b in d13 if b not in old] + new
    h13 = sorted({frozenset((x, y, (x + 4 * (y - x)) % 13)) for x in range(13) for y in range(13) if x != y}, key=sorted)
    plane = {frozenset((i + x) % 13 for x in (0, 1, 3, 9)) for i in range(13)}
    mul, lin = field_25()
    h25 = {frozenset((x, y, lin(x, mul(1, lin(y, x, -1)), 1))) for x in range(25) for y in range(25) if x != y}
    s25 = {frozenset((i + m * x) % 5 * 5 + (j + m * y) % 5 for x, y in ((0, 0), (1, 0), (0, 1), (4, 4)))
           for m in (1, 2) for i in range(5) for j in range(5)}
    lists = {"H31": netto_31(), "G31": twisted_31(SIGMA), "D13": d13, "double D13": d13 + d13, "H13": h13,
             "PG(2,3)": plane, "G13": [frozenset(t) for b in plane for t in combinations(b, 3)],
             "D13 and switched D13": d13 + switched, "H25": h25, "S25": s25,
             "G25": [frozenset(t) for b in s25 for t in combinations(b, 3)]}
    return {name: sorted(blocks, key=sorted) for name, blocks in lists.items()}


def check_31(lists):
    h, g = lists["H31"], lists["G31"]
    points = frozenset(range(31))
    assert is_design(h, points, 3, 1) and lazy_number(points, h) == 3
    squares = {x * x % 31 for x in range(1, 31)}
    block_set = set(h)
    maps = 0
    for a in squares:
        for b in range(31):
            assert {frozenset((a * x + b) % 31 for x in block) for block in h} == block_set
            maps += 1
    # the list of blocks in the proof: each has two points that burn already and one new point
    fire = {0, 1, 2}
    for block in ((0, 1, 6), (1, 2, 7), (0, 2, 12), (0, 7, 11), (1, 12, 8), (2, 6, 26), (0, 8, 17), (0, 26, 25), (2, 8, 3),
                  (1, 11, 30), (6, 8, 18), (0, 3, 16), (0, 30, 5)):
        assert frozenset(block) in block_set and set(block[:2]) <= fire and block[2] not in fire
        fire.add(block[2])
    assert len(fire) == 16
    say("H: Steiner triple system with 31 points, lazy burning number 3,", maps, "automorphisms x -> ax + b")
    assert automorphisms_sts(points, h) == 465
    points = frozenset(range(1, 32))
    assert is_design(g, points, 3, 1)
    table = third_points(g)
    sizes = Counter(len(generated(t, table)) for t in combinations(points, 3))
    assert max(sizes) < 31
    assert any(len(generated(t, table)) == 31 for t in combinations(points, 4))
    say("G: Steiner triple system with 31 points; numbers of points generated by three points:", dict(sorted(sizes.items())))
    order = automorphisms_sts(points, g)
    say("G: lazy burning number 4, automorphisms:", order, " H: automorphisms: 465")
    assert order == 256
    for vector_space in (twisted_31({i: SAME for i in range(1, 8)}),):
        assert len(set(g) - vector_space) == 14 and lazy_number(points, vector_space) == 5


def check_lambda_2(lists):
    p13, p25 = frozenset(range(13)), frozenset(range(25))
    # 25 points, no repeated blocks
    h, g, s = lists["H25"], lists["G25"], lists["S25"]
    assert is_design(h, p25, 3, 2) and is_design(g, p25, 3, 2) and is_design(s, p25, 4, 1)
    assert len(set(h)) == len(set(g)) == 200
    assert (lazy_number(p25, h), lazy_number(p25, g)) == (2, 3)
    mul, lin = field_25()
    blocks, maps = set(h), set()
    for a in range(1, 25):
        for b in range(25):
            for power in (1, 5):
                image = []
                for x in range(25):
                    y = 5
                    for _ in range(power):
                        y = mul(y, x)
                    image.append(lin(mul(a, y), b, 1))
                assert {frozenset(image[x] for x in t) for t in h} == blocks
                maps.add(tuple(image))
    assert len(maps) == 1200
    order = automorphisms_of_lines(p25, s)
    assert order == 150
    say("25 points: lazy burning numbers 2 and 3, automorphisms at least 1200 and exactly", order)
    # 13 points, automorphisms are permutations of the points
    d, dd, h = lists["D13"], lists["double D13"], lists["H13"]
    assert is_design(d, p13, 3, 1) and is_design(dd, p13, 3, 2) and is_design(h, p13, 3, 2) and len(set(h)) == 52
    assert (lazy_number(p13, h), lazy_number(p13, dd)) == (2, 3)
    maps = {tuple((a * x + b) % 13 for x in range(13)) for a in range(1, 13) for b in range(13)}
    assert len(maps) == 156 and all({frozenset(f[x] for x in t) for t in h} == set(h) for f in maps)
    order = automorphisms_sts(p13, d)
    assert order == 39
    say("13 points, permutations of the points: lazy burning numbers 2 and 3, automorphisms at least 156 and exactly", order)
    # 13 points, copies of repeated blocks can change places
    plane, g, h = lists["PG(2,3)"], lists["G13"], lists["D13 and switched D13"]
    assert is_design(plane, p13, 4, 1) and is_design(g, p13, 3, 2) and is_design(h, p13, 3, 2) and len(set(g)) == 52
    assert (lazy_number(p13, h), lazy_number(p13, g)) == (2, 3)
    twice = sum(1 for m in Counter(h).values() if m == 2)
    order = automorphisms_of_lines(p13, plane)
    assert twice == 22 and order == 5616
    say("13 points, repeated blocks counted: lazy burning numbers 2 and 3, automorphisms at least 2^%d and exactly" % twice, order)


def main():
    lists = designs()
    if len(sys.argv) == 3 and sys.argv[1] == "--write":
        with open(sys.argv[2], "w") as f:
            f.write("{\n" + ",\n".join('"%s": %s' % (name, json.dumps([sorted(b) for b in blocks]))
                                       for name, blocks in lists.items()) + "\n}\n")
        return
    check_small_examples()
    check_theorem()
    check_extremal()
    check_31(lists)
    check_lambda_2(lists)
    print("CONFIRMED")


main()
