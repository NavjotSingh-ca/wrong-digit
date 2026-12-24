#!/usr/bin/env node
// Compares the number tables in your code with the same tables in many published packages. Needs nothing but Node 18. Sends nothing.
import { readFileSync, readdirSync, realpathSync, statSync } from "node:fs";
import { extname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { checker } from "./core.mjs";

const at = (f) => new URL(`../${f}`, import.meta.url);
const HELP = `wrong-digit: finds numbers in your code that look like a slip of the hand

  wrong-digit PATH...          check files and folders
  wrong-digit --json PATH...   the same, as JSON
  wrong-digit list             the wrong digits found in published software so far

It ends with 0 when nothing was found, 1 when something was found, and 2 when it could not check.
It knows ${"TABLES"} spots in tables that at least 4 published packages agree on. No finding does not mean that all numbers are right.`;
const CODE = new Set(".js .mjs .cjs .jsx .ts .tsx .mts .py .pyx .pxd .pxi .c .h .cc .cpp .cxx .hpp .hh .f .f90 .f77 .for .f95 .rs .go .java .r .jl .cu .cl .glsl .m .inc .kt .swift .cs .php .rb .lua .dart .zig .scala".split(" "));

const proven = JSON.parse(readFileSync(at("data/proven.json"), "utf8"));
const { check, count } = checker(readFileSync(at("data/tables.bin")), proven);

function* files(path) {
  if (!statSync(path).isDirectory()) return void (yield path);
  for (const e of readdirSync(path, { withFileTypes: true })) {
    if (["node_modules", ".git", ".venv", "venv", "__pycache__", "target"].includes(e.name) || e.isSymbolicLink()) continue;
    const p = join(path, e.name);
    if (e.isDirectory()) yield* files(p);
    else if (e.isFile() && CODE.has(extname(e.name).toLowerCase()) && statSync(p).size < 5e6) yield p;
  }
}

function main(args) {
  const json = args.includes("--json"), paths = args.filter((a) => a !== "--json");
  if (paths[0] === "--version") return console.log(JSON.parse(readFileSync(at("package.json"), "utf8")).version);
  if (!paths.length || ["help", "-h", "--help"].includes(paths[0])) return console.log(HELP.replace("TABLES", count.toLocaleString("en-US")));
  if (paths[0] === "list") return console.log(json ? JSON.stringify(proven, null, 1) : proven.map((p) => `${p.wrong} should be ${p.right}: ${p.what}\n  in ${p.where.join(", ")}`).join("\n"));
  const all = [];
  let read = 0;
  try {
    for (const p of paths) for (const f of files(p)) {
      read++;
      all.push(...check(readFileSync(f, "latin1")).map((x) => ({ file: f, ...x })));
    }
  } catch (e) {
    console.error(`wrong-digit: ${e.message}`);
    return void (process.exitCode = 2);
  }
  if (!read) {
    console.error("wrong-digit: no code files here");
    return void (process.exitCode = 2);
  }
  if (all.length) process.exitCode = 1;
  if (json) return console.log(JSON.stringify(all, null, 1));
  for (const x of all) console.log(`${x.file}:${x.line}  ${x.written} should ${x.proven ? `be ${x.right}. Proven wrong: ${x.why}` : `probably be ${x.right} (${x.why}; ${x.packages === 255 ? "over 254" : x.packages} packages have that number in this table)`}`);
  console.log(all.length ? `\n${all.length} to look at in ${read} files. Check each one: it can also be another version of the table.` : `Nothing found in ${read} files.`);
}
if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) main(process.argv.slice(2));
