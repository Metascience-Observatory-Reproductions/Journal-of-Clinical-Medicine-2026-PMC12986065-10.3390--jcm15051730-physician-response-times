"""Search for the generator behind the right/wrong pattern of Table S1 (columns *_C).

Given each physician's number of wrong answers, try simple ways of choosing which questions are
wrong and count how many of the 30 physicians' wrong-question sets come out exactly. Every
variant is tried from fresh seeds and from the NumPy legacy state left after the 930 normal draws
of replay.py. Prints the best count per variant; 30 would mean the pattern is reproduced.
"""
import csv
import random

import numpy as np

PHYSICIANS = ([f"Surg{i:02d}" for i in range(1, 11)] + [f"Gast{i:02d}" for i in range(1, 11)]
              + [f"Emrg{i:02d}" for i in range(1, 11)])
with open("table_s1_complete_data.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
C = np.array([[int(r[f"{p}_C"]) for p in PHYSICIANS] for r in rows])
n_wrong = 30 - C.sum(axis=0)
wrong = [set(np.flatnonzero(C[:, k] == 0).tolist()) for k in range(30)]
SEEDS = [42, 0, 1, 7, 99, 100, 123, 1234, 12345, 2024, 2025, 2026]


def score(sets):
    return sum(set(map(int, s)) == w for s, w in zip(sets, wrong))


def legacy_variants(rs_factory):
    out = {}
    rs = rs_factory()
    out["choice(30, k, replace=False)"] = score([rs.choice(30, n_wrong[k], replace=False) for k in range(30)])
    rs = rs_factory()
    out["permutation(30)[:k]"] = score([rs.permutation(30)[:n_wrong[k]] for k in range(30)])
    rs = rs_factory()
    out["argsort(random_sample(30))[:k]"] = score([np.argsort(rs.random_sample(30))[:n_wrong[k]] for k in range(30)])
    rs = rs_factory()
    out["argsort(-random_sample(30))[:k]"] = score([np.argsort(-rs.random_sample(30))[:n_wrong[k]] for k in range(30)])
    return out


best = {}


def keep(prefix, res):
    for name, s in res.items():
        key = f"{prefix} {name}"
        best[key] = max(best.get(key, 0), s)


for seed in SEEDS:
    keep("RandomState(seed)", legacy_variants(lambda: np.random.RandomState(seed)))


def after_times():
    rs = np.random.RandomState(42)
    rs.standard_normal(930)
    return rs


keep("RandomState(42) after 930 normals", legacy_variants(after_times))

for seed in SEEDS:
    g = np.random.default_rng(seed)
    keep("default_rng(seed)", {"choice(30, k, replace=False)": score([g.choice(30, n_wrong[k], replace=False) for k in range(30)])})
    g = np.random.default_rng(seed)
    keep("default_rng(seed)", {"permutation(30)[:k]": score([g.permutation(30)[:n_wrong[k]] for k in range(30)])})
    g = np.random.default_rng(seed)
    keep("default_rng(seed)", {"argsort(random(30))[:k]": score([np.argsort(g.random(30))[:n_wrong[k]] for k in range(30)])})
    random.seed(seed)
    keep("random.seed(seed)", {"random.sample(range(30), k)": score([random.sample(range(30), int(n_wrong[k])) for k in range(30)])})

for key, s in best.items():
    print(f"{key}: best {s} of 30 physicians")
print(f"seeds tried: {SEEDS}")
