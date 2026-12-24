import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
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
