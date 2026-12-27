// The part that compares, without any file access, so that the website uses the same code.
const NUMBER = /(?<![\w.$#])(?:(?:\d[\d_]*\.\d*|\.\d+)(?:[eEdD][+-]?\d+)?|\d+[eEdD][+-]?\d+)(?![\d.])/g;

/** "0.0283697094" becomes { d: "283697094", e: -1 }: at most 15 digits, because programs keep no more */
export function number(text) {
  const m = text.replaceAll("_", "").match(/^(\d*)\.?(\d*)(?:[eEdD]([+-]?\d+))?$/);
  if (!m) return null;
  let d = m[1] + m[2], e = m[1].length + Number(m[3] ?? 0);
  const lead = d.length - d.replace(/^0+/, "").length;
  d = d.slice(lead);
  e -= lead;
  if (d.length > 15) {
    d = String((BigInt(d.slice(0, 16)) + 5n) / 10n);
    if (d.length > 15) e++;
  }
  d = d.replace(/0+$/, "");
  return d.length >= 3 && Math.abs(e) < 250 ? { d, e } : null;
}
const key = (n) => `${n.d}e${n.e}`;
const show = (n) => String(Number(`0.${n.d}e${n.e}`));

/** What slip of the hand explains the difference, if any. The same rules as in search/compare.py. */
export function slip(x, y) {
  if (x.d === y.d) return x.e === y.e ? null : "power of ten";
  if (x.d.length > y.d.length) [x, y] = [y, x];
  const s = x.d, t = y.d;
  if (s.length < 4) return null;
  let same = 0;
  while (same < s.length && s[same] === t[same]) same++;
  if (x.e === y.e) {
    const gap = BigInt(s) - BigInt(t.slice(0, s.length));
    if (same === s.length || (gap <= 1n && gap >= -1n)) return null; // shorter, or rounded in another way
    if (s.length === t.length) {
      const other = [...s].flatMap((c, i) => (c === t[i] ? [] : [i]));
      if (other.length === 1) return other[0] < 13 ? "one digit" : null;
      if (other.length === 2 && other[1] === other[0] + 1 && s[other[0]] === t[other[1]] && s[other[1]] === t[other[0]]) return "two digits swapped";
    }
  }
  return t.length === s.length + 1 && same < 13 && s.slice(same) === t.slice(same + 1) ? "digit missing or added" : null;
}

/** Fortran: comments and the marks for "this line goes on" become spaces, so that a table stays one table. Places and lines stay the same. */
export function fortran(code, fixed) {
  const blank = (t) => t.replace(/[^\n\r]/g, " ");
  return code.split("\n").map((l) => {
    if (fixed && /^[cC*dD!#]/.test(l) && !/^(data|double|dimension|call|character|common|complex|continue|close|cycle|deallocate|do)\b/i.test(l)) return blank(l);
    if (fixed && /^ {5}[^ 0\r]/.test(l)) l = `      ${l.slice(6)}`;
    else if (fixed && /^\t[1-9]/.test(l)) l = `\t ${l.slice(2)}`;
    if (!l.includes("!")) return l;
    let quote = "";
    for (let i = 0; i < l.length; i++) {
      if (quote) quote = l[i] === quote ? "" : quote;
      else if (l[i] === "'" || l[i] === '"') quote = l[i];
      else if (l[i] === "!") return l.slice(0, i) + blank(l.slice(i));
    }
    return l;
  }).join("\n");
}

const ROW = 15;

/** SHA-1 of a short text, first 6 bytes. Used only as a fingerprint, so a page can do it without waiting. */
export function print6(text) {
  const w = new Uint32Array((((text.length + 8) >> 6) + 1) * 16), x = new Uint32Array(80);
  for (let i = 0; i < text.length; i++) w[i >> 2] |= text.charCodeAt(i) << (24 - (i % 4) * 8);
  w[text.length >> 2] |= 0x80 << (24 - (text.length % 4) * 8);
  w[w.length - 1] = text.length * 8;
  const h = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0], turn = (n, s) => (n << s) | (n >>> (32 - s));
  for (let o = 0; o < w.length; o += 16) {
    let [a, b, c, d, e] = h;
    for (let i = 0; i < 80; i++) {
      x[i] = i < 16 ? w[o + i] : turn(x[i - 3] ^ x[i - 8] ^ x[i - 14] ^ x[i - 16], 1);
      const f = i < 20 ? ((b & c) | (~b & d)) + 0x5a827999 : i < 40 ? (b ^ c ^ d) + 0x6ed9eba1 : i < 60 ? ((b & c) | (b & d) | (c & d)) + 0x8f1bbcdc : (b ^ c ^ d) + 0xca62c1d6;
      [a, b, c, d, e] = [(turn(a, 5) + f + e + x[i]) | 0, a, turn(b, 30), c, d];
    }
    [a, b, c, d, e].forEach((v, i) => (h[i] = (h[i] + v) | 0));
  }
  return [h[0] >>> 0, (h[1] >>> 16) & 0xffff];
}

/** bytes: data/tables.bin as Uint8Array. proven: data/proven.json. */
export function checker(bytes, proven) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength), count = bytes.length / ROW;

  /** The number that most packages have between these six neighbours */
  function known(six) {
    const [p, q] = print6(six.map(key).join("|"));
    let lo = 0, hi = count - 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1, c = view.getUint32(mid * ROW) - p || view.getUint16(mid * ROW + 4) - q;
      if (!c) return { right: number(view.getFloat64(mid * ROW + 6, true).toExponential(14)), packages: view.getUint8(mid * ROW + 14) };
      if (c < 0) lo = mid + 1;
      else hi = mid - 1;
    }
  }

  function check(code) {
    const n = [];
    let line = 1, from = 0;
    for (const m of code.matchAll(NUMBER)) {
      const v = m[0].length < 4 ? null : number(m[0]);
      if (!v) continue;
      for (let i = code.indexOf("\n", from); i !== -1 && i < m.index; i = code.indexOf("\n", i + 1)) line++;
      from = m.index;
      n.push({ ...v, text: m[0], line });
    }
    const out = [];
    n.forEach((v, i) => {
      const p = proven.find((p) => key(number(p.wrong)) === key(v) && p.near.every((x) => n.slice(Math.max(0, i - 15), i + 16).some((o) => o !== v && key(o) === key(number(x)))));
      if (p) return out.push({ line: v.line, written: v.text, right: p.right, why: "proven", how: p.what, proven: true });
      if (v.d.length < 4 || i < 3 || i + 3 >= n.length) return;
      const k = known([n[i - 3], n[i - 2], n[i - 1], n[i + 1], n[i + 2], n[i + 3]]), why = k && slip(v, k.right);
      if (why) out.push({ line: v.line, written: v.text, right: show(k.right), why, how: `${k.packages === 255 ? "over 254" : k.packages} packages have that number in this table`, packages: k.packages, proven: false });
    });
    return out;
  }
  return { check, count };
}
