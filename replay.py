"""Regenerate the 900 physician response times of Table S1 (jcm-4153881-supplementary.xlsx,
sheet "Table S1. Complete_Data", columns Surg01_T ... Emrg10_T) with NumPy's legacy generator.

One program, seeded once with 42. For each physician, in column order, it takes one standard
normal draw that is not printed as a time, then 30 normal(95, 25) draws, one per question.
Times are rounded to 0.1 s and draws below 30 s are printed as 30.0.

Reads table_s1_complete_data.csv, writes compare.csv, and exits non-zero unless every one of
the 900 published times equals the generated time at the printed precision.
"""

import csv
import sys

import numpy as np

PHYSICIANS = ([f"Surg{i:02d}" for i in range(1, 11)]
              + [f"Gast{i:02d}" for i in range(1, 11)]
              + [f"Emrg{i:02d}" for i in range(1, 11)])

with open("table_s1_complete_data.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
published = {p: [float(r[f"{p}_T"]) for r in rows] for p in PHYSICIANS}
q_ids = [r["Q_ID"] for r in rows]

# ---- the generating program -------------------------------------------------------------
np.random.seed(42)
raw = {}        # unrounded draws, 95 + 25 * z
printed = {}    # what the sheet shows
for p in PHYSICIANS:
    np.random.normal()                       # one draw per physician, not a printed time
    t = np.random.normal(95, 25, 30)         # 30 response times, one per question
    raw[p] = t
    printed[p] = np.maximum(np.round(t, 1), 30.0)
# ------------------------------------------------------------------------------------------

n_ok = n_floor = 0
mismatches = []
header = ["Q_ID"]
for p in PHYSICIANS:
    header += [f"{p}_T_published", f"{p}_T_generated", f"{p}_T_diff"]
out = []
for q in range(30):
    line = [q_ids[q]]
    for p in PHYSICIANS:
        pub = published[p][q]
        gen = float(raw[p][q])
        d = pub - gen
        line += [repr(pub), repr(gen), "0" if d == 0 else f"{d:.2e}"]
        if abs(pub - printed[p][q]) < 1e-9:
            n_ok += 1
            if gen < 30:
                n_floor += 1
        else:
            mismatches.append((p, q_ids[q], pub, gen))
    out.append(line)

with open("compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(out)

for g, prefix in enumerate(["Surg", "Gast", "Emrg"]):
    cols = [p for p in PHYSICIANS if p.startswith(prefix)]
    ok = sum(abs(published[p][q] - printed[p][q]) < 1e-9 for p in cols for q in range(30))
    first, last = 31 * 10 * g, 31 * 10 * (g + 1) - 1
    print(f"{cols[0]}_T-{cols[-1]}_T (stream draws {first}-{last}): {ok} of {30 * len(cols)} times reproduced")
print(f"round(95 + 25 z, 1): {n_ok - n_floor} cells; draw below 30 printed as 30.0: {n_floor} cells")
for m in mismatches:
    print("MISMATCH", m)
print(f"{n_ok} of 900 published response times reproduced by np.random.seed(42), normal(95, 25)")
sys.exit(0 if n_ok == 900 else 1)
