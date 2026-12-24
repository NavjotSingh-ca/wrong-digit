"""Reads packages and keeps only the decimal numbers, in the order they are written. Nothing from a package is ever run.
   python3 read.py names.tsv PART PARTS out.jsonl"""
import hashlib, io, json, os, re, sys, tarfile, threading, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor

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

if __name__ == "__main__":
    part, parts = int(sys.argv[2]), int(sys.argv[3])
    todo = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
    todo = [t for t in todo if len(t) == 2 and int(hashlib.md5("\t".join(t).encode()).hexdigest(), 16) % parts == part and not ICONS.search(t[1])]
    out, lock, seen, count = open(sys.argv[4], "w"), threading.Lock(), set(), {"read": 0, "not found": 0, "failed": 0}
    def one(t):
        try:
            w = where(*t)
            b = w and get(w[1])
            if not b:
                count["not found"] += 1
                return
            rows = []
            for f, c in files(b):
                n, lines = numbers(c.decode("latin1"))
                if len(n) < 8:
                    continue
                h = hashlib.md5(" ".join(n).encode()).hexdigest()
                with lock:
                    old = h in seen
                    seen.add(h)
                rows.append([f, h] if old else [f, h, n, lines])
            with lock:
                count["read"] += 1
                if rows:
                    out.write(json.dumps([t[0], t[1].split("_")[0] if t[0] == "cran" else t[1], w[0], rows], separators=(",", ":")) + "\n")
        except Exception as e:
            count["failed"] += 1
            print(t, repr(e)[:200], file=sys.stderr)
    def finish():
        with lock:
            out.flush()
            print(json.dumps(count | {"of": len(todo)}), flush=True)
    def watch():
        """a package that never ends must not hold up the rest"""
        last, since = None, time.time()
        while True:
            time.sleep(10)
            now = sum(count.values())
            if now != last:
                last, since = now, time.time()
            elif time.time() - since > 300:
                finish()
                os._exit(0)
    threading.Thread(target=watch, daemon=True).start()
    with ThreadPoolExecutor(8) as p:
        list(p.map(one, todo))
    finish()
    os._exit(0)
