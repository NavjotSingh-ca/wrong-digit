import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { alone, lists, twice } from "../bin/alone.mjs";
import { checker, number, print6, slip } from "../bin/core.mjs";

const at = (f) => new URL(`../${f}`, import.meta.url);
const proven = JSON.parse(readFileSync(at("data/proven.json"), "utf8"));
const { check } = checker(readFileSync(at("data/tables.bin")), proven);
const run = (...args) => spawnSync("node", [at("bin/wrong-digit.mjs").pathname, ...args], { encoding: "utf8" });
const why = (a, b) => slip(number(a), number(b));

test("a number is read the same way however it is written", () => {
  assert.deepEqual(number("0.0283697094"), { d: "283697094", e: -1 });
  for (const same of ["2.83697094e-2", ".0283697094", "28.3697094D-3", "0.028_369_7094", "0.02836970940"]) assert.deepEqual(number(same), number("0.0283697094"), same);
  assert.deepEqual(number("3.14159265358979323846"), number("3.141592653589793"));
  assert.equal(number("0.5"), null);
});

test("what counts as a slip", () => {
  assert.equal(why("1.1029", "1.0129"), "two digits swapped");
  assert.equal(why("6.0477", "86.0477"), "digit missing or added");
  assert.equal(why("0.24702", "0.24792"), "one digit");
  assert.equal(why("2.7345e-5", "2.7345e-6"), "power of ten");
  assert.equal(why("3.14159", "3.1415926"), null); // shorter
  assert.equal(why("3.1416", "3.14159"), null); // rounded
  assert.equal(why("1.2345", "1.9876"), null);
});

test("the fingerprint is SHA-1", () => {
  for (const t of ["", "abc", "123e1|".repeat(20)]) {
    const [a, b] = print6(t);
    assert.equal(a.toString(16).padStart(8, "0") + b.toString(16).padStart(4, "0"), createHash("sha1").update(t).digest("hex").slice(0, 12));
  }
});

test("every proven mistake is found, and its correction is not", () => {
  for (const p of proven) {
    const dot = (x) => (x.includes(".") ? x : `${x}.0`); // only numbers with a decimal point are read
    const code = (x) => `a = [${[p.near[0], x, ...p.near.slice(1)].map(dot).join(", ")}];`;
    const found = check(code(p.wrong));
    assert.equal(found.length, 1, p.id);
    assert.equal(found[0].right, p.right);
    assert.ok(found[0].proven);
    assert.deepEqual(check(code(p.right)), [], p.id);
  }
});

test("one changed digit in a well-known table is found, with its line", () => {
  const table = `const lanczos = [
    0.99999999999980993, 676.5203681218851, -1259.1392167224028,
    771.32342877765313, -176.61502916214059, 12.507343278686905,
    -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];`;
  assert.deepEqual(check(table), []);
  const [x] = check(table.replace("771.32342877765313", "771.32352877765313"));
  assert.equal(x.line, 3);
  assert.equal(x.written, "771.32352877765313");
  assert.equal(Number(x.right), 771.323428777653);
  assert.ok(x.packages >= 4 && !x.proven);
});

test("the command line", () => {
  const d = mkdtempSync(join(tmpdir(), "wrong-digit-"));
  writeFileSync(join(d, "good.py"), "x = 1.5\n");
  assert.equal(run(d).status, 0);
  writeFileSync(join(d, "tide.js"), "f = 1.1029 + 0.1676 * c - 0.017 * d");
  const r = run(d);
  assert.equal(r.status, 1);
  assert.match(r.stdout, /tide\.js:1 {2}1\.1029 should be 1\.0129/);
  assert.equal(JSON.parse(run("--json", d).stdout).length, 1);
  assert.equal(run(join(d, "nothing")).status, 2);
  assert.equal(run(mkdtempSync(join(tmpdir(), "wrong-digit-"))).status, 2);
  assert.equal(run().status, 0);
  assert.match(run("list").stdout, /6\.0477 should be 86\.0477/);
  assert.match(run("--version").stdout, /^\d+\.\d+\.\d+$/m);
});

// Real tables, as they stand in published packages: [what, code, wrong, right]
const REAL = [
  ["smooth, a digit missing (fdapace)", "c(76.0547, 77.2204, 78.3431, 79.4359, 80.5009, 81.5404, 82.5564, 83.5506, 84.5243, 5.4788, 86.4149, 87.3339, 88.2374, 89.1262)", "5.4788", "85.4788"],
  ["smooth, whole numbers (islamic-date)", "[58316, 58345, 58375, 58404, 58434, 58463, 58493, 58522, 58552, 58581, 58611, 58640, 58670, 58699, 58729, 58758, 58788, 58717, 58847, 58876, 58906, 58936, 58965, 58995, 59024, 59054, 59083, 59113, 59142, 59172, 59201, 59231]", "58717", "58817"],
  ["smooth, 0. missing (SSDforR)", "c(NA,.853,.888,.880,.864,.848,.833,.820,.808,.797,.787,778,.770,.763,.756,.750,.744,.739,.733,.729,.724,.720,.716,.712,.708)", "778", "0.778"],
  ["smooth, digits swapped (OjaNP)", "{2.706,4.605,6.251,7.779,9.236,10.645,12.017,13.362,14.684,15.987,17.275,18.549,19.218,21.064,22.307,23.542,24.769,25.989,27.204,28.412}", "19.218", "19.812"],
  ["a row that should add up to 1 (color-space)", "[0.8562, 0.3372, -0.1934,\n -0.8360, 1.8327, 0.0033,\n 0.0357, -0.00469, 1.0112]", "0.00469", "0.0469"],
  ["mirrored", "[0.0352, -0.0854, 0.1350, 0.4598, 0.8068, 0.9327, 0.8068, 0.4958, 0.1350, -0.0854, 0.0352]", "0.4958", "0.4598"],
  ["a famous number (SuppDists)", "static const double SQRT2=1.414135623730950488;", "1.414135623730950488", "1.414213562373095048"],
];
for (const [name, code, wrong, right] of REAL) test(`found without comparing: ${name}`, () => {
  const found = alone(code);
  assert.deepEqual(found.map((x) => [x.written, x.right]), [[wrong, right]]);
  assert.ok(found[0].how);
  assert.deepEqual(alone(code.replace(wrong, right)), []);
});

