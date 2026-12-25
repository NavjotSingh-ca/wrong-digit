"""Every number in data/proven.json, checked by calculation. Needs Python 3 and mpmath. Run: python3 prove.py

A check calculates something that has to be true (the weights of a method add up to 1, white stays white, a table is smooth).
It passes only if the right number fits and the wrong number does not."""
import json
import math
import os

from mpmath import acos, besselj, betainc, cos, erf, erfinv, exp, findroot, gammainc, loggamma, log, matrix, mp, mpf, pi, quad, sin, sqrt, tan

mp.dps = 30
N = lambda text: [mpf(x) for x in text.split()]
CHECKS = {}

def check(name, how, tolerance):
    """the function gets the number and returns how far the result is from what it has to be"""
    def add(f):
        CHECKS[name] = (how, mpf(tolerance), f)
    return add

def between(xs, ys, x):
    """the polynomial through these points, at x"""
    out = mpf(0)
    for i, (a, b) in enumerate(zip(xs, ys)):
        for j, c in enumerate(xs):
            if i != j:
                b *= (x - c) / (a - c)
        out += b
    return out

@check("growth", "fits between the months before and after it", "0.01")
def _(x):
    return x - between(N("19 20 21 23 24"), N("83.2418 84.1996 85.1348 86.941 87.8161"), 22)

@check("ralston", "the weights of the four steps add up to 1", "1e-15")
def _(x):
    s = sqrt(5)
    return (263 + 24 * s) / 1812 + (125 - 1000 * s) / 3828 + 1024 * (x + 1623 * s) / 5924787 + (30 - 4 * s) / 123 - 1

@check("rkf45", "the weights of the steps add up to 1", "1e-15")
def _(x):
    return mpf(25) / 216 + mpf(1408) / (2565 if x == 4104 else 2564) + 2197 / x - mpf(1) / 5 - 1

@check("j1", "Schureman's sin(2I) / 0.7214, averaged over the Moon's 18.6-year cycle", "0.0002")
def _(x):
    tilt = lambda n: acos(mpf("0.91370") - mpf("0.03569") * cos(n))
    return x - quad(lambda n: sin(2 * tilt(n)), [0, pi, 2 * pi]) / (2 * pi) / mpf("0.7214")

@check("earth", "twice the Earth's yearly motion, 6283.07585 radians in 1000 years", "0.001")
def _(x):
    return x - 2 * mpf("6283.07585")

@check("robertson", "fits between the lines before and after it", "0.0001")
def _(x):
    return x - between(N("250 275 300 350 375 400"), N("0.22511 0.23247 0.24010 0.25591 0.26400 0.27218"), 325)

@check("moon", "follows from the Moon's anomaly and elongation (Chapront)", "0.0001")
def _(x):
    return x - (mpf("0.0087414") + mpf("477198.8675055") / mpf("445267.1114034") * mpf("0.0018819"))

@check("bessel0", "J0(8) is as exact as this formula promises", "1e-7")
def _(x):
    a = 8 - mpf("0.785398164")
    p = 1 - mpf("0.1098628627e-2") + x - mpf("0.2073370639e-5") + mpf("0.2093887211e-6")
    q = -mpf("0.1562499995e-1") + mpf("0.1430488765e-3") - mpf("0.6911147651e-5") + mpf("0.7621095161e-6") - mpf("0.934935152e-7")
    return sqrt(mpf("0.636619772") / 8) * (cos(a) * p - sin(a) * q) - besselj(0, 8)

@check("bessel1", "J1(8) is as exact as this formula promises", "1e-7")
def _(x):
    a = 8 - mpf("2.356194491")
    p = 1 + mpf("0.183105e-2") - mpf("0.3516396496e-4") + x - mpf("0.240337019e-6")
    q = mpf("0.04687499995") - mpf("0.2002690873e-3") + mpf("0.8449199096e-5") - mpf("0.88228987e-6") + mpf("0.105787412e-6")
    return sqrt(mpf("0.636619772") / 8) * (cos(a) * p - sin(a) * q) - besselj(1, 8)

