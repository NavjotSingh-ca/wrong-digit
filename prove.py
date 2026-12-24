"""Every wrong digit on the list, proven by calculation. Needs only Python 3 and mpmath. Run: python3 prove.py"""
from mpmath import mp, mpf, pi, cos, sin, acos, quad, sqrt, tan, matrix, besselj
mp.dps = 30
bad = 0
def say(name, wrong, right, calculated, tolerance, how):
    global bad
    w, r, c = mpf(wrong), mpf(right), mpf(calculated)
    ok = abs(r - c) <= tolerance < abs(w - c)
    bad += not ok
    print(f"{'proven' if ok else 'NOT PROVEN'}  {name}\n          written {mp.nstr(mpf(wrong), 16)}, should be {mp.nstr(mpf(right), 16)}, calculated {mp.nstr(c, 14)}  ({how})")

# Tides: the node factor of J1 is sin(2I) / 0.7214, where I is the tilt of the Moon's orbit (Schureman, 1958). Its average over the 18.6 years:
I = lambda N: acos(mpf("0.91370") - mpf("0.03569") * cos(N))
say("J1 tide (IHO list of 2017, @neaps/tide-predictor, @slackwater/engine)", "1.1029", "1.0129", quad(lambda N: sin(2 * I(N)), [0, pi, 2 * pi]) / (2 * pi) / mpf("0.7214"), mpf("0.0002"), "average over the Moon's 18.6-year cycle")

# Binomial random numbers: the first term of Stirling's series is 1/12, written here as a fraction of 166320
say("Binomial random numbers (simulation; NumPy until 2.5)", "13680", "13860", mpf(166320) / 12, 0, "166320 / 12")

# Bessel function J0 for x = 8: the published numbers promise an error below 0.0000001
def J0(third, x=mpf(8)):
    z, y, a = 8 / x, (8 / x) ** 2, x - mpf("0.785398164")
    P = 1 + y * (mpf("-0.1098628627e-2") + y * (mpf(third) + y * (mpf("-0.2073370639e-5") + y * mpf("0.2093887211e-6"))))
    Q = mpf("-0.1562499995e-1") + y * (mpf("0.1430488765e-3") + y * (mpf("-0.6911147651e-5") + y * (mpf("0.7621095161e-6") - y * mpf("0.934935152e-7"))))
    return sqrt(mpf("0.636619772") / x) * (cos(a) * P - z * sin(a) * Q)
say("Bessel function J0 (leto-ops), result for x = 8", J0("0.2734510407e-5"), J0("0.2734510407e-4"), besselj(0, 8), mpf("1e-7"), "with 0.2734510407e-5 instead of 0.2734510407e-4")

# YUV to RGB
say("Blue in YUV colors (inside @quantumblack/kedro-viz and others)", "2.02311", "2.03211", (1 - mpf("0.114")) / mpf("0.436"), mpf("1e-5"), "(1 - 0.114) / 0.436")

# OKLab: white has to stay white, so the row adds up to 1
say("OKLab color (color-name-list, a script)", "0.6299787995", "0.6299787005", 1 - mpf("0.0883024619") - mpf("0.2817188376"), mpf("1e-10"), "the row adds up to 1")

# Bradford adaptation from D50 to D65
B = matrix([["0.8951", "0.2664", "-0.1614"], ["-0.7502", "1.7135", "0.0367"], ["0.0389", "-0.0685", "1.0296"]])
xy = lambda x, y: matrix([mpf(x) / mpf(y), 1, (1 - mpf(x) - mpf(y)) / mpf(y)])
s, d = B * xy("0.3457", "0.3585"), B * xy("0.3127", "0.3290")
M = B ** -1 * matrix([[d[0] / s[0], 0, 0], [0, d[1] / s[1], 0], [0, 0, d[2] / s[2]]]) * B
say("Color of a D50 white (visualguard)", "-0.0283697594", "-0.0283697094", M[1, 0], mpf("1e-8"), "Bradford's method")

# Loudness filter of ITU-R BS.1770, from its analog description at 48 kHz
f, Q = mpf("1681.974450955533"), mpf("0.7071752369554196")
K = tan(pi * f / 48000)
say("Loudness filter (dsp-audio-metrics)", "-1.69065929318281", "-1.69065929318241", 2 * (K * K - 1) / (1 + K / Q + K * K), mpf("1e-13"), "the filter's own formula")
raise SystemExit(bad)
