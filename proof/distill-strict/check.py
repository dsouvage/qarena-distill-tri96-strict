"""Two exact one-round T distillation scores, Python 3.10+.

The package uses the indicated sectors of Wills's published support catalogue.
See proof.md for why they suffice. All code here is an independent implementation.
"""

from collections import Counter
import ast
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
import json
import re
from math import comb
from pathlib import Path
from struct import Struct

if not __debug__:
    raise RuntimeError("Assertions are required. Use python -I -B check.py")

HERE = Path(__file__).resolve().parent
TABLE_HASH = "2d530f72e98116e95364df3206d7dd7756c8399e8efaacbdb3c2431e5a42abb9"
SECTORS = {
    (48, 10): 3890,
    (48, 11): 633,
    (48, 12): 85,
    (48, 13): 6,
    (48, 14): 1,
    (50, 11): 2415,
    (50, 12): 186,
    (50, 13): 11,
    (50, 14): 0,
}
PROTOCOLS = {
    4: (
        "carlossepulvedamonsalves-45.json",
        "81a0d026ca6402869d5510b8fe9f3495a637505d89064580a2723866b122d62c",
        44,
        11,
        1000,
        Q(
            0x2D4C6AF0D92AEB0371A533AC5B19E555F2E1A0D9DBF81E3C8D8000000000000000,
            0x3F0D157065519D4C706107D98E626DDD4D9C399E8078E28262D927253AB8A2479,
        ),
        Q(
            0x1B78C351F80684688ADA4B924C6BE2B8B10F12FED519FE5C9973E0A5CBFECF93E4B7F1D865670741F0D747F,
            0xBE7F7CBD5CA34B88DB90CE9A0BC62C6D32913C5CC8170F89A6626A95EC8BB73A0300EE7DE9FB8BDD589000000000,
        ),
    ),
    1: (
        "christopherhamilton_r-43.json",
        "694d9e62777af442f76378cc49c2cd10ba1cabbd834a25f8d6015ca00bd4d2d0",
        49,
        12,
        100,
        Q(
            0x4A71FBFA53ED7DDDA14147218E57048A34FEF3100000000,
            0xEDB0230276CD7CB12C113E78BE9D0825B37FE8FA55929,
        ),
        Q(
            0x2E05DA806BF6FC32F8713BB518DE310954565B89EF894CF1199A72C98D1309FE9CF,
            0xE4E29FD368F6DEAB19DEABA970251BD1DE6882E34E025C106D4BF9A8BDF5049020000000,
        ),
    ),
}


def support_records(data):
    """Only the public UTSPACE1 little-endian bitmap format is needed."""
    header = Struct("<8sBBHQQI")
    start = 0
    while start < len(data):
        tag, codec, d, c, first, count, width = header.unpack_from(data, start)
        assert tag == b"UTSPACE1" and codec == 2 and first == 0
        assert 4 <= d <= 14 and 8 * width == 2**d
        start += header.size
        block = data[start : start + count * width]
        assert len(block) == count * width
        start += len(block)
        yield (c, d), count, block
    assert start == len(data)


def supports(data):
    for (c, d), count, block in support_records(data):
        size = 2**d // 8
        for j in range(count):
            bits = int.from_bytes(block[j * size : (j + 1) * size], "little")
            points = []
            while bits:
                low = bits & -bits
                bits -= low
                points.append(low.bit_length() - 1)
            assert len(points) == c
            yield c, d, j, points


def verify_support(S, d):
    """Check affine spanning and the required parity sums through degree three."""
    rows = [(1 << len(S)) - 1]
    for j in range(d):
        rows.append(sum(((p >> j) & 1) << i for i, p in enumerate(S)))
    basis = {}
    for w in rows:
        assert w.bit_count() % 2 == 0
        while w and w.bit_length() in basis:
            w ^= basis[w.bit_length()]
        assert w
        basis[w.bit_length()] = w
    assert all((u & v).bit_count() % 2 == 0 for u, v in combinations(rows, 2))
    assert all((u & v & w).bit_count() % 2 == 0 for u, v, w in combinations(rows, 3))


