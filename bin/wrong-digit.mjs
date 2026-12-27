#!/usr/bin/env node
// Finds numbers in tables that look like a slip of the hand. Needs nothing but Node 18. Sends nothing.
import { readFileSync, readdirSync, realpathSync, statSync } from "node:fs";
import { extname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { alone, lists, twice } from "./alone.mjs";
import { checker, fortran } from "./core.mjs";

const at = (f) => new URL(`../${f}`, import.meta.url);
const HELP = `wrong-digit: finds numbers in your code that look like a slip of the hand

  wrong-digit PATH...            check files and folders
  wrong-digit tables PATH...     list the long tables, for a person or an AI to prove one by one
  wrong-digit list               the wrong digits found in published software so far

  --json     the answer as JSON
  --tests    also look in test folders and minified files

  A line with "wrong-digit ok" in a comment is left alone.

It looks at tables in seven ways: numbers that should run smoothly, in rows and in columns, rows that should add up, mirrored lists,
famous constants, the same table twice in your code, and TABLES spots that at least 4 published packages agree on.

It ends with 0 when nothing was found, 1 when something was found, and 2 when it could not check.
Finding nothing does not mean that all numbers are right: most numbers can't be checked this way.`;
const CODE = new Set(".js .mjs .cjs .jsx .ts .tsx .mts .py .pyx .pxd .pxi .c .h .cc .cpp .cxx .hpp .hh .f .f90 .f77 .for .f95 .f03 .f08 .ftn .fpp .rs .go .java .r .jl .cu .cl .glsl .m .inc .kt .swift .cs .php .rb .lua .dart .zig .scala".split(" "));

const proven = JSON.parse(readFileSync(at("data/proven.json"), "utf8"));
const { check, count } = checker(readFileSync(at("data/tables.bin")), proven);

const TESTS = /^(tests?|__tests__|specs?|testdata|fixtures?|benchmarks?)$|^test_|[._-](test|spec)\.|\.min\./i;

function* files(path, tests, top = true) {
  if (!statSync(path).isDirectory()) return void (yield path);
  for (const e of readdirSync(path, { withFileTypes: true })) {
    if (["node_modules", ".git", ".venv", "venv", "__pycache__", "target"].includes(e.name) || e.isSymbolicLink() || (!tests && TESTS.test(e.name))) continue;
    const p = join(path, e.name);
    if (e.isDirectory()) yield* files(p, tests, false);
    else if (e.isFile() && CODE.has(extname(e.name).toLowerCase()) && statSync(p).size < 5e6) yield p;
  }
}

/** The text of a file, ready for the checks. Old Fortran is written in columns: a mark in column 6 continues the line above. */
function source(file, code) {
  const ext = extname(file).toLowerCase();
  if ([".f90", ".f95", ".f03", ".f08"].includes(ext)) return fortran(code, false);
  if ([".f", ".for", ".f77", ".ftn", ".fpp"].includes(ext)) {
    const marks = (code.match(/^ {5}[^ 0\r\n]/gm) ?? []).length + (code.match(/^[cC*]/gm) ?? []).length, ends = (code.match(/^[^!\n]*&[ \t]*(![^\n]*)?\r?$/gm) ?? []).length;
    return fortran(code, marks >= ends);
  }
  if (ext === ".inc" && (code.match(/^ {5}[^ 0\r\n]/gm) ?? []).length > 2 && !/;[ \t]*\r?$|&[ \t]*\r?$/m.test(code)) return fortran(code, true);
  return code;
}

/** Lines that somebody has checked: "wrong-digit ok" */
const okay = (code) => new Set(code.includes("wrong-digit ok") ? code.split("\n").flatMap((l, i) => (l.includes("wrong-digit ok") ? [i + 1] : [])) : []);

const say = (x) => x.proven ? `should be ${x.right}. Proven wrong before: ${x.how}` : x.right ? `should probably be ${x.right} (${x.why}): ${x.how}` : `may be wrong: ${x.how}`;

function main(args) {
  const flag = (f) => args.includes(f), json = flag("--json"), rest = args.filter((a) => !["--json", "--tests"].includes(a));
  if (rest[0] === "--version") return console.log(JSON.parse(readFileSync(at("package.json"), "utf8")).version);
  if (!rest.length || ["help", "-h", "--help"].includes(rest[0])) return console.log(HELP.replace("TABLES", count.toLocaleString("en-US")));
  if (rest[0] === "list") return console.log(json ? JSON.stringify(proven, null, 1) : proven.map((p) => `${p.wrong} should be ${p.right}: ${p.what}\n  in ${p.where.join("; ")}`).join("\n"));
  const only = rest[0] === "tables", paths = only ? rest.slice(1) : rest, all = [], known = [];
  let read = 0;
  try {
    for (const p of paths) for (const file of files(p, flag("--tests"))) {
      read++;
      const raw = readFileSync(file, "latin1"), code = source(file, raw), found = lists(code);
      if (only) {
        for (const t of found) if (t.filter((x) => x.digits > 3 && !x.whole).length > 5) all.push({ file, line: t[0].line, to: t.at(-1).line, numbers: t.length, starts: t.slice(0, 4).map((x) => (x.sign < 0 ? "-" : "") + x.text).join(", ") });
        continue;
      }
      known.push({ file, fine: okay(raw), found: found.filter((t) => t.length > 4) });
      const seen = new Map(), fine = okay(raw);
      for (const x of [...check(code), ...alone(code, found)]) {
        if (fine.has(x.line)) continue;
        const k = `${x.line} ${x.written}`, old = seen.get(k);
        if (!old || (!old.proven && old.packages && !x.packages && x.right === old.right)) seen.set(k, { file, ...x });
      }
      all.push(...seen.values());
    }
    const done = new Set(all.map((x) => `${x.file} ${x.line} ${x.written}`));
    if (!only) all.push(...twice(known).filter((x) => !done.has(`${x.file} ${x.line} ${x.written}`) && !known.find((k) => k.file === x.file).fine.has(x.line)));
  } catch (e) {
    console.error(`wrong-digit: ${e.message}`);
    return void (process.exitCode = 2);
  }
  if (!read) {
    console.error("wrong-digit: no code files here");
    return void (process.exitCode = 2);
  }
  if (only) return console.log(json ? JSON.stringify(all, null, 1) : all.map((t) => `${t.file}:${t.line}-${t.to}  ${t.numbers} numbers: ${t.starts}…`).join("\n") || "No tables here.");
  if (all.length) process.exitCode = 1;
  if (json) return console.log(JSON.stringify(all.map(({ score, ...x }) => x), null, 1));
  for (const x of all) console.log(`${x.file}:${x.line}  ${x.written} ${say(x)}`);
  console.log(all.length ? `\n${all.length} to look at in ${read} files. This is a hint, not a proof: it can also be another version of the table.` : `Nothing found in ${read} files.`);
}
if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) main(process.argv.slice(2));
