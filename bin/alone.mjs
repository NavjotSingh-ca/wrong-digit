// The checks that need no other package: a table is judged by what must be true about itself.
import { number, slip } from "./core.mjs";

const LITERAL = /(?<![\w.$#])(?:\d[\d_]*\.?\d*|\.\d+)(?:[eEdD][+-]?\d+)?(?:_?(?:f32|f64|dp|sp|wp|f|F|L|l|d|D|m|M|n))?(?![\w.])/g;
const COMMENT = /\/\/[^\n]*|\/\*[\s\S]*?\*\/|(?<=^|[\s,;])#[^\n]*/g;
const HALF = (places, power) => 0.5 * 10 ** (power - places);

/** Tables written as c[6][1] = 0.49; become lists. A change of the first index starts a new row. */
function listed(code) {
  let before = null;
  return code.replace(/\b([A-Za-z_]\w*)((?:[ \t]?[[(][ \t]*\d+[ \t]*[\])])+)[ \t]*=(?!=)/g, (all, name, index) => {
    const row = name + index.replace(/[ \t]*[[(][ \t]*\d+[ \t]*[\])]$/, ""), mark = row === before ? "," : before === null ? "" : "],";
    before = row;
    return mark + " ".repeat(all.length - mark.length);
  });
}

/** Lists of numbers with nothing but commas, brackets and line ends between them. */
export function lists(code) {
  // comments become spaces, so that line numbers and places stay the same
  const clean = code.replace(/("""|''')(?=[\s\S]*?\1)[\s\S]*?\1/g, (c) => (/>>>|sage:|\.\. /.test(c) ? c.replace(/[^\n]/g, " ") : c)).replace(COMMENT, (c) => c.replace(/[^\n]/g, " "));
  const out = [];
  let list = null, line = 1, seen = 0, end = 0;
  const flat = listed(clean);
  for (const m of flat.matchAll(LITERAL)) {
    let gap = flat.slice(end, m.index);
    for (let i = clean.indexOf("\n", seen); i !== -1 && i < m.index; i = clean.indexOf("\n", i + 1)) line++;
    seen = m.index;
    const over = list && /^\s*\/\s*$/.test(gap), minus = /-\s*$/.test(gap);
    gap = gap.replace(/[-+]\s*$/, "").replace(/\\|\.\.\.|&/g, " ");
    if (!over && !(list && /^[\s,;{}[\]()]*$/.test(gap) && /[\s,;]/.test(gap))) {
      if (list?.length) out.push(list);
      list = [];
    }
    end = m.index + m[0].length;
    const text = m[0].replace(/_?(?:f32|f64|dp|sp|wp|[fFLldDmMn])$/, "").replaceAll("_", "");
    const p = text.match(/^(\d*)\.?(\d*)(?:[eEdD]([+-]?\d+))?$/);
    if (!p) continue;
    const power = Number(p[3] ?? 0), size = Number(`${p[1] || 0}.${p[2] || 0}e${power}`);
    if (over && list.length) {
      const top = list.at(-1);
      if (top.under === undefined && size) Object.assign(top, { value: top.value / size, under: text, half: 0 });
      continue;
    }
    list.push({
      text, line, power, value: minus ? -size : size, sign: minus ? -1 : 1,
      half: HALF((p[2].match(/^(\d*?[^0]?)0{5,}\d{0,4}$|^(\d*?[^9]?)9{5,}\d{0,4}$/)?.slice(1).find((x) => x !== undefined) ?? p[2]).length, power), whole: !p[2] && !p[3],
      digits: (p[1] + p[2]).replace(/^0+/, "").length, exact: (p[1] + p[2]).replace(/^0+|0+$/g, "").length,
      opens: /[[{(]/.test(gap), row: /[\]})]/.test(gap) || (/\n/.test(gap) && "line"),
    });
  }
  if (list?.length) out.push(list);
  return out;
}

const seen = new Map();
/** Everything a slip of the hand could have started from: [text, what happened] */
export function origins(text) {
  if (seen.has(text)) return seen.get(text);
  if (seen.size > 500) seen.clear();
  const [, body, tail = ""] = text.match(/^([\d.]+)(.*)$/), out = new Map(), add = (t, why) => t !== body && /\d/.test(t) && !/^0\d/.test(t) && Number(t) && !out.has(t + tail) && out.set(t + tail, why);
  for (let i = 0; i < body.length - 1; i++) if (body[i] !== body[i + 1] && body[i] !== "." && body[i + 1] !== ".") add(body.slice(0, i) + body[i + 1] + body[i] + body.slice(i + 2), "two digits swapped");
  for (let i = 0; i < body.length - 2; i++) if (body[i] !== body[i + 2] && body[i] !== "." && body[i + 2] !== ".") add(body.slice(0, i) + body[i + 2] + body[i + 1] + body[i] + body.slice(i + 3), "two digits swapped");
  if (!body.includes(".")) add(`0.${body}`, "0. missing");
  for (let i = 0; i < body.length; i++) if (body[i] !== ".") for (let c = 0; c < 10; c++) add(body.slice(0, i) + c + body.slice(i + 1), "one digit");
  for (let i = 0; i <= body.length; i++) for (let c = 0; c < 10; c++) add(body.slice(0, i) + c + body.slice(i), "digit missing");
  for (let i = 0; i < body.length; i++) if (body[i] !== ".") add(body.slice(0, i) + body.slice(i + 1), "digit added");
  const [a, b = ""] = body.split(".");
  if (body.includes(".")) {
    if (b) add(`${a}${b[0]}.${b.slice(1)}`, "decimal point moved");
    add(`${a.slice(0, -1) || 0}.${a.at(-1) ?? 0}${b}`, "decimal point moved");
  }
  seen.set(text, out);
  return out;
}
const median = (x) => x.sort((a, b) => a - b)[x.length >> 1];

/** A table that runs smoothly except in one place, where a slip explains the jump. */
function smooth(list, report) {
  const n = list.length;
  if (n < 9 || n > 20000 || (n > 1000 && list[0].line === list.at(-1).line)) return;
  for (let step = 1; step <= Math.min(12, n / 9); step++) for (let start = 0; start < step; start++) {
    const at = [];
    for (let i = start; i < n; i += step) at.push(list[i]);
    const y = at.map((x) => x.value), last = y.length - 1;
    const guess = (i) => (4 * (y[i - 1] + y[i + 1]) - y[i - 2] - y[i + 2]) / 6;
    const off = y.map((v, i) => (i < 2 || i > last - 2 ? NaN : Math.abs(v - guess(i))));
    for (let i = 2; i <= last - 2; i++) {
      const x = at[i];
      const lost = x.whole && at.slice(i - 2, i + 3).every((o) => o === x || !o.whole);
      if (x.exact < (x.whole && !lost ? 5 : 3) || x.digits > 25 || x.under || !(off[i] > 12 * x.half)) continue;
      if (off[i] < off[i - 1] || off[i] < off[i + 1]) continue;
      if ((off[i - 4] * 12 > off[i]) + (off[i - 3] * 12 > off[i]) + (off[i + 3] * 12 > off[i]) + (off[i + 4] * 12 > off[i]) > 2) continue;
      const near = [];
      for (let j = Math.max(2, i - 10); j <= Math.min(last - 2, i + 10); j++) if (Math.abs(j - i) > 2) near.push(off[j]);
      if (near.length < 3) continue;
      const usual = Math.max(median(near), near.length > 6 ? near[Math.floor(near.length * 0.65)] / 2 : near.at(-1) / 2, (lost ? HALF(x.text.length, 0) : x.half) * 1.5);
      // the longer the table, the sooner something looks odd by chance
      const jump = off[i] / usual;
      if (!(jump >= (n > 300 ? 80 : 30)) || !Number.isFinite(jump)) continue;
      // the numbers around have to change, and by much more than the usual unevenness
      const ys = [y[i - 2], y[i - 1], y[i + 1], y[i + 2]];
      if (Math.max(...ys) - Math.min(...ys) < 6 * usual || new Set(ys).size < 4) continue;
      const want = guess(i), reach = 3 * usual, sign = x.sign;
      let best, close = 0;
      for (const [t, why] of origins(x.text)) {
        const v = sign * Number(t.replace(/[dD]/, "e")), d = Math.abs(v - want);
        if (d <= off[i] / 3) close++;
        if (d <= reach && (!best || (d < best.d && !best.why.startsWith("two")))) best = { t, why, d, v };
      }
      // so many slips are possible that one of them can fit by accident
      const side = y.slice(Math.max(0, i - 5), i + 6).filter((_, j) => j !== Math.min(5, i)), even = side.length > 7 && (side.every((v, j) => !j || v > side[j - 1]) || side.every((v, j) => !j || v < side[j - 1]));
      if (!best || (3 * close * reach) / off[i] > (jump < 60 ? 1.5 : jump > 100 && even ? 3 : near.length > 7 ? 0.6 : 0.2) || (jump < 60 && !even)) continue;
      const old = y[i];
      y[i] = best.v;
      const fits = [i - 2, i - 1, i, i + 1, i + 2].every((j) => j < 2 || j > last - 2 || Math.abs(y[j] - guess(j)) <= 5 * usual);
      const part = y.slice(Math.max(0, i - 3), i + 4), up = part.every((v, j) => !j || v > part[j - 1]), down = part.every((v, j) => !j || v < part[j - 1]);
      y[i] = old;
      const reachOut = x.whole && !lost ? 8 : 5, far = y.slice(Math.max(0, i - reachOut), i + reachOut + 1).filter((_, j) => j !== Math.min(reachOut, i));
      if ((n > 1000 || step > 1) && !(far.every((v, j) => !j || v > far[j - 1]) || far.every((v, j) => !j || v < far[j - 1]))) continue;
      if (x.whole && !lost) {
        // dates and sizes go up in even steps, character codes do not
        const steps = far.slice(1).map((v, j) => Math.abs(v - far[j]) / (j === reachOut - 1 ? 2 : 1));
        if (far.length < 16 || Math.max(...steps) > 1.5 * Math.min(...steps) || steps.every((v) => v === steps[0])) continue;
      }
      if (fits && (up || down)) report(x, best.t, best.why, "the numbers before and after it run smoothly", jump);
    }
  }
}

/** Tables with rows and columns: a wrong number breaks the pattern in both directions by the same amount. */
function grid(list, report) {
  const rows = [[]], brackets = list.some((x) => x.row === true);
  for (const x of list) {
    if (rows.at(-1).length && x.row && (x.row !== "line" || !brackets)) rows.push([]);
    rows.at(-1).push(x);
  }
  const wide = rows[0].length;
  if (rows.length < 7 || wide < 5 || wide > 200 || list.length > 20000 || rows.some((r) => r.length !== wide)) return;
  const at = (r, c) => rows[r]?.[c]?.value ?? NaN;
  const across = (r, c) => at(r, c) - (4 * (at(r, c - 1) + at(r, c + 1)) - at(r, c - 2) - at(r, c + 2)) / 6;
  const down = (r, c) => at(r, c) - (4 * (at(r - 1, c) + at(r + 1, c)) - at(r - 2, c) - at(r + 2, c)) / 6;
  const usual = (f, spots, half) => {
    const v = spots.map(([r, c]) => Math.abs(f(r, c))).filter((x) => !Number.isNaN(x));
    return v.length < 3 ? NaN : Math.max(median(v), half * 1.5);
  };
  for (let r = 2; r < rows.length - 2; r++) for (let c = 2; c < wide - 2; c++) {
    const x = rows[r][c], a = across(r, c), d = down(r, c);
    if (x.exact < 3 || x.whole || x.under || !(Math.abs(a) > 8 * x.half) || !(Math.abs(d) > 8 * x.half) || a * d < 0) continue;
    const ua = usual(across, [-3, -2, -1, 1, 2, 3].map((k) => [r + k, c]), x.half), ud = usual(down, [-4, -3, 3, 4, -2, 2].map((k) => [r, c + k]), x.half);
    const ja = Math.abs(a) / ua, jd = Math.abs(d) / ud, close = Math.max(ua, ud) * 3;
    if (!(Math.min(ja, jd) >= 8) || !(Math.max(ja, jd) >= 20) || Math.abs(a - d) > close) continue;
    const want = x.value - (ua < ud ? a : d), reach = 3 * Math.min(ua, ud);
    let best, near = 0;
    for (const [t, why] of origins(x.text)) {
      const v = x.sign * Number(t.replace(/[dD]/, "e")), off = Math.abs(v - want);
      if (off <= Math.abs(d) / 3) near++;
      if (off <= reach && (!best || (off < best.off && !best.why.startsWith("two")))) best = { t, why, off };
    }
    if (best && (3 * near * reach) / Math.abs(d) < 3) report(x, best.t, best.why, "it fits neither its row nor its column", Math.min(ja, jd));
  }
}

const PARTS = [3, 6, 7, 9, 11, 12, 13, 14, 15, 16, 17, 24, 32, 64, 128, 255, 256];
const GOALS = [[1, "1"], [0, "0"], [2, "2"], [Math.SQRT2, "the square root of 2"]];

/** Weights, filters and color matrices: a row that would add up exactly if one digit were different. */
function sums(list, report) {
  const rows = [[]], brackets = list.some((x) => x.row === true);
  for (const x of list) {
    if (rows.at(-1).length && x.row && (x.row !== "line" || !brackets)) rows.push([]);
    rows.at(-1).push(x);
  }
  const sets = [rows];
  if (rows.length > 2 && rows.length < 40 && rows.every((r) => r.length === rows[0].length)) sets.push(rows[0].map((_, i) => rows.map((r) => r[i])));
  if (rows.length === 1 && list.length === 9) for (const f of [(r, c) => 3 * r + c, (r, c) => 3 * c + r]) sets.push([0, 1, 2].map((r) => [0, 1, 2].map((c) => list[f(r, c)])));
  if (rows.length > 1 && rows.every((r) => r.length < 9) && list.length < 65) sets.push([list]);
  for (const set of sets) {
    const total = (r) => r.reduce((s, x) => s + x.value, 0), slack = (r) => r.reduce((s, x) => s + x.half, 0) + 1e-13;
    const hits = (r, goal) => r.length > 2 && Math.abs(total(r) - goal) <= slack(r);
    const away = new Map(set.filter((o) => o.some((x) => x.value)).map((o) => [o, Math.min(...GOALS.map(([g]) => Math.abs(total(o) - g)))]));
    // a long table is only judged by its rows when most of them add up
    if (set.length > 12 && [...away].filter(([o, d]) => d <= slack(o)).length < set.length / 2) continue;
    for (const r of set) {
      if (r.length < 3 || r.length > 64 || r.every((x) => x.whole && !x.under)) continue;
      const s = total(r);
      if (GOALS.some(([g]) => hits(r, g)) || Math.abs(s - Math.round(s)) <= slack(r)) continue;
      const mixed = r.some((x) => x.value < 0) && r.some((x) => x.value > 0);
      if (r.filter((x) => x.under).length > 1 && r.every((x) => x.under || x.whole)) {
        if (r.filter((x) => x.under).length > 3 && Math.abs(s - 1) < 0.001 && Math.abs(s - 1) > 1e-9) report(r[0], null, "sum", `these fractions add up to ${+s.toFixed(7)}, probably meant to be 1`, 50, r);
        continue;
      }
      if (r.some((x) => x.under) || new Set(r.map((x) => x.text)).size < 3) continue;
      // sevenths, 32nds and colors (255ths) add up to whole numbers all the time
      if (PARTS.some((m) => r.every((x) => Math.abs(x.value * m - Math.round(x.value * m)) <= m * 2 * x.half + 1e-9 && x.digits > String(m).length))) continue;
      if (r.length < 5 && r.some((a, i) => r.some((b, j) => i < j && Math.abs(a.value + b.value - 1) < 1e-9))) continue;
      const least = Math.min(...r.filter((x) => x.value).map((x) => x.digits)), size = Math.max(...r.map((x) => Math.abs(x.value)));
      if (least < 3 || slack(r) > 0.002 * size) continue;
      const found = [], near = GOALS.map(([g]) => g).sort((a, b) => Math.abs(s - a) - Math.abs(s - b))[0];
      let odd;
      for (const [goal, name] of GOALS) {
        if (goal !== near && Math.abs(s - near) < 0.001 * size) continue;
        if ((goal === 0 && !mixed) || (goal === Math.SQRT2 && r.length < 6)) continue;
        // published matrices are often a little off themselves: allow what the other rows show
        const others = [...away].filter(([o]) => o !== r).map(([, d]) => d);
        const worst = others.length > 1 ? Math.max(...others) : Infinity, room = worst < 1e-6 ? Math.max(slack(r), 8 * worst) : slack(r);
        const friends = worst < 1e-6 ? others.length : [...away].filter(([o, d]) => o !== r && o.length > 2 && d <= slack(o)).length, gap = Math.abs(s - goal);
        if (gap >= size) continue;
        let tried = 0;
        const here = [];
        for (const x of r) if (x.value) for (const [t, why] of origins(x.text)) {
          const v = x.sign * Number(t.replace(/[dD]/, "e"));
          const change = Math.abs(v - x.value);
          if (change < 2 * gap && change > gap / 2) tried++;
          if (Math.abs(s - x.value + v - goal) <= room) here.push([x, t, why]);
        }
        // several rows fit exactly and this one misses by a slip, but any of its numbers could be the one
        const exact = [...away].filter(([o, d]) => o !== r && o.length > 2 && Math.abs(total(o) - goal) <= slack(o) && d < 1).length;
        if (here.length && r.length > 4 && exact > 3 && exact >= set.length / 2 && gap > 50 * slack(r) && gap < 0.01 * size) odd = [name, exact];
        const luck = (tried * room) / (0.75 * gap); // how often some slip would fit by accident
        if (here.length && gap < size && (friends ? friends >= others.length / 2 : goal && r.length > 5 && gap < 0.1 * size) && luck < (friends > 1 ? (friends === set.length - 1 ? 0.15 : 0.05) : friends ? 0.005 : 1e-6)) found.push(...here.map((h) => [...h, name, friends, luck]));
      }
      const texts = new Set(found.map((f) => f[0]));
      if (found.length && texts.size < 3) {
        const [x, t, why, name, friends] = found[0];
        odd = undefined;
        report(x, t, why, `its row then adds up to ${name}${friends > 1 ? ", like the other rows" : ""}`, 40 + friends * 10, r);
      }
      if (odd) report(r[0], null, "sum", `the ${r.length} numbers of this row add up to ${+s.toFixed(10)}, but ${odd[1]} other rows add up to ${odd[0]}. One of them is wrong`, 55, r);
    }
  }
}

/** Filters and quadrature rules are often mirrored. One pair that differs by a slip stands out. */
function mirror(list, report) {
  const rows = [[]];
  for (const x of list) {
    if (rows.at(-1).length && x.row === true) rows.push([]);
    rows.at(-1).push(x);
  }
  for (const r of rows) {
    if (r.length < 10 || r.length > 2000) continue;
    let wrong = [], same = new Set();
    for (let i = 0; i < r.length >> 1; i++) {
      const a = r[i], b = r[r.length - 1 - i];
      if (Math.abs(a.value) === Math.abs(b.value)) same.add(a.text);
      else wrong.push([a, b]);
    }
    if (wrong.length !== 1 || same.size < 4 || same.size < r.length / 4) continue;
    const [a, b] = wrong[0];
    if (a.digits < 4 || a.under || b.under || Math.abs(Math.abs(a.value) - Math.abs(b.value)) < Math.max(20 * Math.max(a.half, b.half), 1e-11 * Math.abs(a.value))) continue;
    const why = [...origins(a.text)].find(([t]) => Number(t.replace(/[dD]/, "e")) === Math.abs(b.value))?.[1];
    if (why) report(b, a.text, why, `the list is mirrored, and its partner in line ${a.line} is ${a.text}. One of the two is wrong`, 60);
  }
}

/** The same table twice in one project, with one number different. */
export function twice(all) {
  const spots = new Map(), pairs = new Map(), out = [];
  for (const { file, found } of all) for (const list of found) for (let i = 3; i < list.length - 3; i++) {
    const x = list[i], around = [list[i - 3], list[i - 2], list[i - 1], list[i + 1], list[i + 2], list[i + 3]];
    if (x.whole || x.digits < 4 || around.filter((o) => o.digits > 3).length < 4 || new Set(around.map((o) => o.value)).size < 6) continue;
    const k = around.map((o) => o.value).join();
    if (!spots.has(k)) spots.set(k, new Map());
    const s = spots.get(k);
    if (!s.has(x.value)) s.set(x.value, { file, x, list, n: 0 });
    s.get(x.value).n++;
  }
  for (const s of spots.values()) {
    if (s.size !== 2) continue;
    const [a, b] = [...s.values()].sort((p, q) => q.n - p.n);
    const p = number(a.x.text), q = number(b.x.text), why = p && q && slip(p, q);
    if (why && a.x.value * b.x.value > 0 && Math.abs(a.x.value - b.x.value) > 25 * Math.max(a.x.half, b.x.half)) pairs.set(b.list, [...(pairs.get(b.list) ?? []), { file: b.file, line: b.x.line, written: b.x.text, right: a.x.text, why, how: `the same table in ${a.file}:${a.x.line} has ${a.x.text}. One of the two is wrong`, score: 45 }]);
  }
  // tables that differ in many places are two versions, not one slip
  for (const p of pairs.values()) if (p.length < 3) out.push(...p);
  return out;
}

const FAMOUS = Object.entries({
  "pi": "3141592653589793238462e1", "2 pi": "6283185307179586476925e1", "pi/2": "1570796326794896619231e1", "1/pi": "3183098861837906715378e0", "pi/180": "1745329251994329576924e-1", "180/pi": "5729577951308232087680e2",
  "e": "2718281828459045235360e1", "ln 2": "6931471805599453094172e0", "ln 10": "2302585092994045684018e1", "1/ln 10": "4342944819032518276511e0", "1/ln 2": "1442695040888963407359e1", "square root of 2": "1414213562373095048802e1", "1/square root of 2": "7071067811865475244008e0",
  "square root of 3": "1732050807568877293527e1", "square root of pi": "1772453850905516027298e1", "2/square root of pi": "1128379167095512573896e1", "square root of 2 pi": "2506628274631000502416e1", "1/square root of 2 pi": "3989422804014326779399e0", "ln(2 pi)/2": "9189385332046727417803e0",
  "golden ratio": "1618033988749894848205e1", "golden angle": "2399963229728653322231e1", "Euler's gamma": "5772156649015328606065e0", "zeta(3)": "1202056903159594285400e1",
  "Planck's constant": "662607015", "elementary charge": "1602176634", "Avogadro's number": "602214076", "gas constant": "8314462618153", "Stefan-Boltzmann constant": "5670374419", "WGS84 flattening": "298257223563", "WGS84 polar radius": "6356752314245", "GRS80 flattening": "298257222101", "astronomical unit": "149597870700", "pound in kg": "45359237", "US gallon in liters": "3785411784", "acre in square meters": "40468564224", "atomic mass constant": "166053906892",
});

/** Famous constants with a slip in the middle: the digits before and after it are right. */
function famous(list, report) {
  for (const x of list) {
    const d = x.text.replace(/[eEdD].*/, "").replace(".", "").replace(/^0+/, "");
    if (d.length < 8 || x.under) continue;
    for (const [name, digits] of FAMOUS) {
      const [s, place] = digits.split("e");
      if (place && Math.abs(Math.abs(x.value) / Number(`0.${digits}`) - 1) > 0.01) continue;
      if (!place && list.length > 12) continue; // measurements, not a constant
      let k = 0;
      while (k < d.length && d[k] === s[k]) k++;
      if (k < 4 || k > 14 || k > d.length - 4 || k >= s.length) continue;
      const rest = Math.min(d.length, 16);
      const ways = [["one digit", d.slice(k + 1, rest), s.slice(k + 1)], ["two digits swapped", d[k] === s[k + 1] && d[k + 1] === s[k] ? d.slice(k + 2, rest) : "", s.slice(k + 2)], ["digit missing", d.slice(k, rest), s.slice(k + 1)], ["digit added", d.slice(k + 1, rest), s.slice(k)]];
      const way = ways.find(([, a, b]) => a.length > (place ? 3 : 4) && b.length >= a.length - 1 && a.slice(0, -1) === b.slice(0, a.length - 1));
      if (way) {
        const point = x.text.replace(/^0*/, "").indexOf("."), long = s.slice(0, d.length);
        report(x, x.text.startsWith("0.") || x.text.startsWith(".") ? null : point > 0 ? `${long.slice(0, point)}.${long.slice(point)}` : long, way[0], `all other digits are those of the ${/^[\dl]|^pi|^e$|^zeta|^Eu/.test(name) ? "number " : ""}${name} (${long}…)`, 70, null, true);
      }
    }
  }
}

/** Everything these checks find in one file. */
export function alone(code, found = lists(code)) {
  const best = new Map();
  for (const list of found) {
    const report = (x, right, why, how, score, row, famous) => {
      const old = best.get(x);
      if (!old || old.score < score) best.set(x, { line: x.line, written: x.text, right, why, how, score, famous });
    };
    famous(list, report);
    if (list.length < 3) continue;
    smooth(list, report);
    grid(list, report);
    sums(list, report);
    mirror(list, report);
  }
  // many near misses of one constant in a file are test values around it, not slips
  const all = [...best.values()], misses = all.filter((x) => x.famous).length;
  return all.filter((x) => !x.famous || misses < 3).sort((a, b) => a.line - b.line).map(({ famous, ...x }) => x);
}