def punctures(S, k):
    """T^4 needs six unique pair directions. T at distance five needs a star."""
    multiplicity = Counter(a ^ b for a, b in combinations(S, 2))
    if k == 1:
        for a in S:
            if all(multiplicity[x ^ a] == 1 for x in S if x != a):
                yield (a,)
        return

    higher = {x: set() for x in S}
    for x, y in combinations(S, 2):
        if multiplicity[x ^ y] == 1:
            higher[x].add(y)
    for a in S:
        for b in higher[a]:
            common = higher[a] & higher[b]
            for c in common:
                for e in common & higher[c]:
                    if multiplicity[a ^ b ^ c ^ e] == 0:
                        yield a, b, c, e


def span(xs):
    out = [0]
    for x in xs:
        out += [y ^ x for y in out]
    return out


def origin_excluded(S, P, d):
    a = P[0]
    if len(P) == 4:
        # The 44 physical points have distinct nonzero labels modulo E.
        E = span([a ^ b for b in P[1:]])
        assert len(set(E)) == 8
        labels = {min((x ^ a) ^ y for y in E) for x in S if x not in P}
        assert 0 not in labels and len(labels) == 44
        diffs = {x ^ y for x, y in combinations(labels, 2)}
        # Minimum-integer representatives are linear. Also check coverage
        # directly in the original ambient space, by expanding each coset.
        assert len({x ^ e for x in diffs for e in E} | set(E)) == 2**d
    else:
        Y = {x ^ a for x in S if x != a}
        pairs = {0} | {x ^ y for x, y in combinations(Y, 2)}
        covered = {x ^ y for x in pairs for y in pairs}
        assert len(covered) == 2**d


def direct(columns, events, rank, denominator):
    """Integer noise propagation without use of a character expansion."""
    mass = [1] + [0] * (2**rank - 1)
    for col in columns:
        mass = [(denominator - 1) * w + mass[t ^ col] for t, w in enumerate(mass)]
    assert sum(mass) == denominator ** len(columns)
    accepted = sum(mass[t] for t in events)
    n = len(columns)
    k = len(events).bit_length() - 1
    return Q(n * sum(mass), k * accepted), 1 - Q(mass[0], accepted), n, rank


def witness(k):
    name, digest, n, rank, den, cost, error = PROTOCOLS[k]
    data = (HERE / name).read_bytes()
    assert sha256(data).hexdigest() == digest
    art = json.loads(data)
    assert art["n"] == n and len(art["logical"]) == k
    bits = art["logical"] + art["stabilizers"]
    assert all(len(s) == n and set(s) <= {"0", "1"} for s in bits)
    rows = [int(s, 2) for s in bits]
    assert len(rows) == rank and len(set(span(rows))) == 2**rank
    assert all(x.bit_count() % 2 == (i < k) for i, x in enumerate(rows))
    assert all((x & y).bit_count() % 2 == 0 for x, y in combinations(rows, 2))
    assert all((x & y & z).bit_count() % 2 == 0 for x, y, z in combinations(rows, 3))
    cols = [sum(int(b) << j for j, b in enumerate(col)) for col in zip(*bits)]
    assert all(x >> k for x in cols) and len({x >> k for x in cols}) == n
    if k == 1:
        for x, y, z in combinations(cols, 3):
            assert x ^ y ^ z != 1
        for w, x, y, z in combinations(cols, 4):
            assert w ^ x ^ y ^ z != 1
    score = direct(cols, list(range(1 << k)), rank, den)
    assert score == (cost, error, n, rank) and 10**6 * error <= 1
    return score


def length_bound(k):
    _, _, n, _, den, target, _ = PROTOCOLS[k]
    m = n + 1
    p = Q(1, den)
    q = 1 - p
    upper = 1 - m * p * q ** (m - 1) - comb(m, 2) * p * p * q ** (m - 2)
    assert m / (k * upper) > target
    return upper


def masks(S, d):
    rows = [sum(((x >> j) & 1) << i for i, x in enumerate(S)) for j in range(d)]
    return span(rows)


def spectra(S, P, words):
    erased = sum(1 << S.index(x) for x in P)
    n = len(S) - len(P)
    full, stabilizers = [0] * (n + 1), [0] * (n + 1)
    for word in words:
        bits = word & erased
        weight = (word ^ bits).bit_count()
        full[weight] += 1
        full[n - weight] += 1
        if bits == 0:
            stabilizers[weight] += 1
        if bits == erased:
            stabilizers[n - weight] += 1
    assert sum(full) == 2 * len(words) == 2 ** len(P) * sum(stabilizers)
    return tuple(stabilizers), tuple(full)


