// Reads {"id": …, "files": [[name, code], …]} line by line and answers with what the tool finds without comparing to other packages.
import { createInterface } from "node:readline";
import { alone, lists, twice } from "../bin/alone.mjs";
for await (const l of createInterface({ input: process.stdin })) {
  const { files } = JSON.parse(l), out = [], all = [];
  for (const [file, code] of files) {
    const found = lists(code), rows = code.split("\n"), add = (x) => out.push({ file, ...x, code: (rows[x.line - 1] ?? "").trim().slice(0, 300) });
    all.push({ file, found: found.filter((t) => t.length > 4), rows });
    alone(code, found).forEach(add);
  }
  for (const x of twice(all)) out.push({ ...x, code: (all.find((a) => a.file === x.file).rows[x.line - 1] ?? "").trim().slice(0, 300) });
  console.log(JSON.stringify(out));
}
