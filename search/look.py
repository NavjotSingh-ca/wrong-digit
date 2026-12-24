"""Prints the code around both sides of each disagreement, for reading.  python3 look.py found.json FROM TO"""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from read import files, get, where

def code(place, value, cache={}):
    who, version, name, line = place
    kind, n = who.split(":", 1)
    if who not in cache:
        w = where(kind, f"{n}_{version}" if kind == "cran" else n)
        cache[who] = dict(files(get(w[1], 80_000_000) or b"")) if w else {}
    text = cache[who].get(name)
    if not text:
        return "?"
    text = text.decode("latin1").split("\n")
    if not 0 < line <= len(text):
        return "?"
    row = text[line - 1]
    digits = re.sub(r"e.*|\.", "", f"{value:.15g}").strip("0")[:5]
    m = re.search(r"\.?".join(digits), row)
    if len(row) > 260:
        row = row[max(0, m.start() - 130) : m.start() + 130] if m else row[:260]
    before = next((t.strip()[:120] for t in reversed(text[max(0, line - 25) : line - 1]) if re.search(r"[A-Za-z_]{4}", t)), "")
    return before + " ⏎ " + row.strip()

def one(f):
    try:
        return f, code(f["at"], f["a"]), code(f["bt"], f["b"])
    except Exception as e:
        return f, repr(e)[:80], ""

F = json.load(open(sys.argv[1]))[int(sys.argv[2]) : int(sys.argv[3])]
with ThreadPoolExecutor(6) as p:
    for i, (f, x, y) in enumerate(p.map(one, F), int(sys.argv[2])):
        print(f"\n#{i} {f['why']} off {f['off']:.1e} same {f['same']}\n  {f['a']!r} in {f['na']}: {f['at'][0]} {f['at'][2][-60:]}:{f['at'][3]}\n     {x}\n  {f['b']!r} in {f['nb']}: {f['bt'][0]} {f['bt'][2][-60:]}:{f['bt'][3]}\n     {y}")
