"""
Full Study — Evaluation v2 (post-2026-06-10 remediation)

Implements the improvement plan (notes/project-log.md):
  Phase 3   Train-only leave-one-scenario-out CV feature selection (pooled, parsimony rule)
  Phase 2   Honest metrics: VM miss rate + VM->ATTACK rate, per-scenario attack recall,
            ATTACK precision, NORMAL->ATTACK false-alarm rate; 5-seed mean±std; Wilson 95% CI
            Redesigned B2 (DAI/arpwatch-style binding check) + B4 (premise test: VM-naive RF)
  Phase 2.5 Network-level binding-conflict detector + behavioral∨conflict hybrid

Reads data/full_study/features.csv (produced by full_study_extract.py, F3 fixed).
Usage: python scripts/full_study_eval_v2.py
"""

import os
import math
import warnings
import itertools
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix
from imblearn.over_sampling import SMOTE

FEATURE_COLS = ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10"]
TRAIN_SCENARIOS = ["S1", "S2", "S5", "S6", "S7"]
N_SEEDS = 5
SEEDS = list(range(42, 42 + N_SEEDS))

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "full_study")
FEATURES_CSV = os.path.join(DATA_DIR, "features.csv")


# ── Helpers ───────────────────────────────────────────────────────────────────

def wilson_ci(k, n, z=1.96):
    """Wilson 95% CI for a proportion k/n. Returns (low, high)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def smote_rf(X_tr, y_tr, X_te, seed, n_estimators=200):
    """SMOTE the training set then fit RF; return predictions on X_te."""
    min_count = pd.Series(y_tr).value_counts().min()
    k = min(5, min_count - 1)
    if k >= 1:
        X_tr, y_tr = SMOTE(k_neighbors=k, random_state=seed).fit_resample(X_tr, y_tr)
    clf = RandomForestClassifier(n_estimators=n_estimators, class_weight="balanced",
                                 random_state=seed)
    clf.fit(X_tr, y_tr)
    return clf.predict(X_te)


# ── Phase 3: train-only CV feature selection ──────────────────────────────────

def select_features(train_df, min_size=3, max_size=6, margin=0.01):
    """Leave-one-scenario-out CV on TRAIN only. For each feature subset, pool
    held-out predictions across folds and score Macro-F1 once (avoids degenerate
    single-class folds). Parsimony: among subsets within `margin` of the best
    pooled Macro-F1, pick the smallest (tie-break: lower VM miss rate)."""
    print("\n" + "=" * 64)
    print("PHASE 3 — Train-only LOSO-CV feature selection (pooled, parsimony)")
    print(f"  Folds = {TRAIN_SCENARIOS} | subset sizes {min_size}–{max_size}")
    print("=" * 64)

    folds = {s: train_df[train_df["scenario"] == s] for s in TRAIN_SCENARIOS}
    results = []
    subsets = [c for r in range(min_size, max_size + 1)
               for c in itertools.combinations(FEATURE_COLS, r)]
    for subset in subsets:
        cols = list(subset)
        pooled_true, pooled_pred = [], []
        for held in TRAIN_SCENARIOS:
            tr = pd.concat([folds[s] for s in TRAIN_SCENARIOS if s != held])
            va = folds[held]
            if va.empty:
                continue
            yp = smote_rf(tr[cols].values, tr["label"].values, va[cols].values,
                          seed=42, n_estimators=100)
            pooled_true.extend(va["label"].values)
            pooled_pred.extend(yp)
        yt = np.array(pooled_true); yp = np.array(pooled_pred)
        macro = f1_score(yt, yp, average="macro", zero_division=0)
        vm_miss = ((yt == 1) & (yp != 1)).sum() / max(1, (yt == 1).sum())
        results.append((cols, macro, vm_miss))

    best_macro = max(r[1] for r in results)
    near = [r for r in results if r[1] >= best_macro - margin]
    # parsimony: fewest features, then lower VM miss, then higher macro
    near.sort(key=lambda r: (len(r[0]), r[2], -r[1]))
    chosen = near[0]

    top = sorted(results, key=lambda r: -r[1])[:5]
    print(f"\n  Best pooled Macro-F1 = {best_macro:.3f}; {len(near)} subsets within {margin:.2f}")
    print("  Top-5 by pooled Macro-F1:")
    for cols, m, vmm in top:
        print(f"    {m:.3f}  vm_miss={vmm:.3f}  {'+'.join(cols)}")
    print(f"\n  → SELECTED (parsimony): {'+'.join(chosen[0])}  "
          f"(Macro-F1={chosen[1]:.3f}, vm_miss={chosen[2]:.3f})")
    return chosen[0]


# ── Phase 2.5: network-level binding-conflict detector ────────────────────────

def add_window_conflict(df):
    """A window has a binding conflict if any MAC-row in it has f10==0
    (another MAC in the window claims this MAC's IP). Window id = (scenario,
    split, window_start)."""
    key = ["scenario", "split", "window_start"]
    conflict = df.groupby(key)["f10"].transform(lambda s: (s == 0).any())
    df = df.copy()
    df["win_conflict"] = conflict.astype(int)
    return df


# ── Reporting ─────────────────────────────────────────────────────────────────

def per_scenario_attack_recall(test_df, pred_col):
    rows = []
    for s in sorted(test_df["scenario"].unique()):
        sub = test_df[test_df["scenario"] == s]
        atk = sub[sub["label"] == 2]
        if len(atk) == 0:
            continue
        det = (atk[pred_col] == 2).sum()
        lo, hi = wilson_ci(det, len(atk))
        rows.append((s, len(atk), det, det / len(atk), lo, hi))
    return rows


def main():
    df = pd.read_csv(FEATURES_CSV)
    df = add_window_conflict(df)
    train_df = df[df["split"] == "train"].copy()
    test_df = df[df["split"] == "test"].copy()

    print("=" * 64)
    print("Full Study Evaluation v2")
    print(f"  Total windows: {len(df)}  (train {len(train_df)}, test {len(test_df)})")
    print(f"  Test class dist: {test_df['label_name'].value_counts().to_dict()}")
    print("=" * 64)

    # ── Phase 3 ──────────────────────────────────────────────────────────────
    proposed_feats = select_features(train_df)

    # ── Phase 2: main eval, 5 seeds ──────────────────────────────────────────
    print("\n" + "=" * 64)
    print(f"PHASE 2 — Main evaluation (Proposed = {'+'.join(proposed_feats)})")
    print(f"  {N_SEEDS} seeds, mean±std, Wilson 95% CI on rates")
    print("=" * 64)

    yt = test_df["label"].values
    is_vm = yt == 1
    is_norm = yt == 0
    n_vm, n_norm = is_vm.sum(), is_norm.sum()

    metrics = {k: [] for k in ["macro_f1", "f1_atk", "vm_miss", "vm2atk",
                               "atk_prec", "norm2atk", "acc"]}
    last_pred = None
    for seed in SEEDS:
        yp = smote_rf(train_df[proposed_feats].values, train_df["label"].values,
                      test_df[proposed_feats].values, seed=seed)
        last_pred = yp
        metrics["macro_f1"].append(f1_score(yt, yp, average="macro", zero_division=0))
        metrics["f1_atk"].append(f1_score(yt, yp, labels=[2], average="macro", zero_division=0))
        metrics["acc"].append(accuracy_score(yt, yp))
        metrics["vm_miss"].append(((is_vm) & (yp != 1)).sum() / n_vm)
        metrics["vm2atk"].append(((is_vm) & (yp == 2)).sum() / n_vm)
        metrics["norm2atk"].append(((is_norm) & (yp == 2)).sum() / n_norm)
        pred_atk = (yp == 2).sum()
        metrics["atk_prec"].append(((yp == 2) & (yt == 2)).sum() / max(1, pred_atk))

    print("\n  Metric            mean ± std")
    labels = {"macro_f1": "Macro-F1", "f1_atk": "F1_ATTACK", "acc": "Accuracy",
              "vm_miss": "VM miss rate", "vm2atk": "VM→ATTACK rate",
              "atk_prec": "ATTACK precision", "norm2atk": "NORMAL→ATTACK FA"}
    for k in ["macro_f1", "f1_atk", "acc", "vm_miss", "vm2atk", "atk_prec", "norm2atk"]:
        v = np.array(metrics[k])
        print(f"  {labels[k]:<18} {v.mean():.3f} ± {v.std():.3f}")

    # Wilson CIs on count-based rates (seed-0 prediction for representative counts)
    print("\n  Rate (seed 42) with Wilson 95% CI:")
    yp0 = smote_rf(train_df[proposed_feats].values, train_df["label"].values,
                   test_df[proposed_feats].values, seed=42)
    for name, mask, cond in [
        ("VM miss rate", is_vm, yp0 != 1),
        ("VM→ATTACK rate", is_vm, yp0 == 2),
        ("NORMAL→ATTACK FA", is_norm, yp0 == 2)]:
        k = (mask & cond).sum(); n = mask.sum()
        lo, hi = wilson_ci(k, n)
        print(f"    {name:<18} {k}/{n} = {k/n:.3f}  CI[{lo:.3f}, {hi:.3f}]")

    test_df["pred_proposed"] = yp0

    # Per-scenario attack recall (Proposed, seed 42)
    print("\n  Per-scenario ATTACK recall (Proposed):")
    for s, n, det, rec, lo, hi in per_scenario_attack_recall(test_df, "pred_proposed"):
        print(f"    {s:<4} {det}/{n} = {rec:.3f}  CI[{lo:.3f}, {hi:.3f}]")

    # ── B2: DAI/arpwatch-style binding check ─────────────────────────────────
    # ATTACK if IP-binding conflict (f10==0) OR in-window binding change (f4>0).
    # Else NORMAL_VM if gratuitous-ARP rate f3 > theta (theta from train), else NORMAL.
    theta = train_df[train_df["label"] == 1]["f3"].quantile(0.50)
    f4 = test_df["f4"].values; f10 = test_df["f10"].values; f3 = test_df["f3"].values
    yb2 = np.where((f10 == 0) | (f4 > 0), 2, np.where(f3 > theta, 1, 0))
    test_df["pred_b2"] = yb2
    print("\n  ── B2 (DAI-style: conflict OR binding-change → ATTACK; θ_f3="
          f"{theta:.3f}) ──")
    print(f"    Macro-F1={f1_score(yt, yb2, average='macro', zero_division=0):.3f}  "
          f"VM→ATTACK={(is_vm & (yb2 == 2)).sum()}/{n_vm}="
          f"{(is_vm & (yb2 == 2)).sum()/n_vm:.3f}  "
          f"VM miss={(is_vm & (yb2 != 1)).sum()/n_vm:.3f}")
    for s, n, det, rec, lo, hi in per_scenario_attack_recall(test_df, "pred_b2"):
        print(f"      {s:<4} attack recall {det}/{n} = {rec:.3f}")

    # ── B4: premise test — VM-naive 2-class RF (NORMAL vs ATTACK, no VM data) ──
    print("\n  ── B4 (premise test: 2-class RF trained on S1+S5+S6, NO VM data) ──")
    b4_tr = train_df[train_df["scenario"].isin(["S1", "S5", "S6"])]
    b4_tr = b4_tr[b4_tr["label"] != 1]  # drop any stray VM rows
    yb4 = smote_rf(b4_tr[FEATURE_COLS].values, b4_tr["label"].values,
                   test_df[FEATURE_COLS].values, seed=42)
    vm_to_atk = (is_vm & (yb4 == 2)).sum()
    print(f"    Test VM windows → ATTACK: {vm_to_atk}/{n_vm} = {vm_to_atk/n_vm:.3f}  "
          f"(→NORMAL: {(is_vm & (yb4 == 0)).sum()}/{n_vm})")
    print("    Interpretation: high VM→ATTACK ⇒ premise holds (VM-naive detector "
          "false-alarms on VM); low ⇒ premise needs narrowing.")

    # ── Phase 2.5: conflict detector + hybrid ────────────────────────────────
    print("\n" + "=" * 64)
    print("PHASE 2.5 — Binding-conflict detector + behavioral∨conflict hybrid")
    print("=" * 64)
    # Window-level conflict alarm vs per-MAC RF, attack detection per scenario.
    test_df["pred_hybrid"] = np.where(
        (test_df["pred_proposed"] == 2) | (test_df["win_conflict"] == 1), 2,
        test_df["pred_proposed"])

    print("\n  Per-scenario ATTACK recall: RF-only | conflict-only | hybrid")
    for s in sorted(test_df["scenario"].unique()):
        sub = test_df[test_df["scenario"] == s]
        atk = sub[sub["label"] == 2]
        if len(atk) == 0:
            continue
        rf = (atk["pred_proposed"] == 2).mean()
        cf = (atk["win_conflict"] == 1).mean()
        hy = (atk["pred_hybrid"] == 2).mean()
        print(f"    {s:<4} n={len(atk):<3}  RF={rf:.2f}  conflict={cf:.2f}  hybrid={hy:.2f}")

    # Conflict false alarms on clean (NORMAL/VM) windows
    clean = test_df[test_df["label"] != 2]
    cf_fa = (clean["win_conflict"] == 1).mean()
    print(f"\n  Conflict false-alarm on clean (NORMAL+VM) test windows: "
          f"{(clean['win_conflict']==1).sum()}/{len(clean)} = {cf_fa:.3f}")
    print("  (Caveat: conflict alarm is window-level — flags that a binding clash "
          "exists, not which MAC is the attacker.)")

    print("\n" + "=" * 64)
    print("Done. Numbers above supersede the 2026-05-30 (pre-F3-fix) results.")
    print("=" * 64)


if __name__ == "__main__":
    main()
