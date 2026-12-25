---
name: wrong-digit
description: Finds and proves wrong digits in number tables in code (coefficients, weights, color matrices, growth charts, physical constants). Use when code contains long tables of numbers, when you have just typed or copied one, or when someone asks to check constants or coefficients.
---

# Wrong digit

A wrong digit in a table crashes nothing. The answers are just wrong.

The tool gives hints. You give the proof. Never call a number wrong without one.

## Steps

1. Run `npx -y github:NavjotSingh-ca/wrong-digit PATH`. With this plugin it is also at `${CLAUDE_PLUGIN_ROOT}/bin/wrong-digit.mjs`.
2. Run `npx -y github:NavjotSingh-ca/wrong-digit tables PATH`. It lists the long tables. Most numbers can't be checked by the tool, so go through these yourself: read each table and find out what it is.
3. For every hint and every table you know, find something that must be true, and **calculate it with code**. Don't judge digits by eye or from memory: AI models remember long numbers wrongly.
4. Look at what the number does. Is the table used at all? Run the function with both numbers and compare. A wrong number in code that never runs is worth one sentence, not an alarm.
5. Report it: file and line, the number now, the right number, the calculation, and the effect with a number ("0.17% per step"), including when the effect is tiny.

## What must be true

| Table | Check |
|---|---|
| Runge-Kutta weights, quadrature weights | They add up to 1 (or to the length of the interval). Each row of a Butcher table adds up to its c |
| Color matrices | White stays white: rows add up to 1, or row times the white point gives 1. Gray gives 0 in the color rows. Matrix times its inverse gives 1 |
| Wavelets and filters | Sum is the square root of 2 or 2, the sum of squares is 1 or 2. Linear-phase filters are mirrored |
| Polynomial and rational fits (erf, gamma, Bessel) | Calculate the function with many digits (mpmath). The error must be as small as the formula promises, everywhere |
| Statistical tables | Calculate the exact quantile |
| Growth charts, steam, spectra, lookup tables | Differences from one row to the next change slowly |
| Series in astronomy | Frequencies are sums of the basic motions |
| Atomic weights, physical constants | Compare with the official source, and say which year |

## Traps

- **The majority can be wrong.** Twelve packages have the same misprint in a formula for the Moon. Most medical sites have two digits swapped in the Watson formula, compared with the paper.
- **Another version is not a mistake.** Constants and tables are revised (CODATA, IUPAC, EPSG). Check the year first.
- **The source can be wrong.** An international tide list has a wrong digit. The code that copied it did what it should. Say it that way.
- **Shorter is not wrong.** 3.1416 and 3.14159 are both fine.
- If you can't prove it, say so, and name the source that would settle it.
- When a hint is not a mistake, put `wrong-digit ok` in a comment on that line, so that it doesn't come back.
- Don't change a number that other results depend on, and don't open issues in other people's projects, without asking.
