# Wrong Digit

Software is full of long tables of numbers that somebody typed or copied: tides, planets, colors, growth charts, statistics. When a digit is wrong, nothing crashes. The answers are just wrong, sometimes for years.

This tool points to such numbers in your code and says why they look wrong.

```
npx github:NavjotSingh-ca/wrong-digit src/
```

```
src/calendar.js:181  58717 should probably be 58817 (one digit): the numbers before and after it run smoothly
```

That one is real. Because of it, a published calendar package says "130 Rabiul Akhir 1441". No month has 130 days.

Run on 132,000 published packages, the tool and its first version led to 36 mistakes, each proven by calculation. **[See them on the website](https://navjotsingh-ca.github.io/wrong-digit/)**, or check a table there without installing anything.

## How it knows

It does not know your numbers. It knows how tables behave.

| Check | What it looks for |
|---|---|
| Smooth | Numbers that grow evenly have a sudden jump, and one changed digit would remove it |
| Rows and columns | A number fits neither its row nor its column, and both say the same number belongs there |
| Sums | Weights, filters and color tables: every row adds up to 1, 0, 2 or the square root of 2, and one row does not |
| Mirrored | A list reads the same from both ends, except in one place |
| Famous numbers | The digits of pi are right, then one is wrong, then they are right again |
| Twice | The same table stands in your project two times, with one number different |
| Other packages | 214,846 places in tables on which at least four published packages agree. Yours says something else |

It needs Node 18, installs nothing else and sends nothing. It ends with 0 when it found nothing, 1 when it found something and 2 when it could not check. `--json` gives the result as JSON. A line with `wrong-digit ok` in a comment is left alone.

## How good is it?

- On 25 December 2026 it went through 127,960 packages (6 million files) without comparing them with each other. It raised 68 flags. 48 were real slips, 20 were not. A flag is a reason to look, not a proof.
- When 978 digits were changed on purpose in ten real lookup tables, it noticed half of them.
- In whole packages, where most numbers stand alone, it noticed one in ten (240 of 2,415). Finding nothing does not mean that all numbers are right.

## Let an AI prove it

Most single numbers can only be checked by someone who knows what they are. For that there is a guide for AI agents: read each long table, find something that must be true, calculate it, then measure the effect. In Claude Code:

```
/plugin marketplace add NavjotSingh-ca/wrong-digit
/plugin install wrong-digit@wrong-digit
```

Then say "check the numbers in this project". Other agents can read [the guide](skills/wrong-digit/SKILL.md) directly. `wrong-digit tables src/` lists the long tables for them.

## In your automatic tests

```yaml
- uses: NavjotSingh-ca/wrong-digit@main
  with: { path: src }
```

## The list

Newest versions on 25 December 2026. `pip install mpmath && python3 prove.py` proves every line. Six have been confirmed and fixed by the projects themselves since they were reported on 24 December.

| Written | Right | What | Where | Effect |
|---|---|---|---|---|
| 6.0477 | 86.0477 | Average length of boys at 22 months, in cm (WHO growth standard) | fdapace 0.6.0 (R) | A boy of exactly average length gets a z-score of about 27 instead of 0. Ages near 22 months are off too. |
| 58717 | 58817 | First day of Rabi al-thani 1441 in the Islamic calendar of Southeast Asia, as a day count | islamic-date 0.1.8 (npm) | For 59 days, from 31 October to 28 December 2019, it gives dates such as "130 Rabiul Akhir 1441". |
| 778 | 0.778 | Control chart for ranges, 12 values in a group (d3) | SSDforR 2.5 (R, social work research) | With 12 values per phase the limits of the chart are a thousand times too far away, so nothing is ever out of control. |
| 17595 | 0.17595 | Durbin's table for the CUSUM of squares test, 39 and 5% | dLagM 1.1.13 (R) | Fifteen numbers in this table lost their leading "0.", and one lost a digit (0.594 instead of 0.1594). With these limits the test can never fail. The package's own plot uses a column without mistakes. |
| 3356 | 3346 | Ralston's method for differential equations | mathru 0.16.2 (Rust) | Every step goes 0.17% too far, so smaller steps don't make the answer better. |
| 8.83 | 8.38 | Studentized maximum modulus, 9 comparisons and 2 degrees of freedom, 5% | WRS2 1.1-7 (R, robust statistics) | With 9 comparisons and between 2 and 3 degrees of freedom, confidence intervals come out up to 5% too wide. The other 512 numbers in this table are right. |
| 0.00469 | 0.0469 | CAT97s color adaptation | color-space 3.6.0 (npm); @grewer/color-space, a copy (npm); @omnidyon/color-utilities 1.0.4 (npm) | White no longer stays white: blue comes out 4% too strong. **[Confirmed and fixed by color-space](https://github.com/colorjs/color-space/issues/74)** |
| 1.6194 | 1.5194 | Hall-Wellner confidence bands for survival curves, 99%. Also 1.3954 instead of 1.3984, and 1.6139 instead of 1.6169 | km.ci 0.5-6 (R, medical statistics) | Bands that use this place in the table are up to 6.6% too wide. |
| 1.1029 | 1.0129 | Size of the J1 tide over the Moon's 18.6-year cycle | tide list of the International Hydrographic Organization, 8 May 2017; @neaps/tide-predictor 0.11.0 (npm); @slackwater/engine 1.0.0-beta.16 (npm) | This tide, one of the smaller ones, comes out 8 to 11% too big. **[Confirmed and fixed by Slackwater](https://github.com/openwatersio/slackwater/issues/653)** |
| 129.9045 | 126.9045 | Weight of iodine | bpv-chemistry-pack 0.0.6 (npm) | Every calculation with iodine is off by 2.4%. |
| 12556.1517 | 12566.1517 | Second overtone of the Earth's year (also 12556.15 further down) | PyMeeus 0.5.12 (Python) | The Earth's place for the standard equinox J2000.0 is off by up to 54 arcseconds in the year 1900, and by less near 2000. |
| 0.24702 | 0.24792 | Color of light at 3077 kelvin in Robertson's table. The slip comes from a color science handbook | Little CMS (cmswtpnt.c), and copies in lcms2-sys (Rust), python-lcms2 and pylibjpeg-openjpeg (Python) | A color temperature near 3100 K comes out up to 23 K wrong. **[Confirmed and fixed by Little CMS](https://github.com/mm2/Little-CMS/issues/653)** |
| 4101 | 4104 | Runge-Kutta-Fehlberg method. The 2564 next to it should be 2565 | au 0.10.0 (Rust, control systems) | Every step goes 0.06% too far. |
| 0.1017438 | 0.0107438 | Moon's mean anomaly at new and full moon | Swiss Ephemeris (swecl.c, three places), and 12 packages that contain it | Off by 0.09 degrees one century from 2000 and by 9 degrees ten centuries away. The formula belongs to the eclipse search. I did not measure what is left in its results. |
| 0.000002734510407 | 0.00002734510407 | Bessel function J0 | leto-ops 0.57.1 (Rust) | Results near x = 8 are off by 0.000004 instead of less than 0.0000001. **[Confirmed and fixed by Leto](https://github.com/ryancinsight/leto/issues/600)** |
| 0.00002457520174 | 0.000002457520174 | Bessel function J1 | leto-ops 0.57.1 (Rust) | Results near x = 8 are off by 0.000005 instead of less than 0.0000001. **[Confirmed and fixed by Leto](https://github.com/ryancinsight/leto/issues/600)** |
| 96160 | 92160 | Student's t-distribution, last term of a series | digifi 3.0.16 (Rust, finance) | The last term is 4% too small. The term before it has other mistakes, which matter more. |
| 0.004881503682 | 0.004281503682 | Daubechies wavelet with 9 vanishing moments | Rwave 2.6-5 (R) | The filter's numbers no longer add up to the square root of 2, so a signal is not rebuilt exactly. |
| 0.129766967567 | 0.129766867567 | Daubechies wavelet with 6 vanishing moments | Rwave 2.6-5 (R) | An error of 0.0000001. |
| 0.02599040371 | 0.0259040371 | OKLab color | kolor 0.1.9 and kolor-64 0.1.9 (Rust) | Gray is no longer exactly gray: it gets a slight yellow value. |
| 13680 | 13860 | Random numbers from a binomial distribution | simulation 9.0.0 (npm) | A very small bias. NumPy had the same slip and fixed it in version 2.5. **[Confirmed and fixed by simulation](https://github.com/scottfr/simulation/issues/15)** |
| 34.28 | 34.38 | Chi-squared table, 25 degrees of freedom, 10% | @antv/data-set, jandas, spm-simple-statistics and w-geo (npm), which contain an old copy of simple-statistics | The limit is 0.3% too low. simple-statistics itself is right today. |
| 2.02311 | 2.03211 | Blue in YUV colors | react-base16-styling (npm), and 12 packages that contain the same code, among them streamlit, voila and @quantumblack/kedro-viz | Blue is up to 0.4% too weak. |
| 0.31135 | 0.311135 | YIQ color | colorscience 1.0.9 (R) | Gray gets a color value of 0.0002 instead of 0. |
| 0.2663 | 0.2263 | CIECAT94 color adaptation | @omnidyon/color-utilities 1.0.4 (npm) | White no longer stays white: 4% off. |
| 1.231739156 | 1.231739516 | Gamma function | Rcurvep 1.3.2 (R) | An error of about 0.0000001. |
| 0.8922014 | 0.89220014 | Daubechies wavelet D8 | mahotas 1.4.19 (Python) | An error of 0.000001. |
| 0.6299787995 | 0.6299787005 | OKLab color | color-name-list (npm), in a script of its own | Too small to notice. |
| 0.0283697594 | 0.0283697094 | Color of a D50 white on a D65 screen | visualguard 3.7.0 (npm) | Too small to notice. |
| 1.69065929318281 | 1.69065929318241 | Loudness filter (ITU-R BS.1770) | dsp-audio-metrics 0.1.1 (npm) | Too small to notice. |
| 2.7582 | 2.7852 | Nair's confidence bands for survival curves, 95% | km.ci 0.5-6 (R, medical statistics) | Bands that use this place in the table are up to 1% too narrow. |
| 1.414135623730950488 | 1.414213562373095048 | The square root of 2 | SuppDists 1.1-9.9 (R); Haplin 7.3.2 (R, genetics), a copy | The density of the correlation coefficient is 0.006% too high. |
| 0.1211 | 0.7211 | How molecules bounce off each other (collision integral), for the viscosity of gases | jasali 2.3.4 (npm, chemistry) | Only polar gases at a very high temperature reach this place in the table. There the viscosity comes out up to 6 times too high. |
| 0.138428143901 | 0.138428145901 | Daubechies wavelet with 5 vanishing moments | Rwave 2.6-5 (R) | An error of 0.000000002. |
| 19.218 | 19.812 | Chi-squared table, 13 degrees of freedom, 10%. Also 43.280 instead of 43.820, and 9.2236 instead of 9.236 | OjaNP 2.0 (R) | Used only for data with 13 dimensions, where the limit is 3% too low. |
| 0.836775 | 0.836745 | Kolmogorov-Smirnov distribution at 0.62 | waveslim 1.8.5 (R); wavethresh 4.7.3 (R) | Too small to notice. The other 171 numbers in this table are right. |

Some slips are too small or too far from use to be on the list, such as digits of pi in survival, adehabitatHR, Radviz and the Bullet physics library, and Euler's constant gamma in rriskDistributions.

## When most of them are wrong

The Watson formula estimates the water in a man's body. [The journal's summary of the paper from 1980](https://ajcn.nutrition.org/article/S0002-9165(23)43745-8/abstract) says 0.09516 for each year of age. [The calculator of the Merck Manual](https://www.merckmanuals.com/medical-calculators/TBW_M_Watson.htm), Omni Calculator and many others use 0.09156. For a man of 70 that is a quarter of a liter, less than 1%. Of the three packages here, the only one with the paper's value looked like the mistake. This one can't be proven by calculation, so it is not on the list.

## How the list was made

1. `search/names.py` lists packages from npm, PyPI, crates.io and CRAN: the most used ones, and those found under words where tables are likely.
2. `search/read.py` and `search/compare.py` keep only the numbers and look for two packages with the same three numbers before and after, but another one in between. That gave 1,304 places.
3. `search/alone.py` runs the checks that need no comparison. That gave 68 flags.
4. An AI (Claude) read every place and ran some of the packages. Most of the 1,304 were no mistakes, but newer versions of a table, or numbers that only look alike.
5. Only what a calculation can prove went on the list.

Nothing in a package is run during the search. It can be repeated with the workflow `Search`. Packages change, so the result will not be exactly the same.

It also found two known mistakes without being told: one in NumPy, fixed in version 2.5, and one in an astronomy paper of 2011, which its authors corrected in 2012.

## If one of these is yours

It happens to everyone: NumPy had one too. If a line is wrong or fixed by now, please [open an issue](https://github.com/NavjotSingh-ca/wrong-digit/issues).

MIT license. The typeface on the website is Old Standard TT (SIL Open Font License).