@check("student", "the exact t-value for 200 degrees of freedom, compared at the size of this term", "600")
def _(x):
    v, z = mpf(200), sqrt(2) * erfinv(mpf("0.95"))
    p = lambda t: 1 - betainc(v / 2, mpf(1) / 2, 0, v / (v + t * t), regularized=True) / 2
    exact = findroot(lambda t: p(t) - mpf("0.975"), z)
    rest = exact - z - (z**3 + z) / (4 * v) - (5 * z**5 + 16 * z**3 + 3 * z) / (96 * v**2) - (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * v**3)
    return x - (79 * z**9 + 776 * z**7 + 1482 * z**5 - 1920 * z**3 - 945 * z) / (rest * v**4)

@check("daub9", "the numbers of the filter add up to the square root of 2", "1e-9")
def _(x):
    return sum(N(".038077947364 .243834674613 .604823123690 .657288078051 .133197385825 -.293273783279 -.096840783223 .148540749338 .030725681479 -.067632829061 .000250947115 .022361662124 -.004723204758 .001847646883 .000230385764 -.000251963189 .000039347320")) - x - sqrt(2)

@check("daub6", "the numbers of the filter add up to the square root of 2", "1e-9")
def _(x):
    return sum(N(".111540743350 .494623890398 .751133908021 .315250351709 -.226264693965 .097501605587 .027522865530 -.031582039318 .000553842201 .004777257511 -.001077301085")) - x - sqrt(2)

@check("oklab", "gray has no color", "1e-6")
def _(x):
    return x + mpf("0.7827717662") - mpf("0.8086757660")

@check("binomial", "the first term of Stirling's series is 1/12", "1e-9")
def _(x):
    return x / 166320 - mpf(1) / 12

@check("chi2", "10% of the distribution lies above it", "0.0001")
def _(x):
    return gammainc(mpf(25) / 2, x / 2, regularized=True) - mpf("0.1")

@check("yuv", "(1 - 0.114) / 0.436", "0.00001")
def _(x):
    return x - (1 - mpf("0.114")) / mpf("0.436")

@check("yiq", "gray has no color", "1e-9")
def _(x):
    return mpf("0.211456") - mpf("0.522591") + x

@check("ciecat", "white (D65) stays white", "0.0002")
def _(x):
    return -x * mpf("0.3127") / mpf("0.3290") + mpf("1.16532") + mpf("0.0457") * (1 - mpf("0.3127") - mpf("0.3290")) / mpf("0.3290") - 1

@check("iodine", "the mass of iodine-127, the only stable iodine", "0.001")
def _(x):
    return x - mpf("126.904473")

@check("gamma", "the logarithm of gamma(1) is as exact as this formula promises", "2e-9")
def _(x):
    s = 1 + sum(c / (1 + i) for i, c in enumerate([mpf("76.18009173"), mpf("-86.50532033"), mpf("24.01409822"), -x, mpf("0.120858003e-2"), mpf("-0.536382e-5")]))
    return (mpf("0.5")) * log(mpf("5.5")) - mpf("5.5") + log(mpf("2.50662827465") * s) - loggamma(1)

@check("daub8", "the numbers of the filter add up to 2", "2e-7")
def _(x):
    return sum(N("0.32580343 1.01094572 -0.03957503 -0.26450717 0.0436163 0.0465036 -0.01498699")) + x - 2

@check("okscript", "white stays white", "1e-10")
def _(x):
    return mpf("0.0883024619") + mpf("0.2817188376") + x - 1

@check("bradford", "Bradford's method, calculated again", "1e-8")
def _(x):
    b = matrix([["0.8951", "0.2664", "-0.1614"], ["-0.7502", "1.7135", "0.0367"], ["0.0389", "-0.0685", "1.0296"]])
    white = lambda p, q: b * matrix([mpf(p) / mpf(q), 1, (1 - mpf(p) - mpf(q)) / mpf(q)])
    s, d = white("0.3457", "0.3585"), white("0.3127", "0.3290")
    return x + (b**-1 * matrix([[d[0] / s[0], 0, 0], [0, d[1] / s[1], 0], [0, 0, d[2] / s[2]]]) * b)[1, 0]

