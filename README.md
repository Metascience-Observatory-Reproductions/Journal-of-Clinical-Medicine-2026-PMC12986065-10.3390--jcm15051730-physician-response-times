# Reproducing data in "Performance Comparison of a Neuro-Symbolic Large Language Model System Versus Human Experts in Acute Cholecystitis Management" with a random number generator

**Summary**

- All **900 physician response times** in supplementary Table S1 (30 physicians × 30 questions,
  columns `Surg01_T` to `Emrg10_T`) equal the output of NumPy's legacy generator seeded with 42:
  `np.random.normal(95, 25)`, rounded to 0.1 s, with the 4 draws that fall below 30 s printed as 30.0.
- The draws come from one stream in column order: for each physician, one draw that is not
  printed as a time, then that physician's 30 times.
- The paper presents the file as "individual responses, correctness, and response times for all 30
  human participants" and says "Assessment completion time was recorded for all participants". It
  does not say that any values were simulated.
- The one unprinted draw per physician sorts each specialty's correct-answer counts exactly
  (higher draw, more correct answers) in all three groups.
- The workbook's accuracies, error counts and completion times differ from those printed in the
  article's tables and Results.

**Paper.** Ekingen E., Ucdal M. "Performance Comparison of a Neuro-Symbolic Large Language Model
System Versus Human Experts in Acute Cholecystitis Management." *Journal of Clinical Medicine* 2026;
15(5): 1730. [doi:10.3390/jcm15051730](https://doi.org/10.3390/jcm15051730) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12986065).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the supplementary file from the article page
   (<https://www.mdpi.com/article/10.3390/jcm15051730/s1>; the archive `jcm-15-01730-s001.zip`
   on Europe PMC contains the same workbook). Open `jcm-4153881-supplementary.xlsx`, sheet
   `Table S1. Complete_Data`. The response times are the 30 columns whose headers end in `_T`,
   excluding `AI_Time`: `Surg01_T` (column V) through `Emrg10_T` (column DE), every third column,
   rows 2-31 (one row per question, `Q_ID` 1-30). `table_s1_complete_data.csv` in this repository
   is a transcription of that sheet without the long text columns (vignette, options, explanation),
   so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Journal-of-Clinical-Medicine-2026-PMC12986065-10.3390--jcm15051730-physician-response-times.git
   cd Journal-of-Clinical-Medicine-2026-PMC12986065-10.3390--jcm15051730-physician-response-times
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed
   between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Surg01_T-Surg10_T (stream draws 0-309): 300 of 300 times reproduced
   Gast01_T-Gast10_T (stream draws 310-619): 300 of 300 times reproduced
   Emrg01_T-Emrg10_T (stream draws 620-929): 300 of 300 times reproduced
   round(95 + 25 z, 1): 896 cells; draw below 30 printed as 30.0: 4 cells
   900 of 900 published response times reproduced by np.random.seed(42), normal(95, 25)
   ```
   Success is the last line `900 of 900 ...` and exit status 0. It writes `compare.csv` with the
   published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   np.random.normal()                       # Surg01's first draw, not a printed time
   t = np.random.normal(95, 25, 30)         # Surg01's 30 response times
   print(np.round(t[:5], 1))
   ```
   prints `[ 91.5 111.2 133.1  89.1  89.1]`. These are the first five `Surg01_T` cells of Table S1:

   | cell | Q_ID | published |
   |---|---|---|
   | V2 | 1 | 91.5 |
   | V3 | 2 | 111.2 |
   | V4 | 3 | 133.1 |
   | V5 | 4 | 89.1 |
   | V6 | 5 | 89.1 |

## Dataset

The supplementary workbook has five sheets. The article's Supplementary Materials describe the
first as "Table S1: Complete dataset containing all 30 clinical vignettes with question domains,
difficulty levels, correct answers, TG18-based explanations, NS-LLM system responses with
dual-agent confidence scores and agreement status, and individual responses, correctness, and
response times for all 30 human participants (10 general surgeons, 10 gastroenterologists, 10
emergency medicine physicians)". For each physician it has three columns: response (`_R`),
correct (`_C`) and time (`_T`, seconds).

What the article says about the participants and the times:

- 2.1. Study Design and Setting: "Written informed consent was obtained from all 30 participating
  physicians prior to enrollment."
- Data Collection Procedure: "Human participants received the 30 case-based questions in
  randomized order and were given unlimited time to complete the assessment." and "Responses were
  collected via a secure online platform with unique participant identifiers."
- Results: "Assessment completion time was recorded for all participants to evaluate the
  efficiency of clinical decision-making."
- Data Availability Statement: "The raw data supporting the conclusions of this article will be
  made available by the authors on request."

The only statement about invented material is in 2.1: "all clinical vignettes were hypothetical
case-based scenarios developed for assessment purposes". It concerns the questions, not the
physicians' answers or times.

## Finding

```python
import numpy as np

# Table S1, sheet "Table S1. Complete_Data": response-time columns in sheet order
PHYSICIANS = ["Surg01", "Surg02", "Surg03", "Surg04", "Surg05",
              "Surg06", "Surg07", "Surg08", "Surg09", "Surg10",
              "Gast01", "Gast02", "Gast03", "Gast04", "Gast05",
              "Gast06", "Gast07", "Gast08", "Gast09", "Gast10",
              "Emrg01", "Emrg02", "Emrg03", "Emrg04", "Emrg05",
              "Emrg06", "Emrg07", "Emrg08", "Emrg09", "Emrg10"]

np.random.seed(42)                            # one seed for the whole sheet

times = {}
for p in PHYSICIANS:
    np.random.normal()                        # one draw per physician, not printed as a time
    t = np.random.normal(95, 25, 30)          # column p_T: one time per question, Q_ID 1-30
    t = np.round(t, 1)                        # printed to 0.1 s
    t = np.maximum(t, 30.0)                   # draws below 30 s are printed as 30.0
    times[p + "_T"] = t

for name, column in times.items():
    print(name, column.tolist())
```

- **900 of 900 cells.** Every response time is `normal(mean 95, SD 25)` rounded to one decimal.
  896 cells are the rounded draw itself; 4 cells are 30.0 where the draw is below 30 (13.968,
  27.578, 28.726 and 29.506). No other cell of the sheet is below 33.2 s.
- **Stream positions.** Physician *k* (0-29, in sheet order) uses draws 31*k* to 31*k* + 30: draw
  31*k* is not printed, draws 31*k* + 1 to 31*k* + 30 are questions 1-30. The 30 physicians use draws
  0-929 without a gap.
- **The unprinted draw.** In each specialty, sorting the ten physicians by this draw sorts their
  correct-answer counts (`Total_Correct`, Table S3) in non-decreasing order (observation 2 below).
  The counts are consistent with `round(30 * (a + b * draw))` for a narrow range of `a` and `b` per
  group, but this is a fitted relationship, not a reproduction, and which questions are marked wrong
  is not explained.
- **Derived values.** Tables S2, S3 and S4 recompute exactly from the Table S1 grid (mean, minimum
  and maximum time per physician, mean time per question and group, group totals and SDs), so they
  carry the generated times.
- The paper does not say that any participant data were simulated.

Run and check it as described in "How to reproduce".

## Published vs generated values

Six of the 30 time columns, first three questions, the questions with a floored cell, and the last
three questions; generated values are rounded as printed and floored at 30. `compare.csv` has all
900 cells with the unrounded generated values.

<table>
<tr><th rowspan="2">Q_ID</th><th colspan="2">Surg01_T</th><th colspan="2">Surg03_T</th><th colspan="2">Gast01_T</th><th colspan="2">Gast10_T</th><th colspan="2">Emrg01_T</th><th colspan="2">Emrg10_T</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>91.5</td><td>91.5</td><td>65.1</td><td>65.1</td><td>122.5</td><td>122.5</td><td>96.8</td><td>96.8</td><td>106.8</td><td>106.8</td><td>104.2</td><td>104.2</td></tr>
<tr><td>2</td><td>111.2</td><td>111.2</td><td>115.3</td><td>115.3</td><td>115.6</td><td>115.6</td><td>83.1</td><td>83.1</td><td>142.1</td><td>142.1</td><td>85.2</td><td>85.2</td></tr>
<tr><td>3</td><td>133.1</td><td>133.1</td><td>128.9</td><td>128.9</td><td>115.3</td><td>115.3</td><td>107.0</td><td>107.0</td><td>128.6</td><td>128.6</td><td>95.7</td><td>95.7</td></tr>
<tr><td>12</td><td>101.0</td><td>101.0</td><td>30.0</td><td>30.0</td><td>74.5</td><td>74.5</td><td>71.9</td><td>71.9</td><td>91.0</td><td>91.0</td><td>100.5</td><td>100.5</td></tr>
<tr><td>26</td><td>66.2</td><td>66.2</td><td>81.8</td><td>81.8</td><td>74.4</td><td>74.4</td><td>98.2</td><td>98.2</td><td>30.0</td><td>30.0</td><td>56.9</td><td>56.9</td></tr>
<tr><td>28</td><td>80.0</td><td>80.0</td><td>97.4</td><td>97.4</td><td>105.3</td><td>105.3</td><td>113.1</td><td>113.1</td><td>89.2</td><td>89.2</td><td>104.4</td><td>104.4</td></tr>
<tr><td>29</td><td>87.7</td><td>87.7</td><td>119.2</td><td>119.2</td><td>80.9</td><td>80.9</td><td>107.0</td><td>107.0</td><td>112.4</td><td>112.4</td><td>134.1</td><td>134.1</td></tr>
<tr><td>30</td><td>80.0</td><td>80.0</td><td>77.4</td><td>77.4</td><td>74.4</td><td>74.4</td><td>100.6</td><td>100.6</td><td>141.2</td><td>141.2</td><td>93.4</td><td>93.4</td></tr>
</table>

The four cells printed as 30.0:

| column | Q_ID | published | unrounded draw |
|---|---|---|---|
| Surg03_T | 12 | 30.0 | 29.506 |
| Surg09_T | 14 | 30.0 | 13.968 |
| Emrg02_T | 17 | 30.0 | 28.726 |
| Emrg01_T | 26 | 30.0 | 27.578 |

## Supporting observations (`python checks.py`)

1. **The floor at 30 s.** Exactly the 4 draws below 30 are printed as 30.0; the lowest other time
   in the sheet is 33.2 s.
2. **The unprinted draw orders the correct-answer counts.** Sorted by this draw, the counts are
   22, 23, 24, 24, 24, 26, 26, 26, 28, 28 (general surgery), 22, 22, 23, 23, 24, 24, 24, 24, 27, 27
   (gastroenterology) and 18, 19, 20, 20, 20, 22, 22, 22, 23, 24 (emergency medicine), never
   decreasing. `round(30 × (0.823 + 0.068 × draw))`, using the article's Table 2 mean and SD for
   general surgery (82.3 ± 6.8%), gives all 10 general-surgery counts. The same rule with the Table
   2 values gives 9 of 10 gastroenterology and 6 of 10 emergency-medicine counts; the ranges of
   `a` and `b` that fit all ten counts are 0.787-0.791 / 0.064-0.069 and 0.707-0.715 / 0.064-0.074.
3. **Difficulty makes no difference.** Accuracy is 77.3% on the 5 Easy questions, 77.9% on the 11
   Medium and 78.1% on the 14 Hard; mean time is 100.2, 95.6 and 93.9 s.
4. **Tables S2-S4 are computed from Table S1.** Every per-physician count and time summary in S3,
   every per-question count and mean time in S2, and S4's group totals, means, SDs, minima and
   maxima equal the values recomputed from the S1 grid (0 mismatches).
5. **The article's accuracy figures differ from the workbook.**

   | group | article (Table 2) | workbook | article errors | workbook errors |
   |---|---|---|---|---|
   | General surgery | 82.3 ± 6.8%, range 21-28 correct | 83.7 ± 6.7%, range 22-28 | 53 | 49 |
   | Gastroenterology | 78.7 ± 7.4%, range 20-27 | 80.0 ± 5.9%, range 22-27 | 64 | 60 |
   | Emergency medicine | 71.0 ± 8.2%, range 17-25 | 70.0 ± 6.3%, range 18-24 | 87 | 90 |

   The article states "172 incorrect responses out of 900"; its group counts sum to 204 and the
   workbook has 199. For questions 8, 14 and 23 the article gives 14, 13 and 12 incorrect of 30;
   the workbook has 8, 3 and 8.
6. **Table 3 (accuracy by domain) differs from the workbook.** Diagnosis: article 78.0 / 82.0 /
   74.0% (surgery / gastroenterology / emergency), workbook 87.0 / 76.0 / 71.0. Treatment: 88.0 /
   76.0 / 70.0 against 81.0 / 82.0 / 68.0. Complications: 81.0 / 78.0 / 69.0 against 83.0 / 82.0 /
   71.0.
7. **Completion times differ from the workbook.** The article gives 47.3 ± 12.8 min (range 28–78
   min), and 42.1, 48.7 and 51.2 min by group. Summing each physician's 30 times in the workbook
   gives 47.8 ± 2.3 min (range 43.5-53.9), and 47.4, 47.4 and 48.6 min by group.
8. **Responses and correctness agree.** In all 900 cells, `_C` is 1 exactly when `_R` equals
   `Correct_Answer`.
9. **The NS-LLM agent columns are offsets.** In all 30 rows `AI_Agent1` = `AI_Conf` − 0.010 and
   `AI_Agent2` = `AI_Conf` + 0.010. The workbook's means (0.920 ± 0.044, 0.910, 0.930) differ from
   the article's (0.924 ± 0.048, 0.918, 0.931), and the workbook has 29 rows of "Full" agreement
   against the article's 27 of 30.

## Other values in the workbook

The original screen tested 191 sequences in the workbook and matched only the 30 time columns. The
NS-LLM columns of Tables S1 and S5 (confidence, agent scores and processing time, pooled and per
run; `screen/other_numeric_columns.csv`) were screened again with `rngdetect` 0.6.1 against every
generator and seed of its main index: 44 sequences, no match
(`screen/other_numeric_columns/screen_result.json`). A `--deep` run on the same file stopped at
its 600 s time limit without a match. The correctness (0/1) and response-letter columns are not
numeric and were not screened.

No figure plots the response times (Figures 2-5 show accuracy), so there is no figure comparison.

## Not explained

- **Which answers are marked wrong.** The number of correct answers per physician follows the
  unprinted draw (observation 2), but the pattern of wrong questions and the wrong letter chosen
  were not reproduced. `python search_wrong_answers.py` tries, from the state left after the 930
  normal draws and from fresh seeds (42, 0, 1, 7, 99, 100, 123, 1234, 12345, 2024, 2025, 2026):
  `RandomState.choice` without replacement, `permutation`, and the lowest or highest of 30
  uniforms per physician; `default_rng(seed)` with the first three; and Python's
  `random.sample`. No variant gets more than 1 of the 30 physicians' wrong-question sets right.
- **The exact accuracy rule.** The constants `a` and `b` linking the unprinted draw to the count
  are not identified uniquely for gastroenterology and emergency medicine.
- **The article's own numbers.** The accuracies, error counts, per-question error rates and
  completion times in the article's tables and Results do not equal those recomputed from the
  workbook (observations 5-7).

## Open checks

- Whether the authors hold the online-platform records the Methods describe ("Responses were
  collected via a secure online platform").
- No preprint or earlier version of the paper was searched for.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-12).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `np.random.normal(loc, scale)` in the legacy `RandomState` returns `loc + scale × g`, where `g`
  comes from the polar (Box-Muller) method and is produced in pairs; the second of each pair is
  cached. Because the stream is one call after another with no uniform draws in between, the 930
  normal draws are consecutive values of `RandomState(42).standard_normal(930)`.
- Any uniform draw (`random`, `choice`, `permutation`) between the physicians would change all the
  following normals, so the right/wrong pattern was not drawn from this generator between the
  time columns.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 31)` | — | 1–30 | 30 of 30 |
| F1B2 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 62)` | — | 32–61 | 30 of 30 |
| F1B3 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 124)` | — | 94–123 | 30 of 30 |
| F1B4 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 155)` | — | 125–154 | 30 of 30 |
| F1B5 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 186)` | — | 156–185 | 30 of 30 |
| F1B6 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 217)` | — | 187–216 | 30 of 30 |
| F1B7 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 248)` | — | 218–247 | 30 of 30 |
| F1B8 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 310)` | — | 280–309 | 30 of 30 |
| F1B9 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 341)` | — | 311–340 | 30 of 30 |
| F1B10 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 372)` | — | 342–371 | 30 of 30 |
| F1B11 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 403)` | — | 373–402 | 30 of 30 |
| F1B12 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 434)` | — | 404–433 | 30 of 30 |
| F1B13 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 465)` | — | 435–464 | 30 of 30 |
| F1B14 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 496)` | — | 466–495 | 30 of 30 |
| F1B15 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 527)` | — | 497–526 | 30 of 30 |
| F1B16 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 558)` | — | 528–557 | 30 of 30 |
| F1B17 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 589)` | — | 559–588 | 30 of 30 |
| F1B18 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 620)` | — | 590–619 | 30 of 30 |
| F1B19 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 713)` | — | 683–712 | 30 of 30 |
| F1B20 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 775)` | — | 745–774 | 30 of 30 |
| F1B21 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 806)` | — | 776–805 | 30 of 30 |
| F1B22 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 837)` | — | 807–836 | 30 of 30 |
| F1B23 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 868)` | — | 838–867 | 30 of 30 |
| F1B24 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 899)` | — | 869–898 | 30 of 30 |
| F1B25 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 930)` | — | 900–929 | 30 of 30 |
| F1B26 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 93)` | — | 63–92 | 29 of 29 |
| F1B27 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 279)` | — | 249–278 | 29 of 29 |
| F1B28 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 651)` | — | 621–650 | 29 of 29 |
| F1B29 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 682)` | — | 652–681 | 29 of 29 |
| F1B30 | jcm-4153881-supplementary.xlsx | `np.random.seed(42)`, then `np.random.normal(95, 25, 744)` | — | 714–743 | 29 of 29 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table_s1_complete_data.csv` | Table S1, transcribed (all rows; long text columns left out) |
| `table_s2_question_analysis.csv`, `table_s3_participant_stats.csv`, `table_s4_overall_statistics.csv`, `table_s5_nsllm_all_runs.csv` | Tables S2-S5, transcribed |
| `replay.py` | regenerates the 900 times with NumPy and writes `compare.csv` |
| `compare.csv` | published, generated (unrounded) and diff for each time cell |
| `checks.py` | the supporting observations |
| `search_wrong_answers.py` | the unsuccessful search for the right/wrong pattern |
| `screen/` | input and output of the `rngdetect` screen of the NS-LLM columns |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python search_wrong_answers.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research received no external funding."
