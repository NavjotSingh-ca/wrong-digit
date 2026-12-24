"""Finds the same table written in two ways: the numbers around a spot are equal in two packages, the number itself is off by a slip.
   python3 compare.py FOLDER_WITH_JSONL found.json [tables.bin]"""
import array, collections, glob, hashlib, json, struct, sys
import numpy as np

def pack(t):
    d, e = t.split("e")
    return int(d) * 512 + int(e) + 250

def unpack(v):
    return str(int(v) // 512), int(v) % 512 - 250

def text(v):
    return "%se%d" % unpack(v)

def value(v):
    d, e = unpack(v)
    return float(f"0.{d}e{e}")

def slip(x, y):
    """what a slip of the hand would explain the difference between two numbers, if any"""
    (s, e), (t, f) = unpack(x), unpack(y)
    if s == t:
        return "power of ten"
    if len(s) > len(t):
        s, t, e, f = t, s, f, e
    if len(s) < 4:
        return None
    same = 0
    while same < len(s) and s[same] == t[same]:
        same += 1
    if e == f:
        if same == len(s) or abs(int(s) - int(t[: len(s)])) <= 1:
            return None  # shorter, or rounded in another way
        if len(s) == len(t):
            other = [i for i in range(len(s)) if s[i] != t[i]]
            if len(other) == 1:
                return "one digit" if other[0] < 13 else None
            if len(other) == 2 and other[1] == other[0] + 1 and s[other[0]] == t[other[1]] and s[other[1]] == t[other[0]]:
                return "two digits swapped"
    if len(t) == len(s) + 1 and same < 13 and s[same:] == t[same + 1 :]:
        return "digit missing or added"
    return None

files, owners, ids = [], collections.defaultdict(set), {}
numbers, lines, starts = array.array("q"), array.array("i"), [0]
have = set()
for path in sorted(glob.glob(sys.argv[1] + "/**/*.jsonl", recursive=True)):
    for row in open(path):
        kind, name, version, rows = json.loads(row)
        who = ids.setdefault((kind, name, version), len(ids))
        for r in rows:
            owners[r[1]].add(who)
            if len(r) > 2 and r[1] not in have:
                have.add(r[1])
                files.append((who, r[0], r[1]))
                numbers.extend(map(pack, r[2]))
                lines.extend(r[3])
                starts.append(len(numbers))
names = {v: k for k, v in ids.items()}
a, ln, starts = np.frombuffer(numbers, dtype=np.int64), np.frombuffer(lines, dtype=np.int32), np.array(starts)
file = np.repeat(np.arange(len(files), dtype=np.int32), np.diff(starts))
total = len(a)
print(f"{len(ids)} packages, {len(files)} different files, {total} numbers", file=sys.stderr)
MIX = [np.uint64(x) for x in (0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9, 0x27D4EB2F165667C5, 0x85EBCA77C2B2AE63, 0xFF51AFD7ED558CCD)]
UP, SHIFT = np.uint64(0x9FB21C651E98DF25), np.uint64(29)

def near(offsets):
    """a key made of the numbers at these distances, for every spot where they exist and differ from each other"""
    key, ok = np.zeros(total, dtype=np.uint64), np.ones(total, dtype=bool)
    with np.errstate(over="ignore"):
        for m, o in zip(MIX, offsets):
            r = np.roll(a, -o)
            key = (key ^ (r.astype(np.uint64) * m)) * UP
            key ^= key >> SHIFT
            ok &= np.roll(file, -o) == file
    for o, p in zip(offsets, offsets[1:]):
        ok &= np.roll(a, -o) != np.roll(a, -p)
    ok[: max(0, -min(offsets))] = False
    ok[total - max(0, max(offsets)) :] = False
    return key, ok

pairs, known = collections.defaultdict(list), {}
for offsets in ((-3, -2, -1, 1, 2, 3), (-5, -4, -3, -2, -1), (1, 2, 3, 4, 5)):
    key, ok = near(offsets)
    at = np.flatnonzero(ok)
    at = at[np.lexsort((a[at], key[at]))]
    k, m = key[at], a[at]
    first = np.flatnonzero(np.r_[True, k[1:] != k[:-1]])
    last = np.r_[first[1:], len(k)]
    two = np.unique(np.searchsorted(first, np.flatnonzero((k[1:] == k[:-1]) & (m[1:] != m[:-1])), "right") - 1)
    print(offsets, len(two), "spots with two readings", file=sys.stderr)
    for g in two:
        if last[g] - first[g] > 4000:
            continue
        reading = collections.defaultdict(list)
        for j in at[first[g] : last[g]]:
            reading[int(a[j])].append(int(j))
        if len(reading) > 12:
            continue
        order = sorted(reading, key=lambda v: -len({file[j] for j in reading[v]}))
        for i, x in enumerate(order):
            for y in order[i + 1 :]:
                why = slip(x, y)
                if why:
                    pairs[(x, y, why)].append((reading[x][:8], reading[y][:8]))
    if len(offsets) == 6 and len(sys.argv) > 3:  # tables that many packages agree on, for the checking tool
        spread = last - first
        for g in np.flatnonzero(spread >= 4):
            js = at[first[g] : last[g]]
            v, n = np.unique(a[js], return_counts=True)
            best = int(v[n.argmax()])
            if len(unpack(best)[0]) < 4:
                continue
            who = set().union(*(owners[files[file[j]][2]] for j in js if a[j] == best))
            rest = set().union(*(owners[files[file[j]][2]] for j in js if a[j] != best)) - who
            if len(who) >= 4 and len(rest) <= 1 + len(who) // 20:
                j = int(js[a[js] == best][0])
                known["|".join(text(a[j + o]) for o in offsets)] = (value(best), min(len(who), 255))
    del key, ok, at, k, m, first, last

def side(js):
    return set().union(*(owners[files[file[j]][2]] for j in js))

def agree(i, j):
    """how many numbers in a row are the same around both spots"""
    n = 0
    for step in (-1, 1):
        x, y, miss = i + step, j + step, 0
        while 0 <= x < total and 0 <= y < total and file[x] == file[i] and file[y] == file[j] and n < 200:
            if a[x] == a[y]:
                n += 1
            else:
                miss += 1
                if miss > 1:
                    break
            x += step
            y += step
    return n

found = []
for (x, y, why), spots in pairs.items():
    X, Y = set(), set()
    for p, q in spots:
        X |= side(p)
        Y |= side(q)
    if not (X - Y) and not (Y - X):
        continue
    best, bi, bj = max((agree(i, j), i, j) for p, q in spots[:6] for i in p[:3] for j in q[:3])
    if best < 5:
        continue
    if len(Y) > len(X):
        x, y, X, Y, bi, bj = y, x, Y, X, bj, bi
    place = lambda j: [":".join(names[files[file[j]][0]][:2]), names[files[file[j]][0]][2], files[file[j]][1], int(ln[j])]
    u, v = value(x), value(y)
    found.append(dict(same=best, why=why, off=abs(u - v) / max(u, v), a=u, b=v, na=len(X), nb=len(Y), at=place(bi), bt=place(bj),
                      A=sorted(":".join(names[w][:2]) for w in X)[:15], B=sorted(":".join(names[w][:2]) for w in Y)[:15]))
found.sort(key=lambda f: (-min(f["na"], 6), -f["same"]))
json.dump(found, open(sys.argv[2], "w"), indent=0)
print(len(found), "disagreements,", len(known), "agreed spots", file=sys.stderr)
if len(sys.argv) > 3:
    rows = sorted((hashlib.sha1(k.encode()).digest()[:6], v, n) for k, (v, n) in known.items())
    open(sys.argv[3], "wb").write(b"".join(struct.pack("<6sdB", *r) for r in rows))