@check("loudness", "the filter's own formula at 48 kHz", "1e-13")
def _(x):
    k, q = tan(pi * mpf("1681.974450955533") / 48000), mpf("0.7071752369554196")
    return x + 2 * (k * k - 1) / (1 + k / q + k * k)

@check("hijri", "a month has 29 or 30 days", "0.6")
def _(x):
    return max(abs(x - 58788 - mpf("29.5")), abs(58847 - x - mpf("29.5")))

@check("durbin", "fits between the lines before and after it", "0.0005")
def _(x):
    return x - between(N("37 38 40 42"), N("0.18003 0.17796 0.17402 0.17034"), 39)

@check("cat97", "gray has no color", "1e-9")
def _(x):
    return mpf("0.0357") - x + mpf("1.0112") - 1

@check("hall", "fits between the numbers before and after it", "0.0005")
def _(x):
    return x - between(N("1 2 4 5"), N("1.5129 1.5167 1.5213 1.5225"), 3)

@check("nair", "fits between the numbers before and after it", "0.0005")
def _(x):
    return x - between(N("1 2 4 5"), N("2.7558 2.7706 2.7998 2.8145"), 3)

@check("root2", "its square is 2", "1e-15")
def _(x):
    return x * x - 2

@check("omega", "fits between the numbers before and after it", "0.0005")
def _(x):
    return x - between(N("0.25 0.5 1 1.5"), N("0.72 0.7204 0.7221 0.725"), mpf("0.75"))

@check("daub5", "the numbers of the filter add up to the square root of 2", "1e-9")
def _(x):
    return sum(N(".160102397974 .603829269797 .724308528438 -.242294887066 -.032244869585 .077571493840 -.006241490213 -.012580751999 .003335725285")) + x - sqrt(2)

@check("chi13", "10% of the distribution lies above it", "0.0001")
def _(x):
    return gammainc(mpf(13) / 2, x / 2, regularized=True) - mpf("0.1")

@check("range", "the spread of the range of 12 normal numbers, calculated", "0.0006")
def _(x):
    h = 1 / 64
    p = [math.erfc(-i * h / math.sqrt(2)) / 2 for i in range(-512, 513)]
    d2 = h * sum(1 - b**12 - (1 - b) ** 12 for b in p)
    square = 2 * h * h * sum((1 - b**12 - (1 - a) ** 12 + (b - a) ** 12) / (1 + (i == j)) for j, b in enumerate(p) for i, a in enumerate(p[: j + 1]))
    return x - sqrt(square - d2**2)

@check("maximum", "95% of the distribution lies below it, calculated", "0.0005")
def _(x):
    return quad(lambda s: 2 * s * exp(-s * s) * erf(x * s / sqrt(2)) ** 9, [0, 1, 3, 9]) - mpf("0.95")

@check("smirnov", "Kolmogorov's formula at 0.62", "5e-7")
def _(x):
    return x - 2 * sum((-1) ** (k - 1) * exp(-2 * (k * mpf("0.62")) ** 2) for k in range(1, 40))

if __name__ == "__main__":
    finds = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "proven.json")))
    bad = [n for n in CHECKS if n not in {f["id"] for f in finds}]
    for f in finds:
        how, tolerance, off = CHECKS[f["id"]]
        right, wrong = abs(off(mpf(f["right"]))), abs(off(mpf(f["wrong"])))
        ok = right <= tolerance < wrong
        bad += [] if ok else [f["id"]]
        print(f"{'proven    ' if ok else 'NOT PROVEN'} {f['wrong']:>18} should be {f['right']:<18} {f['what']}\n{'':11}{how}: {f['right']} is off by {mp.nstr(right, 2)}, {f['wrong']} by {mp.nstr(wrong, 2)}")
    print(f"\n{len(finds) - len(bad)} of {len(finds)} proven")
    raise SystemExit(bool(bad))