test("several rows fit and one does not: the row is named, not the number (Rwave)", () => {
  const rows = [".482962913145 .836516303738 .224143868042 -.129409522551", ".332670552950 .806891509311 .459877502118 -.135011020010 -.085441273882 .035226291882", ".230377813309 .714846570553 .630880767930 -.027983769417 -.187034811719 .030841381836 .032883011667 -.010597401785", ".160102397974 .603829269797 .724308528438 .138428143901 -.242294887066 -.032244869585 .077571493840 -.006241490213 -.012580751999 .003335725285", ".077852054085 .396539319482 .729132090846 .469782287405 -.143906003929 -.224036184994 .071309219267 .080612609151 -.038029936935 -.016574541631 .012550998556 .000429577973 -.001801640704 .000353713800", ".054415842243 .312871590914 .675630736297 .585354683654 -.015829105256 -.284015542962 .000472484574 .128747426620 -.017369301002 -.044088253931 .013981027917 .008746094047 -.004870352993 -.000391740373 .000675449406 -.000117476784"];
  const code = (r) => `[${r.map((x) => `[${x.split(" ").join(", ")}]`).join(",\n")}]`, found = alone(code(rows));
  assert.deepEqual(found.map((x) => [x.line, x.right]), [[4, null]]);
  assert.deepEqual(alone(code(rows.map((x) => x.replace(".138428143901", ".138428145901")))), []);
});

test("the same table twice", () => {
  const table = "[0.4124564, 0.3575761, 0.1804375, 0.2126729, 0.7151522, 0.0721750, 0.0193339, 0.1191920, 0.9503041]", other = table.replace("0.7151522", "0.7115522");
  const all = (a, b) => twice([a, b].map((t, i) => ({ file: `${i}.js`, found: lists(t) })));
  assert.deepEqual(all(table, table), []);
  assert.equal(all(table, other).length, 1);
});

test("numbers that only look odd are left alone", () => {
  for (const code of [
    "[12, 15, 9, 30, 22, 18, 41, 7, 19, 25, 11]", "[2.31, 2.35, 2.29, 7.31, 2.33, 2.36, 2.30, 2.34, 2.32, 2.28]", // measurements
    "[1.0, 1.1, 1.2, 1.3, 2.0, 2.1, 2.2, 2.3, 2.4, 3.0, 3.1]", "[[0.4286, 0.2857, 0.7143], [0.1429, 0.5714, 0.2857]]",
    "const PI = 3.14159; const E = 2.71828;", "x = 3.1415927",
  ]) assert.deepEqual(alone(code), [], code);
});

test("a checked line is left alone, and long tables can be listed", () => {
  const d = mkdtempSync(join(tmpdir(), "wrong-digit-"));
  writeFileSync(join(d, "a.py"), "m = [0.8562, 0.3372, -0.1934,\n -0.8360, 1.8327, 0.0033,\n 0.0357, -0.00469, 1.0112]\n");
  assert.match(run(d).stdout, /a\.py:3 {2}0\.00469/);
  assert.match(run("tables", d).stdout, /a\.py:1-3 {2}9 numbers/);
  writeFileSync(join(d, "a.py"), "m = [0.8562, 0.3372, -0.1934,\n -0.8360, 1.8327, 0.0033,\n 0.0357, -0.00469, 1.0112]  # wrong-digit ok\n");
  assert.equal(run(d).status, 0);
});

test("a number that fits neither its row nor its column", () => {
  const f = (r, c) => (Math.exp(-r / 9) * (1 + 0.2 * Math.sin(c / 2)) + 0.03 * r).toFixed(4);
  const rows = Array.from({ length: 9 }, (_, r) => Array.from({ length: 8 }, (_, c) => f(r, c))), code = () => `[${rows.map((r) => `[${r.join(", ")}]`).join(",\n")}]`;
  assert.deepEqual(alone(code()), []);
  const right = rows[4][3];
  rows[4][3] = right[0] + right[1] + (right[2] === "9" ? "1" : "9") + right.slice(3);
  const found = alone(code());
  assert.deepEqual(found.map((x) => [x.line, x.written, x.right, x.how]), [[5, rows[4][3], right, "it fits neither its row nor its column"]]);
});

test("old Fortran: a mark in column 6 and comments don't break a table", () => {
  const d = mkdtempSync(join(tmpdir(), "wrong-digit-")), f = (x) => writeFileSync(join(d, "a.f"), x);
  const code = `c     square roots, 1.5
      data x/3.16228, 3.31662, 3.46410, 3.60555,
     13.74166, 3.87298, 4.00000, 4.12311, 4.24264, ! four
     2 4.35890, 4.47214, 4.85258, 4.69042,
C     a comment in the middle
     $ 4.79583, 4.89898, 5.00000, 5.09902, 5.19615/
      end
`;
  f(code);
  assert.match(run(d).stdout, /a\.f:4 {2}4\.85258 should probably be 4\.58258/);
  f(code.replace("4.85258", "4.58258"));
  assert.equal(run(d).status, 0);
  f(code.replace("4.69042,", "4.69042, ! wrong-digit ok"));
  assert.equal(run(d).status, 0);
});
