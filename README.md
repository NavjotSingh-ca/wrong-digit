# Wrong Digit

Software is full of long tables of numbers that somebody typed or copied: tides, colors, steam, planets, statistics. When one digit is wrong, nothing crashes. The program just gives a slightly wrong answer, sometimes for years.

This project reads the numbers in tens of thousands of published packages and looks for the same table written in two ways. Then it proves by calculation which one is right.

## First finds

Run `python3 prove.py` to check them yourself.

| Where | Written | Right | What it does |
|---|---|---|---|
| The tide list of the International Hydrographic Organization (8 May 2017), and `@neaps/tide-predictor` and `@slackwater/engine`, which follow it | 1.1029 | 1.0129 | One of the smaller tides, J1, comes out 8 to 11% too big |
| `simulation` (npm), random numbers | 13680 | 13860 | A small error in how binomial numbers are drawn. NumPy had the same slip until version 2.5 |
| `leto-ops` (Rust), Bessel function J0 | 0.000002734… | 0.00002734… | Results for x above 8 are right to about 5 digits instead of 8 |
| YUV colors, in code packed inside `@quantumblack/kedro-viz` and others | 2.02311 | 2.03211 | Blue is off by up to 0.4% |
| `visualguard`, `dsp-audio-metrics`, `color-name-list` (a script) | one digit each | | Too small to notice |

It also found two mistakes that were already known, without being told: NumPy's 13680, and a number printed wrong in an astronomy paper of 2011 and corrected in 2012.

## What it can't do

It only sees a mistake when another package has the right number. Most disagreements are not mistakes: other versions of a table, or numbers that only look alike. So every find is read and calculated before it goes on the list.

Status: a first trial on 45,226 packages from npm, PyPI and crates.io, 23 December 2026.
