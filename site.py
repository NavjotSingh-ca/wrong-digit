"""Builds docs/ from data/ and bin/core.mjs. Run: python3 site.py"""
import html, json, os, shutil

os.chdir(os.path.dirname(os.path.abspath(__file__)))
finds = json.load(open("data/proven.json"))
e = html.escape

def mark(wrong, right):
    """the wrong number with the pencil on the digits that differ"""
    a, b = wrong, right
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[len(a) - 1 - j] == b[len(b) - 1 - j]:
        j += 1
    old, new = a[i : len(a) - j], b[i : len(b) - j]
    pen = f'<del>{e(old)}</del>' if old else '<del class="gap"></del>'
    note = e(new) if new else "delete"
    return f'<span class="num" aria-hidden="true">{e(a[:i])}<span class="fix">{pen}<ins>{note}</ins></span>{e(a[len(a) - j:]) if j else ""}</span><span class="hide">{e(wrong)} should be {e(right)}</span>'

serious = ["growth", "ralston", "rkf45", "j1", "iodine", "earth", "robertson", "moon"]
order = [f for i in serious for f in finds if f["id"] == i] + [f for f in finds if f["id"] not in serious]

def row(f):
    return f'''<li id="{f['id']}"><div class="n">{mark(f["wrong"], f["right"])}</div><div class="t"><h3>{e(f["what"])}</h3><p>{e(f["effect"])}</p><p class="where">{e("; ".join(f["where"]))}</p></div></li>'''

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wrong Digit: mistakes in the numbers that software copies</title>
<meta name="description" content="{len(finds)} wrong digits in published software and one international tide list, each proven by calculation. And a tool that checks your own code.">
<meta property="og:title" content="Wrong Digit">
<meta property="og:description" content="{len(finds)} wrong digits in published software, each proven by calculation. Check your own code too.">
<meta property="og:image" content="https://navjotsingh-ca.github.io/wrong-digit/share.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23e6ede8'/%3E%3Ctext x='16' y='25' font-size='26' text-anchor='middle' font-family='serif' fill='%2316231d'%3E6%3C/text%3E%3Cpath d='M5 26 27 7' stroke='%23c2182b' stroke-width='3.4' stroke-linecap='round'/%3E%3C/svg%3E">
<style>
@font-face {{ font-family: Tables; src: url(old-standard-tt-latin-400-normal.woff2); font-display: swap }}
@font-face {{ font-family: Tables; font-weight: 700; src: url(old-standard-tt-latin-700-normal.woff2); font-display: swap }}
@font-face {{ font-family: Tables; font-style: italic; src: url(old-standard-tt-latin-400-italic.woff2); font-display: swap }}
:root {{ --paper: #e6ede8; --rule: #b4c6bb; --ink: #16231d; --soft: #44584e; --red: #b8142a; --blue: #1d4b94; --sheet: #f3f7f4 }}
* {{ box-sizing: border-box }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font: 1.18rem/1.55 Tables, Georgia, serif }}
main, footer {{ max-width: 60rem; margin: 0 auto; padding: 0 1.25rem }}
h1, h2, h3, p {{ margin: 0; text-wrap: pretty }}
a {{ color: var(--blue) }}
a:focus-visible, button:focus-visible, textarea:focus-visible {{ outline: 3px solid var(--blue); outline-offset: 2px }}
.hide {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%) }}
.num {{ white-space: nowrap; font-variant-numeric: lining-nums tabular-nums }}
.fix {{ position: relative; display: inline-block }}
del {{ text-decoration: none; background: linear-gradient(to top right, transparent 46%, var(--red) 46%, var(--red) 54%, transparent 54%) }}
del.gap::before {{ content: "\\2038"; color: var(--red); background: none }}
del.gap {{ background: none }}
ins {{ position: absolute; left: 50%; bottom: 72%; transform: translateX(-50%) rotate(-3deg); text-decoration: none; color: var(--red); font-style: italic; font-size: .82em; line-height: 1 }}
header {{ padding: 3.2rem 0 2.2rem }}
h1 {{ font-size: clamp(2.5rem, 8vw, 4.6rem); line-height: 1.02; font-weight: 700; letter-spacing: -.01em }}
.table {{ margin: 2.4rem 0 1.6rem; padding: 1.7rem 1.4rem 1.2rem; background: var(--sheet); border-top: 3px double var(--ink); border-bottom: 3px double var(--ink) }}
.table ol {{ list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(7.2rem, 1fr)); gap: 1.4rem .5rem; font-size: clamp(1.5rem, 5vw, 2.1rem); line-height: 1.2 }}
.table li span.m {{ display: block; font-size: .95rem; color: var(--soft) }}
.table p {{ margin-top: 1.1rem; color: var(--soft); font-size: 1.05rem }}
.lead {{ max-width: 41rem; font-size: 1.3rem }}
.lead + .lead {{ margin-top: .8rem }}
section {{ padding: 2.4rem 0; border-top: 1px solid var(--rule) }}
h2 {{ font-size: 1.9rem; line-height: 1.15; margin-bottom: .7rem }}
section > p {{ max-width: 41rem }}
section > p + p {{ margin-top: .7rem }}
.finds {{ list-style: none; margin: 1.4rem 0 0; padding: 0 }}
.finds li {{ display: grid; grid-template-columns: minmax(0, 17rem) minmax(0, 1fr); gap: .3rem 1.6rem; padding: 1.5rem 0 1rem; border-top: 1px solid var(--rule) }}
.finds .n {{ font-size: 1.5rem; line-height: 1.3; padding-top: .35rem }}
.finds h3 {{ font-size: 1.2rem; line-height: 1.3 }}
.finds .where {{ color: var(--soft); font-size: 1.02rem }}
textarea {{ width: 100%; min-height: 11rem; padding: .8rem; border: 1px solid var(--soft); background: var(--sheet); color: var(--ink); font: 1rem/1.45 ui-monospace, Menlo, Consolas, monospace; resize: vertical; margin-top: 1rem }}
button {{ font: inherit; font-weight: 700; padding: .5rem 1.2rem; margin: .7rem .6rem 0 0; border: 2px solid var(--ink); background: var(--ink); color: var(--sheet); cursor: pointer }}
button.second {{ background: none; color: var(--ink) }}
#out {{ margin-top: 1rem; min-height: 1.6rem }}
#out p {{ padding: .5rem 0 }}
pre {{ background: var(--sheet); border-left: 3px solid var(--ink); padding: .8rem 1rem; overflow-x: auto; font: 1rem/1.5 ui-monospace, Menlo, Consolas, monospace; margin: .9rem 0 }}
footer {{ padding: 2rem 1.25rem 3rem; color: var(--soft); border-top: 1px solid var(--rule) }}
@media (max-width: 40rem) {{ .table ol {{ grid-template-columns: 1fr; gap: .9rem }} .table li {{ display: flex; flex-direction: row-reverse; justify-content: flex-end; align-items: baseline }} .table li span.m {{ width: 6.5rem }} .finds li {{ grid-template-columns: 1fr }} header {{ padding-top: 2rem }} }}
</style>
</head>
<body>
<main>
<header>
<h1>One wrong digit, copied for years</h1>
<div class="table">
<ol>
<li><span class="num">84.1996</span><span class="m">20 months</span></li>
<li><span class="num">85.1348</span><span class="m">21 months</span></li>
<li>{mark("6.0477", "86.0477")}<span class="m">22 months</span></li>
<li><span class="num">86.941</span><span class="m">23 months</span></li>
<li><span class="num">87.8161</span><span class="m">24 months</span></li>
</ol>
<p>Average length of boys in cm, as it stands in fdapace 0.6.0, a package for statistics in R.</p>
</div>
<p class="lead">Software is full of long tables that somebody typed or copied: tides, planets, colors, growth charts. When a digit is wrong, nothing crashes. The answers are just wrong.</p>
<p class="lead">This project read the numbers in 132,000 published packages, looked for tables that disagree, and proved by calculation which side is right. It found {len(finds)} mistakes. Most are tiny. Some are not.</p>
</header>