def score_profile(hist, d, k):
    den = PROTOCOLS[k][4]
    z = Q(den - 2, den)
    A, B = [sum(v * z**w for w, v in enumerate(h) if v) / sum(h) for h in hist]
    n = len(hist[0]) - 1
    return n / (k * A), 1 - B / A, n, d + 1


def enumerate_profiles(data):
    profiles = Counter()
    representative = {}
    cases = Counter()
    for c, d, j, S in supports(data):
        verify_support(S, d)
        k = {48: 4, 50: 1}[c]
        candidates = list(punctures(S, k))
        if not candidates:
            continue
        words = masks(S, d)
        for P in candidates:
            origin_excluded(S, P, d)
            hist = spectra(S, P, words)
            profiles[hist] += 1
            representative.setdefault(hist, (c, d, j, S, P))
            cases[c, d, j] += 1
    return profiles, representative, cases


def match_lean(rows, k):
    """Bind the kernel-checked input spectra to this exact finite search."""
    src = (HERE / "Strict.lean").read_text(encoding="utf8")

    def sparse(hist):
        return tuple((w, count) for w, count in enumerate(hist) if count)

    def read(name):
        match = re.search(r"def " + name + r" := (?:a1 \+ )?poly \d+ \d+ \d+ (\[[^\]]+\])", src)
        assert match
        return tuple(ast.literal_eval(match[1]))

    all_stabilizers = {sparse(hist[0]) for *_, hist in rows}
    best_u, best_v = map(sparse, rows[0][-1])
    if k == 4:
        alternatives = ast.literal_eval(src.split("def competitors : List Hist := ")[1].split("def a1 :=")[0])
        assert len(alternatives) == 10
        assert all_stabilizers == {read("a4")} | {tuple(row) for row in alternatives}
        assert best_u == read("a4") and best_v == read("b4")
    else:
        assert all_stabilizers == {read("a1"), read("a1'"), read("a1''")}
        assert best_u == read("a1") and best_v == tuple(sorted(best_u + read("b1")))


def main():
    data = (HERE / "tables.utspace").read_bytes()
    assert sha256(data).hexdigest() == TABLE_HASH
    assert [(s, count) for s, count, _ in support_records(data)] == list(SECTORS.items())
    assert 999**2 + 1 < 10**6
    expected = {k: witness(k) for k in (4, 1)}
    for k in expected:
        print(k, "output(s), larger-length acceptance bound", float(length_bound(k)))

    profiles, examples, cases = enumerate_profiles(data)
    print("Supports checked", sum(SECTORS.values()))
    by_k = {1: [], 4: []}
    for hist, multiplicity in profiles.items():
        c, d, j, S, P = examples[hist]
        k = len(P)
        score = score_profile(hist, d, k)
        # Lift each point with an affine 1. The punctures span the accepted events.
        cols = [x | 1 << d for x in S if x not in P]
        events = span([x | 1 << d for x in P])
        assert score == direct(cols, events, d + 1, PROTOCOLS[k][4])
        by_k[k].append((score, multiplicity, d, j, hist))
    for k, (cells, choices, count, primary) in {4: (16, 8648, 19, 11), 1: (3, 3, 3, 3)}.items():
        rows = sorted(by_k[k])
        assert sum(1 for c, d, j in cases if c == PROTOCOLS[k][2] + k) == cells
        assert sum(q for _, q, _, _, _ in rows) == choices
        assert len(rows) == count and len({w[0][0] for w in rows}) == primary
        assert rows[0][0] == expected[k] and rows[0][0][0] < rows[1][0][0]
        assert all(q[0][1] <= Q(1, 10**6) for q in rows)
        match_lean(rows, k)
        print("k, d, index, multiplicity, cost, conditional error")
        for (cost, bad, n, rank), q, d, j, hist in rows:
            print(f"{k} {d} {j:4} {q:4} {float(cost):.12f} {float(bad):.12g}")
        print("Exact best matches", PROTOCOLS[k][0])
    print("All checks passed.")


if __name__ == "__main__":
    main()
