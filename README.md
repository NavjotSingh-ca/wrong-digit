# Wrong Digit

Software is full of long tables of numbers that somebody typed or copied: tides, planets, colors, growth charts. When a digit is wrong, nothing crashes. The answers are just wrong, sometimes for years.

This project read the numbers in 132,000 published packages, looked for tables that disagree, and proved by calculation which side is right. It found 24 mistakes. Most are tiny. Some are not. **[See them on the website](https://navjotsingh-ca.github.io/wrong-digit/)**

## Check your own code

```
npx github:NavjotSingh-ca/wrong-digit src/
```

It compares your tables with 214,846 places in tables on which at least four packages agree, and with the list below. It needs Node 18, installs nothing else and sends nothing. It ends with 0 when it found nothing, 1 when it found something and 2 when it could not check. `--json` gives the result as JSON.

It knows only tables that others have published too. In a trial, 1,893 digits were changed on purpose in seven packages. It noticed 10% of them (47% in mathjs, none in statsmodels). It had one hit in twelve large packages as they are, and that was a comment about this very mistake.

## The list

Newest versions on 24 December 2026. `pip install mpmath && python3 prove.py` proves every line.

| Written | Right | What | Where | Effect |
|---|---|---|---|---|
| 6.0477 | 86.0477 | Average length of boys at 22 months, in cm (WHO growth standard) | fdapace 0.6.0 (R) | A boy of exactly average length gets a z-score of about 27 instead of 0. Ages near 22 months are off too. |
| 3356 | 3346 | Ralston's method for differential equations | mathru 0.16.2 (Rust) | Every step goes 0.17% too far, so smaller steps don't make the answer better. |
| 4101 | 4104 | Runge-Kutta-Fehlberg method. The 2564 next to it should be 2565 | au 0.10.0 (Rust, control systems) | Every step goes 0.06% too far. |
| 1.1029 | 1.0129 | Size of the J1 tide over the Moon's 18.6-year cycle | tide list of the International Hydrographic Organization, 8 May 2017; @neaps/tide-predictor 0.11.0 (npm); @slackwater/engine 1.0.0-beta.16 (npm) | This tide, one of the smaller ones, comes out 8 to 11% too big. |
| 12556.1517 | 12566.1517 | Second overtone of the Earth's year (also 12556.15 further down) | PyMeeus 0.5.12 (Python) | The Earth's place for the standard equinox J2000.0 is off by up to 54 arcseconds in the year 1900, and by less near 2000. |
| 0.24702 | 0.24792 | Color of light at 3077 kelvin in Robertson's table. The slip comes from a color science handbook | Little CMS (cmswtpnt.c), and copies in lcms2-sys (Rust), python-lcms2 and pylibjpeg-openjpeg (Python) | A color temperature near 3100 K comes out up to 23 K wrong. |
| 0.1017438 | 0.0107438 | Moon's mean anomaly at new and full moon | Swiss Ephemeris (swecl.c, three places), and 12 packages that contain it | Off by 0.09 degrees one century from 2000 and by 9 degrees ten centuries away. The formula belongs to the eclipse search. I did not measure what is left in its results. |
| 0.000002734510407 | 0.00002734510407 | Bessel function J0 | leto-ops 0.57.1 (Rust) | Results near x = 8 are off by 0.000004 instead of less than 0.0000001. |
| 0.00002457520174 | 0.000002457520174 | Bessel function J1 | leto-ops 0.57.1 (Rust) | Results near x = 8 are off by 0.000005 instead of less than 0.0000001. |
| 96160 | 92160 | Student's t-distribution, last term of a series | digifi 3.0.16 (Rust, finance) | The last term is 4% too small. The term before it has other mistakes, which matter more. |
| 0.004881503682 | 0.004281503682 | Daubechies wavelet with 9 vanishing moments | Rwave 2.6-5 (R) | The filter's numbers no longer add up to the square root of 2, so a signal is not rebuilt exactly. |
| 0.129766967567 | 0.129766867567 | Daubechies wavelet with 6 vanishing moments | Rwave 2.6-5 (R) | An error of 0.0000001. |
| 0.02599040371 | 0.0259040371 | OKLab color | kolor 0.1.9 and kolor-64 0.1.9 (Rust) | Gray is no longer exactly gray: it gets a slight yellow value. |
| 13680 | 13860 | Random numbers from a binomial distribution | simulation 9.0.0 (npm) | A very small bias. NumPy had the same slip and fixed it in version 2.5. |
| 34.28 | 34.38 | Chi-squared table, 25 degrees of freedom, 10% | @antv/data-set, jandas, spm-simple-statistics and w-geo (npm), which contain an old copy of simple-statistics | The limit is 0.3% too low. simple-statistics itself is right today. |
| 2.02311 | 2.03211 | Blue in YUV colors | react-base16-styling (npm), and 12 packages that contain the same code, among them streamlit, voila and @quantumblack/kedro-viz | Blue is up to 0.4% too weak. |
| 0.31135 | 0.311135 | YIQ color | colorscience 1.0.9 (R) | Gray gets a color value of 0.0002 instead of 0. |
| 0.2663 | 0.2263 | CIECAT94 color adaptation | @omnidyon/color-utilities 1.0.4 (npm) | White no longer stays white: 4% off. |
| 129.9045 | 126.9045 | Weight of iodine | bpv-chemistry-pack 0.0.6 (npm) | Every calculation with iodine is off by 2.4%. |
| 1.231739156 | 1.231739516 | Gamma function | Rcurvep 1.3.2 (R) | An error of about 0.0000001. |
| 0.8922014 | 0.89220014 | Daubechies wavelet D8 | mahotas 1.4.19 (Python) | An error of 0.000001. |
| 0.6299787995 | 0.6299787005 | OKLab color | color-name-list (npm), in a script of its own | Too small to notice. |
| 0.0283697594 | 0.0283697094 | Color of a D50 white on a D65 screen | visualguard 3.7.0 (npm) | Too small to notice. |
| 1.69065929318281 | 1.69065929318241 | Loudness filter (ITU-R BS.1770) | dsp-audio-metrics 0.1.1 (npm) | Too small to notice. |

## When most of them are wrong

The Watson formula estimates the water in a man's body. [The journal's summary of the paper from 1980](https://ajcn.nutrition.org/article/S0002-9165(23)43745-8/abstract) says 0.09516 for each year of age. [The calculator of the Merck Manual](https://www.merckmanuals.com/medical-calculators/TBW_M_Watson.htm), Omni Calculator and many others use 0.09156. For a man of 70 that is a quarter of a liter, less than 1%. Of the three packages here, the only one with the paper's value looked like the mistake. This one can't be proven by calculation, so it is not on the list.

## How it was done

1. `search/names.py` lists packages from npm, PyPI, crates.io and CRAN: the most used ones, and those found under words where tables are likely.
2. `search/read.py` downloads them and keeps only the decimal numbers. Nothing in a package is run.
3. `search/compare.py` looks for places where the three numbers before and the three after are the same in two packages, but the number between them is off by a slip: one digit, two digits swapped, a digit missing, or a wrong power of ten.
4. `search/look.py` prints the code around each place. An AI (Claude) went through all 1,304 and ran some of the packages.
5. Only what a calculation can prove went on the list.

All of it can be repeated with the workflow `Search`, in about half an hour. Packages change, so the result will not be exactly the same.

Most of the 1,304 places are no mistakes. They are newer versions of a table, or numbers that only look alike. Some are wrong numbers in code that is never used, such as two tables in scirs2-special.

It also found two known mistakes without being told: one in NumPy, fixed in version 2.5, and one in an astronomy paper of 2011, which its authors corrected in 2012.

## What it can't see

- A mistake that everybody copied.
- A table that only one package has.
- Whole numbers without a decimal point.
- Whether the package uses the table in the way the effect describes, beyond what was read or run. Where that is open, the list says so.

## If one of these is yours

It happens to everyone: NumPy had one too. If a line is wrong or fixed by now, please [open an issue](https://github.com/NavjotSingh-ca/wrong-digit/issues).

This project is finished. Nothing in it runs by itself.

MIT license. The typeface on the website is Old Standard TT (SIL Open Font License).