<section>
<h2>The list</h2>
<p>The red pencil shows what is wrong and what belongs there. The versions are the newest ones on 24 December 2026. <a href="https://github.com/NavjotSingh-ca/wrong-digit/blob/main/prove.py">One script</a> proves all {len(finds)}.</p>
<ol class="finds">
{chr(10).join(map(row, order))}
</ol>
</section>

<section id="majority">
<h2>When most of them are wrong</h2>
<p>The Watson formula estimates the water in a man's body. The journal's summary of the paper from 1980 says <span class="num">0.09516</span> for each year of age. The calculators of the Merck Manual, Omni Calculator and many others use <span class="num">0.09156</span>. For a man of 70 that is a quarter of a liter, less than 1%.</p>
<p>Three packages had this number, and the only one with the paper's value looked like the mistake. That is why nothing is on the list just because it is in the minority.</p>
</section>

<section>
<h2>Check your code</h2>
<p>Paste code with a table of numbers. It is compared with 214,846 places in tables on which at least four packages agree. Nothing leaves this page.</p>
<label class="hide" for="code">Code</label>
<textarea id="code" spellcheck="false"></textarea>
<button id="go">Check</button><button id="example" class="second">Use an example</button>
<div id="out" role="status"></div>
<p>For whole folders, with Node 18 or newer:</p>
<pre><code>npx github:NavjotSingh-ca/wrong-digit src/</code></pre>
<p>It ends with 1 when it finds something, so it can also stand in your automatic tests. It can only know tables that others have published too. In a trial, 1,893 digits were changed on purpose in seven packages. It noticed 10% of them. Finding nothing does not mean that every number is right.</p>
</section>

