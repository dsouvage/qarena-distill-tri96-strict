"""Independent full-table audit. Usage: python -I -B strict_classes.py through48.utspace length50.utspace"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from struct import Struct
from sys import argv
from time import perf_counter

if not __debug__:
    raise RuntimeError("Use Python without -O.")

TOTAL = {16: 1, 24: 1, 28: 2, 30: 1, 32: 10, 34: 1, 36: 16, 38: 8, 40: 110,
         42: 86, 44: 863, 46: 2403, 48: 28875, 50: 304611}
DIGESTS = ["ea1e61e3045bbfe6e605bdf4699b08499ffc0106393e11bf1a95039bbc77ac47",
           "465f35e7410ddac3e8139d3ecf7d01081bfa6c6b293b3c202186dd67af7c9dc6"]


def sectors(path, digest):
    header = Struct("<8sBBHQQI")
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == digest
    pos = 0
    starts = Counter()
    while pos < len(raw):
        tag, codec, d, n, offset, count, size = header.unpack_from(raw, pos)
        assert tag == b"UTSPACE1" and codec == 2 and (1 << d) == size * 8
        assert offset == starts[n, d]
        starts[n, d] += count
        pos += header.size
        block = raw[pos:pos+count*size]
        pos += len(block)
        assert len(block) == count*size
        yield n, d, offset, count, size, block
    assert pos == len(raw)


def unpack(bitmap):
    result = []
    while bitmap:
        low = bitmap & -bitmap
        result.append(low.bit_length() - 1)
        bitmap ^= low
    return result


def validate(bitmap, S, n, d, moments):
    assert len(S) == n
    assert not any((bitmap & mask).bit_count() & 1 for mask in moments)
    basis = [0] * d
    for x in S[1:]:
        t = x ^ S[0]
        while t:
            pivot = t.bit_length() - 1
            if not basis[pivot]:
                basis[pivot] = t
                break
            t ^= basis[pivot]
    assert all(basis)


def masks(d):
    linear = [sum(1 << x for x in range(2**d) if x >> i & 1) for i in range(d)]
    return linear + [x & y for x, y in combinations(linear, 2)] + [
        x & y & z for x, y, z in combinations(linear, 3)]


def initial_classes(path, digest, totals, started):
    classes = defaultdict(list)
    for n, d, first, count, size, block in sectors(path, digest):
        moments = masks(d)
        for i in range(count):
            raw = block[i*size:(i+1)*size]
            bitmap = int.from_bytes(raw, "little")
            S = unpack(bitmap)
            validate(bitmap, S, n, d, moments)
            totals[n] += 1
            mult = Counter(x ^ y for x, y in combinations(S, 2))
            spectrum = Counter(mult.values())
            key = (n, d, tuple(spectrum[j] for j in range(1, max(spectrum) + 1)))
            classes[key].append((first+i, raw))
        print(f"Validated c={n} d={d} count={count} total={sum(totals.values())} elapsed={perf_counter()-started:.1f}s", flush=True)
    return classes


def collision_groups(classes):
    groups = [g for g in classes.values() if len(g) > 1]
    print("Collision groups", len(groups), "members", sum(map(len, groups)),
          "largest", max(map(len, groups), default=0), flush=True)
    return groups


# Each following invariant is unchanged by an affine equivalence.
# The first records, for every support point, its pair multiplicities.
def incident(S):
    mu = Counter(x ^ y for x, y in combinations(S, 2))
    return b"".join(sorted(bytes(sorted(mu[x ^ y] for x in S)) for y in S))


def words(S):
    rows = [sum(((x >> j) & 1) << i for i, x in enumerate(S)) for j in range(max(S).bit_length())]
    result = [0, (1 << len(S)) - 1]
    for row in rows:
        result += [x ^ row for x in result]
    return result


# All weights of affine functions restricted to S.
def spectral(S):
    return bytes(sorted(x.bit_count() for x in words(S)))


# As for support points, but over every point of the ambient affine span.
def shifts(S):
    D = range(1 << max(S).bit_length())
    mult = Counter(x ^ y for x, y in combinations(S, 2))
    mu = [mult[x] for x in D]
    return tuple(sorted(bytes(sorted(mu[x ^ v] for x in S)) for v in D))


# Each hyperplane cuts a subset, whose own difference counts are invariant.
def halfspaces(S):
    def features(indices):
        pts = [S[i] for i in unpack(indices)]
        mu = Counter(x ^ y for x, y in combinations(pts, 2))
        return bytes(sorted(mu.values()))
    return tuple(sorted(features(t) for t in words(S) if t.bit_count() <= len(S) // 2))


# Rank of all degree <= 2 evaluations. Affine substitution preserves this space.
def quadratic(S):
    basis = {}
    rows = [sum(((x >> j) & 1) << i for i, x in enumerate(S)) for j in range(max(S).bit_length())]
    for t in [(1 << len(S))-1, *rows, *(x & y for x, y in combinations(rows, 2))]:
        while t and t.bit_length() in basis:
            t ^= basis[t.bit_length()]
        if t:
            basis[t.bit_length()] = t
    return len(basis)


def refine(groups, invariant):
    unresolved = []
    for group in groups:
        buckets = defaultdict(list)
        for j, raw in group:
            S = unpack(int.from_bytes(raw, "little"))
            buckets[invariant(S)].append((j, raw))
        unresolved.extend(group for group in buckets.values() if len(group) > 1)
    print(invariant.__name__, "unresolved groups", len(unresolved),
          "members", sum(map(len, unresolved)), "largest", max(map(len, unresolved), default=0), flush=True)
    return unresolved


def main():
    assert len(argv) == 3
    counts = Counter()
    started = perf_counter()
    chosen = bytearray()
    for path, digest in zip(argv[1:], DIGESTS):
        classes = initial_classes(path, digest, counts, started)
        groups = collision_groups(classes)
        del classes
        for invariant in (incident, spectral, quadratic, shifts, halfspaces):
            groups = refine(groups, invariant)
        assert not groups, "Affine-invariant separation failed"
        for n, d, first, count, size, block in sectors(path, digest):
            if (n == 48 and d >= 10) or (n == 50 and d >= 11):
                chosen.extend(Struct("<8sBBHQQI").pack(b"UTSPACE1", 2, d, n, first, count, size))
                chosen.extend(block)
    assert sha256(chosen).hexdigest() == "2d530f72e98116e95364df3206d7dd7756c8399e8efaacbdb3c2431e5a42abb9"
    assert counts == TOTAL and sum(counts.values()) == 336988
    print("Verified 336,988 valid, pairwise inequivalent supports and the selected sectors.", flush=True)


if __name__ == "__main__":
    main()
