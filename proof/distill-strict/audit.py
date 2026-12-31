"""Check punctures by marking all parallelograms on original supports.

Default: included sectors selected by the minimum n and rank in the paper.
Optional full scan: supply the two uncompressed concatenations in README.md.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import struct
import sys


def load(path, digest):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == digest
    i = 0
    starts = Counter()
    while i < len(data):
        assert data[i : i + 9] == b"UTSPACE1\x02"
        d, n, first, count, size = struct.unpack_from("<BHQQI", data, i + 9)
        assert first == starts[n, d] and size * 8 == 2**d
        starts[n, d] += count
        i += 32
        for j in range(count):
            chunk = data[i : i + size]
            assert len(chunk) == size
            S = [8 * t + bit for t, b in enumerate(chunk) if b for bit in range(8) if b >> bit & 1]
            assert len(S) == n
            yield n, d, j + first, S
            i += size
    assert i == len(data)


def single(S):
    seen = {}
    excluded = set()
    for x, y in combinations(S, 2):
        u = x ^ y
        if u in seen:
            excluded.update(seen[u])
            excluded.add(x)
            excluded.add(y)
        else:
            seen[u] = (x, y)
    return set(S) - excluded


def test_single(S, p, d):
    Y = [x ^ p for x in S if x != p]
    two = {x ^ y for x, y in combinations(Y, 2)}
    outside = set(range(1, 2**d)) - two
    assert all(any(x ^ z in two for x in two) for z in outside)


def four(S):
    # Eliminate both endpoints of each repeated pair direction.
    edges = {a: set(S[i + 1 :]) for i, a in enumerate(S)}
    seen = {}
    for a, b in combinations(S, 2):
        x = a ^ b
        if x in seen:
            u, v = seen[x]
            edges[u].discard(v)
            edges[a].discard(b)
        else:
            seen[x] = a, b
    for a in S:
        for b in edges[a]:
            for c in edges[b]:
                if c not in edges[a]:
                    continue
                for e in edges[c]:
                    if e in edges[a] and e in edges[b] and a ^ b ^ c ^ e not in seen:
                        yield a, b, c, e


def test_four(S, P, d):
    rows = []
    for x in P[1:]:
        v = x ^ P[0]
        for bit, row in rows:
            if v & bit:
                v ^= row
        assert v
        rows.append((v & -v, v))
    labels = []
    for x in S:
        if x in P:
            continue
        v = x ^ P[0]
        for bit, row in rows:
            if v & bit:
                v ^= row
        labels.append(v)
    assert len(set(labels)) == len(labels) and 0 not in labels
    assert len({x ^ y for x, y in combinations(labels, 2)}) == 2 ** (d - 3) - 1


def audit():
    if len(sys.argv) == 1:
        jobs = [
            (
                Path(__file__).with_name("tables.utspace"),
                "2d530f72e98116e95364df3206d7dd7756c8399e8efaacbdb3c2431e5a42abb9",
            )
        ]
        expected = 7227
    elif len(sys.argv) == 3:
        jobs = [
            (sys.argv[1], "ea1e61e3045bbfe6e605bdf4699b08499ffc0106393e11bf1a95039bbc77ac47"),
            (sys.argv[2], "465f35e7410ddac3e8139d3ecf7d01081bfa6c6b293b3c202186dd67af7c9dc6"),
        ]
        expected = 336988
    else:
        sys.exit("Usage: python -I -B audit.py [through48.utspace length50.utspace]")
    count = 0
    fours = Counter()
    ones = []
    for path, digest in jobs:
        for n, d, j, S in load(path, digest):
            count += 1
            if n <= 48:
                for P in four(S):
                    test_four(S, P, d)
                    fours[n, d, j] += 1
            for p in sorted(single(S)):
                test_single(S, p, d)
                ones.append((n, d, j, p))
        print("Supports processed", count, flush=True)
    assert count == expected
    assert ones == [(50, 11, 521, 553), (50, 12, 36, 80), (50, 13, 0, 162)]
    assert len(fours) == 16 and sum(fours.values()) == 8648
    assert {(c, d) for c, d, _ in fours} == {(48, 10)}
    print("Four-point counts by catalogue index", sorted((i, v) for (_, _, i), v in fours.items()))
    print("Single-point survivors", ones)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python without optimization.")
    audit()