<section>
<h2>How it was done</h2>
<p>For every number, the search looks at the three numbers before it and the three after it. When two packages have the same six neighbors but another number between them, one of the two may be a slip: one digit, two digits swapped, a digit missing, or a wrong power of ten.</p>
<p>That gave 1,304 places in 27,221 packages with tables. Most are no mistakes: newer versions of a table, or numbers that only look alike. An AI (Claude) read them and ran some of the packages. A find is on the list only if a calculation shows that the right number fits and the wrong one does not.</p>
<p>It also found two known mistakes without being told: one in NumPy, fixed in 2026, and one in an astronomy paper of 2011, corrected by its authors in 2012.</p>
<p>What it can't see: a mistake that everybody copied, tables that only one package has, and whole numbers without a decimal point.</p>
</section>
</main>
<footer>
<p>By Navjot Singh and Claude. <a href="https://github.com/NavjotSingh-ca/wrong-digit">Code, data and proofs</a>, MIT license. Is something here wrong? <a href="https://github.com/NavjotSingh-ca/wrong-digit/issues">Tell me</a>.</p>
</footer>
<script type="module">
import {{ checker }} from "./core.mjs";
const $ = (id) => document.getElementById(id), out = $("out");
let tool;
const load = async () => tool ??= checker(new Uint8Array(await (await fetch("tables.bin")).arrayBuffer()), await (await fetch("proven.json")).json());
const say = (...lines) => out.replaceChildren(...lines.map((t) => Object.assign(document.createElement("p"), {{ textContent: t }})));
const go = async () => {{
  if (!$("code").value.trim()) return say("Paste some code first.");
  say("Checking");
  try {{
    const found = (await load()).check($("code").value);
    say(...(found.length ? found.map((x) => `Line ${{x.line}}: ${{x.written}} should ${{x.proven ? "be" : "probably be"}} ${{x.right}}. ${{x.proven ? x.why : `${{x.packages}} packages have that number here`}}.`) : ["Nothing found. Either the numbers are right, or fewer than four packages have this table."]));
  }} catch {{
    say("The tables could not be loaded. Check your connection and try again.");
  }}
}};
$("go").onclick = go;
$("example").onclick = () => {{
  $("code").value = "// Lanczos approximation of the gamma function\\nconst p = [0.99999999999980993, 676.5203681218851, -1259.1392167224028,\\n  771.32342877765313, -176.61502916214059, 12.507343278668905,\\n  -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];";
  go();
}};
</script>
</body>
</html>
'''
open("docs/index.html", "w").write(page)
shutil.copy("bin/core.mjs", "docs/core.mjs")
shutil.copy("data/tables.bin", "docs/tables.bin")
shutil.copy("data/proven.json", "docs/proven.json")
open("docs/.nojekyll", "w").close()
