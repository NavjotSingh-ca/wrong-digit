"""Runs the checks of bin/alone.mjs on many packages.  python3 alone.py names.tsv PART PARTS out.jsonl"""
import hashlib, json, multiprocessing, os, re, signal, subprocess, sys
from read import ICONS, TooSlow, files, get, late, where

SKIP = re.compile(r"(^|/)(tests?|__tests__|specs?|benchmarks?|fixtures?|examples?|node_modules|vendor)/|(^|/)test_|[._]test\.|\.spec\.|\.min\.|[-.]bundle|/_app/|/static/js/", re.I)
node = None

def one(t):
    global node
    signal.signal(signal.SIGALRM, late)
    signal.alarm(240)
    try:
        w = where(*t)
        b = w and get(w[1])
        if not b:
            return "not found"
        code = [[f, c.decode("latin1")] for f, c in files(b) if not SKIP.search(f) and len(c) < 1_500_000]
        code = [x for x in code if len(max(x[1].split("\n"), key=len)) < 20000]
        if not node or node.poll() is not None:
            node = subprocess.Popen(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "alone.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        node.stdin.write(json.dumps({"files": code}) + "\n")
        node.stdin.flush()
        return [t[0], t[1], w[0], len(code), json.loads(node.stdout.readline())]
    except (Exception, TooSlow) as e:
        if node:
            node.kill()
            node = None
        return f"failed: {t} {e!r}"[:200]
    finally:
        signal.alarm(0)

if __name__ == "__main__":
    part, parts = int(sys.argv[2]), int(sys.argv[3])
    todo = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
    todo = [t for t in todo if len(t) == 2 and int(hashlib.md5("\t".join(t).encode()).hexdigest(), 16) % parts == part and not ICONS.search(t[1])]
    count = {"read": 0, "files": 0, "not found": 0, "failed": 0}
    with open(sys.argv[4], "w") as out, multiprocessing.Pool(6) as pool:
        results = pool.imap_unordered(one, todo)
        while True:
            try:
                r = results.next(timeout=300)
            except StopIteration:
                break
            except multiprocessing.TimeoutError:
                break
            if isinstance(r, str):
                count[r.split(":")[0]] += 1
                continue
            count["read"] += 1
            count["files"] += r[3]
            if r[4]:
                out.write(json.dumps(r) + "\n")
        # leaving here at once, because closing a pool with a stuck reader can take forever
        out.flush()
        count["of"] = len(todo)
        print(json.dumps(count), flush=True)
        with open(sys.argv[4] + ".count", "w") as f:
            json.dump(count, f)
        os._exit(0)
