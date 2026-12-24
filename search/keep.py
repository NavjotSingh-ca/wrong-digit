"""Takes tables.bin from the search and leaves out the spots where most packages have a number that is proven wrong.
   python3 keep.py tables.bin ../data/tables.bin"""
import json, os, struct, sys

wrong = [float(f["wrong"]) for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "proven.json")))]
b = open(sys.argv[1], "rb").read()
rows = [b[i : i + 15] for i in range(0, len(b), 15)]
kept = [r for r in rows if not any(abs(struct.unpack("<d", r[6:14])[0] - w) <= 1e-12 * w for w in wrong)]
open(sys.argv[2], "wb").write(b"".join(kept))
print(f"{len(kept)} kept, {len(rows) - len(kept)} left out")
