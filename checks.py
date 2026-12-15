"""Consistency checks on the supplementary workbook (jcm-4153881-supplementary.xlsx).

Reads the transcribed CSVs in this repository and prints numbered observations.
Observation 2 uses the NumPy stream of replay.py (seed 42); the others need no generator.
"""
import csv

import numpy as np

S1 = "table_s1_complete_data.csv"
S2 = "table_s2_question_analysis.csv"
S3 = "table_s3_participant_stats.csv"
S4 = "table_s4_overall_statistics.csv"

PREFIXES = ["Surg", "Gast", "Emrg"]
GROUPS = ["General Surgery", "Gastroenterology", "Emergency Medicine"]
IDS = [f"{p}{i:02d}" for p in PREFIXES for i in range(1, 11)]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


s1 = read(S1)
s2 = read(S2)
s3 = read(S3)
with open(S4, newline="", encoding="utf-8") as f:
    s4 = list(csv.reader(f))

T = np.array([[float(r[f"{p}_T"]) for p in IDS] for r in s1])       # 30 questions x 30 physicians
C = np.array([[int(r[f"{p}_C"]) for p in IDS] for r in s1])
R = np.array([[r[f"{p}_R"] for p in IDS] for r in s1])
answer = np.array([r["Correct_Answer"] for r in s1])
difficulty = np.array([r["Difficulty"] for r in s1])
domain = np.array([r["Domain"] for r in s1])
ncorrect = C.sum(axis=0)

n_obs = 0


def obs(title):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {title}")


# 1. the floor at 30 s
obs("Response times: the cells printed as 30.0 s are the draws that fall below 30")
z = np.random.RandomState(42).standard_normal(930)
at30 = np.argwhere(T == 30.0)
print(f"   cells equal to 30.0: {len(at30)}; lowest other value: {T[T > 30].min():.1f} s")
for q, k in at30:
    draw = 31 * k + 1 + q
    print(f"   {IDS[k]}_T, Q{q + 1}: published 30.0, 95 + 25*z[{draw}] = {95 + 25 * z[draw]:.3f}")
print(f"   values of 95 + 25*z below 30 among the 900 time draws: "
      f"{sum(95 + 25 * z[31 * k + 1 + q] < 30 for k in range(30) for q in range(30))}")

# 2. the skipped draw orders the correct-answer counts
obs("The one draw per physician that is not a time (position 31k) orders the correct-answer counts")
skill = z[0::31]
for g in range(3):
    sl = slice(10 * g, 10 * g + 10)
    order = np.argsort(skill[sl])
    counts = ncorrect[sl][order]
    monotone = bool(np.all(np.diff(counts) >= 0))
    print(f"   {GROUPS[g]}: draws sorted ascending -> Total_Correct {counts.tolist()} "
          f"(non-decreasing: {monotone})")
for g, (a, b) in enumerate([(0.823, 0.068), (0.787, 0.074), (0.710, 0.082)]):
    sl = slice(10 * g, 10 * g + 10)
    pred = np.round(30 * (a + b * skill[sl])).astype(int)
    print(f"   round(30*({a} + {b}*draw)) with the paper's Table 2 mean and SD for {GROUPS[g]}: "
          f"{int((pred == ncorrect[sl]).sum())} of 10 counts equal")
A = np.round(np.arange(0.60, 0.95, 0.001), 3)
B = np.round(np.arange(0.030, 0.120, 0.001), 3)
for g in range(3):
    sl = slice(10 * g, 10 * g + 10)
    ok = [(a, b) for a in A for b in B
          if (np.round(30 * (a + b * skill[sl])) == ncorrect[sl]).all()]
    print(f"   {GROUPS[g]}: (a, b) on a 0.001 grid with round(30*(a + b*draw)) = Total_Correct for "
          f"all 10: a {min(o[0] for o in ok)}-{max(o[0] for o in ok)}, "
          f"b {min(o[1] for o in ok)}-{max(o[1] for o in ok)} ({len(ok)} pairs)")

# 3. difficulty
obs("Question difficulty is unrelated to accuracy and to response time in Table S1")
for d in ["Easy", "Medium", "Hard"]:
    m = difficulty == d
    print(f"   {d:6s} ({m.sum():2d} questions): accuracy {100 * C[m].mean():.1f}%, "
          f"mean time {T[m].mean():.1f} s")

# 4. internal consistency of S2, S3, S4 with S1
obs("Tables S2, S3 and S4 are computed from the Table S1 grid")
bad = 0
for k, r in enumerate(s3):
    col = T[:, k]
    if int(r["Total_Correct"]) != ncorrect[k]:
        bad += 1
    if abs(float(r["Mean_Time_sec"]) - round(col.mean(), 1)) > 0.051:
        bad += 1
    if float(r["Min_Time"]) != col.min() or float(r["Max_Time"]) != col.max():
        bad += 1
print(f"   Table S3 (30 physicians): Total_Correct, Mean_Time_sec, Min_Time, Max_Time; mismatches: {bad}")
bad = 0
for q, r in enumerate(s2):
    for g, (c, t) in enumerate([("Surg_Corr", "Surg_Time"), ("Gastro_Corr", "Gastro_Time"),
                                ("Emerg_Corr", "Emerg_Time")]):
        sl = slice(10 * g, 10 * g + 10)
        if int(r[c]) != C[q, sl].sum() or abs(float(r[t]) - round(T[q, sl].mean(), 1)) > 0.051:
            bad += 1
