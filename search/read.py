"""Reads packages and keeps only the decimal numbers, in the order they are written. Nothing from a package is ever run.
   python3 read.py names.tsv PART PARTS out.jsonl"""
import hashlib, io, json, multiprocessing, re, resource, signal, sys, tarfile, time, urllib.error, urllib.parse, urllib.request, zipfile

AGENT = {"User-Agent": "wrong-digit (github.com/NavjotSingh-ca/wrong-digit)"}
CODE = tuple(".js .mjs .cjs .ts .py .pyx .pxd .pxi .c .h .cc .cpp .cxx .hpp .hh .f .f90 .f77 .for .f95 .rs .go .java .r .jl .cu .cl .glsl .m .inc".split())
ICONS = re.compile(r"icon|emoji|logo|svg|lucide|font|glyph", re.I)
NUMBER = re.compile(r"(?<![\w.$#])(?:(?:\d[\d_]*\.\d*|\.\d+)(?:[eEdD][+-]?\d+)?|\d+[eEdD][+-]?\d+)(?![\d.])")
DRAWING = re.compile(r"""(["'`])\s*[Mm]\s*-?[\d.][^"'`]*\1""")

def get(url, limit=25_000_000):
    for wait in (2, 5, 12, 30):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
                b, end = b"", time.time() + 120
                while time.time() < end and len(b) <= limit:
                    more = r.read(1_000_000)
                    if not more:
                        return b
                    b += more
                return None  # too big or too slow
        except urllib.error.HTTPError as e:
            if e.code in (403, 404, 410, 451):
                return None
        except Exception:
            pass
        time.sleep(wait)

def number(text):
    """'0.0283697094' becomes ('283697094', -1). At most 15 digits, rounded, because programs keep no more."""
    m = re.match(r"(\d*)\.?(\d*)(?:[eEdD]([+-]?\d+))?$", text.replace("_", ""))
    if not m:
        return None
    whole, part, power = m[1], m[2], int(m[3] or 0)
    digits = whole + part
    lead = len(digits) - len(digits.lstrip("0"))
    digits, place = digits[lead:], len(whole) - lead + power
    if len(digits) > 15:
        digits = str((int(digits[:16]) + 5) // 10)
        if len(digits) > 15:
            place += 1
    digits = digits.rstrip("0")
    return (digits, place) if len(digits) >= 3 and abs(place) < 250 else None

def where(kind, name):
    """version and address of the newest source of a package"""
    if kind == "npm":
        j = get("https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@") + "/latest", 5_000_000)
        return j and (json.loads(j)["version"], json.loads(j)["dist"]["tarball"])
    if kind == "pypi":
        j = get(f"https://pypi.org/pypi/{name}/json", 40_000_000)
        if j:
            j = json.loads(j)
            u = [x for x in j["urls"] if x["packagetype"] == "sdist"] or [x for x in j["urls"] if x["packagetype"] == "bdist_wheel"]
            return (j["info"]["version"], u[0]["url"]) if u else None
    if kind == "crate":
        n = name.lower()
        j = get("https://index.crates.io/" + {1: "1/", 2: "2/", 3: "3/" + n[0] + "/"}.get(len(n), n[:2] + "/" + n[2:4] + "/") + n)
        v = [x["vers"] for x in map(json.loads, (j or b"").decode().splitlines()) if not x["yanked"]]
        return (v[-1], f"https://static.crates.io/crates/{name}/{name}-{v[-1]}.crate") if v else None
    if kind == "cran":
        return name.split("_")[1], f"https://cloud.r-project.org/src/contrib/{name}.tar.gz"

def files(b):
    if b[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(b))
        for i in z.infolist():
            if i.filename.lower().endswith(CODE) and i.file_size < 3_000_000:
                yield i.filename, z.read(i)
    else:
        t = tarfile.open(fileobj=io.BytesIO(b), mode="r|*")
        for i in t:
            if i.isfile() and i.name.lower().endswith(CODE) and i.size < 3_000_000:
                yield i.name, t.extractfile(i).read()

def numbers(code):
    code = DRAWING.sub(lambda m: "\n" * m[0].count("\n"), code)
    found, lines, line, at = [], [], 1, 0
    for m in NUMBER.finditer(code):
        if m.end() - m.start() < 4:
            continue
        n = number(m[0])
        if n:
            line += code.count("\n", at, m.start())
            at = m.start()
            found.append("%se%d" % n)
            lines.append(line)
            if len(found) >= 30000:
                break
    return found, lines

class TooSlow(Exception):
    pass

def late(*_):
    raise TooSlow

def one(t):
    """[kind, name, version, [[file, fingerprint, numbers, lines], ...]] or the reason why not"""
    signal.signal(signal.SIGALRM, late)
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    signal.alarm(300)  # one strange package must not hold up the rest
    try:
        w = where(*t)
        b = w and get(w[1])
        if not b:
            return "not found"
        rows = []
        for f, c in files(b):
            n, lines = numbers(c.decode("latin1"))
            if len(n) >= 8:
                rows.append([f, hashlib.md5(" ".join(n).encode()).hexdigest(), n, lines])
        return [t[0], t[1].split("_")[0] if t[0] == "cran" else t[1], w[0], rows]
    except (Exception, TooSlow) as e:
        return f"failed: {t} {e!r}"[:200]
    finally:
        signal.alarm(0)

if __name__ == "__main__":
    part, parts = int(sys.argv[2]), int(sys.argv[3])
    todo = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
    todo = [t for t in todo if len(t) == 2 and int(hashlib.md5("\t".join(t).encode()).hexdigest(), 16) % parts == part and not ICONS.search(t[1])]
    seen, count = set(), {"read": 0, "not found": 0, "failed": 0}
    with open(sys.argv[4], "w") as out, multiprocessing.Pool(8, maxtasksperchild=200) as pool:
        results = pool.imap_unordered(one, todo)
        while True:
            try:
                r = results.next(timeout=600)
            except StopIteration:
                break
            except multiprocessing.TimeoutError:
                print("gave up waiting for the last ones", file=sys.stderr)
                break
            if isinstance(r, str):
                count[r.split(":")[0]] += 1
                if r != "not found":
                    print(r, file=sys.stderr)
                continue
            count["read"] += 1
            for row in r[3]:
                if row[1] in seen:
                    del row[2:]
                seen.add(row[1])
            if r[3]:
                out.write(json.dumps(r, separators=(",", ":")) + "\n")
    print(json.dumps(count | {"of": len(todo)}))