print(f"   Table S2 (30 questions x 3 groups): correct counts and mean times; mismatches: {bad}")
print("   Table S4, printed vs recomputed from S1:")
time_rows = [row for row in s4 if row[0] in GROUPS and row[2] not in ("300",)]
for row in time_rows:
    g = GROUPS.index(row[0])
    tt = T[:, 10 * g:10 * g + 10]
    print(f"     response time: printed Total_Time {row[1]}, Mean/Q {row[2]}, SD {row[3]}, Min {row[4]}, "
          f"Max {row[5]}; from S1: {tt.sum() / 10:.1f}, {tt.mean():.1f}, {tt.std(ddof=1):.1f}, "
          f"{tt.min():g}, {tt.max():g}")
acc_rows = [row for row in s4 if row[0] in GROUPS and row[2] == "300"]
for row in acc_rows:
    g = GROUPS.index(row[0])
    acc = 100 * ncorrect[10 * g:10 * g + 10] / 30
    print(f"     accuracy: printed Correct {row[3]}, Accuracy% {row[4]}, SD {row[5]}; from S1: "
          f"{ncorrect[10 * g:10 * g + 10].sum()}, {acc.mean():.1f}, {acc.std(ddof=1):.1f}")

# 5. paper vs file: accuracy
obs("Accuracy: the article's Table 2 and Results differ from the workbook")
paper = {"General Surgery": ("82.3 ± 6.8", "24.7 ± 2.0", "21-28", 53),
         "Gastroenterology": ("78.7 ± 7.4", "23.6 ± 2.2", "20-27", 64),
         "Emergency Medicine": ("71.0 ± 8.2", "21.3 ± 2.5", "17-25", 87)}
for g, name in enumerate(GROUPS):
    n = ncorrect[10 * g:10 * g + 10]
    acc = 100 * n / 30
    p = paper[name]
    print(f"   {name}: paper {p[0]}% ({p[1]} correct, range {p[2]}, {p[3]} errors); "
          f"workbook {acc.mean():.1f} ± {acc.std(ddof=1):.1f}% ({n.mean():.1f} ± {n.std(ddof=1):.1f} correct, "
          f"range {n.min()}-{n.max()}, {300 - n.sum()} errors)")
print(f"   paper's total human errors: 172 stated, 53 + 64 + 87 = {53 + 64 + 87}; "
      f"workbook: {900 - ncorrect.sum()}")
for q, pe in [(8, "14/30"), (14, "13/30"), (23, "12/30")]:
    print(f"   Question {q}: paper {pe} incorrect; workbook {30 - C[q - 1].sum()}/30 incorrect")

obs("Accuracy by clinical domain: the article's Table 3 differs from the workbook")
paper3 = {"Diagnosis": (78.0, 82.0, 74.0), "Treatment": (88.0, 76.0, 70.0),
          "Complications/Prognosis": (81.0, 78.0, 69.0)}
for dname, vals in paper3.items():
    m = domain == dname
    file_vals = [100 * C[m][:, 10 * g:10 * g + 10].sum(axis=0).mean() / m.sum() for g in range(3)]
    print(f"   {dname}: paper (GS, GE, EM) {vals}; workbook "
          f"({file_vals[0]:.1f}, {file_vals[1]:.1f}, {file_vals[2]:.1f})")

# 6. completion times
obs("Completion time: the article's Results differ from the workbook")
total_min = T.sum(axis=0) / 60
print("   paper: all 47.3 ± 12.8 min (range 28-78); GS 42.1 ± 10.5; GE 48.7 ± 13.2; EM 51.2 ± 14.1")
print(f"   workbook (sum of 30 times per physician): all {total_min.mean():.1f} ± {total_min.std(ddof=1):.1f} min "
      f"(range {total_min.min():.1f}-{total_min.max():.1f})", end="")
for g in range(3):
    t = total_min[10 * g:10 * g + 10]
    print(f"; {['GS', 'GE', 'EM'][g]} {t.mean():.1f} ± {t.std(ddof=1):.1f}", end="")
print()

# 7. responses
obs("Every response cell matches its correctness cell")
print(f"   (R == Correct_Answer) equals C in {int(((R == answer[:, None]).astype(int) == C).sum())} of 900 cells")

# 8. NS-LLM agent confidences
obs("NS-LLM columns: AI_Agent1 and AI_Agent2 are AI_Conf minus and plus 0.010 in every row")
conf = np.array([float(r["AI_Conf"]) for r in s1])
a1 = np.array([float(r["AI_Agent1"]) for r in s1])
a2 = np.array([float(r["AI_Agent2"]) for r in s1])
print(f"   rows with Agent1 = Conf - 0.010: {int(np.sum(np.round(conf - a1, 3) == 0.010))} of 30; "
      f"Agent2 = Conf + 0.010: {int(np.sum(np.round(a2 - conf, 3) == 0.010))} of 30")
print(f"   workbook means: Conf {conf.mean():.3f} ± {conf.std(ddof=1):.3f}, Agent1 {a1.mean():.3f}, Agent2 {a2.mean():.3f}; "
      f"paper: 0.924 ± 0.048, 0.918, 0.931")
full = sum(r["AI_Agreement"] == "Full" for r in s1)
print(f"   'Full' agreement rows: {full} of 30 in the workbook; paper: 27 of 30")

print(f"\n{n_obs} observations.")
