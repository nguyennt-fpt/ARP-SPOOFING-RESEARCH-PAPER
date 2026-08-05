"""
Cross-tool + cross-context generalization study.  [v3: Framing A]

Thesis (Framing A): behavioral ARP-spoofing features encode the attack's
MANIFESTATION (tool AND deployment context), not an invariant — so leakage-free
evaluation reveals poor generalization. Demonstrated by robust experiments:

  G3 Random-split baseline — leaky 80/20 on the SAME data (RF + KNN): the
                             'within-distribution illusion' (~1.0) to contrast with LOTO.
  A  Cross-TOOL LOTO        — 4 TRUE tools (arpspoof/bettercap/scapy/lowslow); S9 & S11 are
                             NOT tools (they are context variants), excluded from this axis.
                             multi-seed mean±std + Wilson 95% CI; benign false alarm.
  B  Feature signature      — by tool AND context group; exposes inversion + context morphing.
  C  Tool-count curve       — recall on held-out tool vs k=1..3 training tools (fundamental
                             vs under-coverage).
  D  Feature-class split    — RATE vs RELATIONAL vs ALL.
  E  Cross-CONTEXT (same tool) — train one context, test the other (both directions) +
                             in-sample. arpspoof: S5/S6 isolated vs S9 busy. bettercap:
                             S11 isolated vs S3 busy (auto-skips until S11 is captured).

Effective sample size: windows overlap 2/3 (30s/10s) -> n_eff ~ n/3 (reported).
Usage: python scripts/loto_cross_tool.py [--csv PATH] [--seeds N]
"""

import os
import math
import argparse
import itertools
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, accuracy_score

# 4 TRUE attack tools (network context is a separate axis, see CONTEXTS)
TOOLS = {
    "arpspoof":      ["S5", "S6"],
    "bettercap":     ["S3"],
    "scapy_fakeoui": ["S4"],
    "lowslow":       ["S10"],
}
# Same tool, two contexts (for the cross-context experiment E)
CONTEXTS = {
    "arpspoof":  {"isolated": ["S5", "S6"], "busy": ["S9"]},
    "bettercap": {"isolated": ["S11"],      "busy": ["S3"]},   # S11 auto-skips if absent
}
# Descriptive signature groups (B)
SIG_GROUPS = {
    "arpspoof_isolated (S5,S6)": ["S5", "S6"], "arpspoof_busy (S9)": ["S9"],
    "bettercap_busy (S3)": ["S3"], "bettercap_isolated (S11)": ["S11"],
    "scapy (S4)": ["S4"], "lowslow (S10)": ["S10"],
}
ALL_FEATS  = ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10"]
RATE_FEATS = ["f1", "f2", "f3", "f5", "f8", "f9"]   # behavioral-rate (tool fingerprint)
REL_FEATS  = ["f4", "f10"]                          # relational (binding change / conflict)
DEFAULT_CSV = os.path.join(os.path.dirname(__file__), "..", "data", "full_study", "features.csv")


def wilson_ci(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d
    return (max(0.0, c - h), min(1.0, c + h))


def rf(seed):
    return RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                  random_state=seed, n_jobs=-1)


def recall(model, X):
    return float((model.predict(X) == 1).mean()) if len(X) else float("nan")


def fit_recall(benign, train_atk, test_atk, feats, seeds):
    recs = []
    for s in seeds:
        X = pd.concat([benign[feats], train_atk[feats]])
        y = np.r_[np.zeros(len(benign)), np.ones(len(train_atk))]
        recs.append(recall(rf(s).fit(X, y), test_atk[feats]))
    return float(np.mean(recs)), float(np.std(recs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=DEFAULT_CSV)
    ap.add_argument("--seeds", type=int, default=5)
    args = ap.parse_args()
    seeds = list(range(42, 42 + args.seeds))

    df = pd.read_csv(args.csv)
    df["y"] = (df["label"] == 2).astype(int)
    benign = df[df["y"] == 0]
    allatk = df[df["y"] == 1]
    scen2tool = {s: t for t, ss in TOOLS.items() for s in ss}
    tool_atk = allatk[allatk["scenario"].isin(scen2tool)].copy()
    tool_atk["tool"] = tool_atk["scenario"].map(scen2tool)
    tools = list(TOOLS.keys())

    n = len(df)
    # Infer the actual extraction step from window_start deltas (per scenario) rather
    # than assuming the 2/3-overlap (step=10) config — a non-overlapping (step=30)
    # CSV has no such leakage and n_eff should equal n, not n/3. Diff on the UNIQUE
    # window_start values per scenario (many rows share a window_start, one per MAC).
    WINDOW = 30
    diffs = pd.concat([
        g.dropna().drop_duplicates().sort_values().diff().dropna()
        for _, g in df.groupby("scenario")["window_start"]
    ])
    inferred_step = int(diffs.mode().iloc[0]) if len(diffs) else WINDOW
    n_eff = int(round(n * min(inferred_step, WINDOW) / WINDOW))
    print("=" * 74)
    print(f"Cross-tool + cross-context study | csv={os.path.basename(args.csv)} | seeds={seeds}")
    print(f"  windows n={n} (step={inferred_step}s -> n_eff ~ {n_eff}) | benign={len(benign)}")
    print(f"  TRUE-tool attack windows: {tool_atk['tool'].value_counts().to_dict()}")
    print("=" * 74)

    # ── G3: leaky random-split baseline ──────────────────────────────────────
    print("\n[G3] Random 80/20 split on SAME data (leaky) — within-distribution illusion")
    ra, rf1, ka, kf1 = [], [], [], []
    for s in seeds:
        Xtr, Xte, ytr, yte = train_test_split(df[ALL_FEATS], df["y"], test_size=0.20,
                                              random_state=s, stratify=df["y"])
        m = rf(s).fit(Xtr, ytr); ra.append(accuracy_score(yte, m.predict(Xte)))
        rf1.append(f1_score(yte, m.predict(Xte)))
        k = KNeighborsClassifier(n_neighbors=5).fit(Xtr, ytr)
        ka.append(accuracy_score(yte, k.predict(Xte))); kf1.append(f1_score(yte, k.predict(Xte)))
    print(f"  RF  acc {np.mean(ra):.3f}±{np.std(ra):.3f}  F1 {np.mean(rf1):.3f}  |  "
          f"KNN acc {np.mean(ka):.3f}  F1 {np.mean(kf1):.3f}  (cf. Sumanasekara 0.94)")

    ben_tr, ben_te = train_test_split(benign, test_size=0.30, random_state=42,
                                      stratify=benign["label"])

    # ── A: cross-TOOL LOTO (4 true tools), multi-seed + Wilson CI ────────────
    print("\n[A] Cross-tool LOTO (4 TRUE tools), recall mean±std + Wilson 95% CI, benign FA")
    print(f"{'held-out tool':<16}{'n':>5}{'recall (mean±std)':>20}{'CI(s42)':>16}{'FA':>8}")
    for T in tools:
        te = tool_atk[tool_atk["tool"] == T]
        tr = tool_atk[tool_atk["tool"] != T]
        mu, sd = fit_recall(ben_tr, tr, te, ALL_FEATS, seeds)
        # Wilson on seed-42 counts; FA on held-out benign
        X = pd.concat([ben_tr[ALL_FEATS], tr[ALL_FEATS]]); y = np.r_[np.zeros(len(ben_tr)), np.ones(len(tr))]
        m = rf(42).fit(X, y)
        det = int((m.predict(te[ALL_FEATS]) == 1).sum())
        lo, hi = wilson_ci(det, len(te))
        fa = float((m.predict(ben_te[ALL_FEATS]) == 1).mean())
        flag = "  <- unstable" if sd > 0.10 else ""
        print(f"{T:<16}{len(te):>5}{mu:>13.3f}±{sd:.3f}"
              f"{'['+format(lo,'.2f')+','+format(hi,'.2f')+']':>16}{fa:>8.3f}{flag}")

    # ── B: feature signature by tool AND context ─────────────────────────────
    print("\n[B] Attack-window feature means by tool & context (inversion + context morph)")
    rows = []
    for name, scens in SIG_GROUPS.items():
        sub = allatk[allatk["scenario"].isin(scens)]
        if len(sub):
            rows.append(pd.Series(sub[ALL_FEATS].mean(), name=f"{name} n={len(sub)}"))
    print(pd.DataFrame(rows).round(3).to_string())

    # ── C: tool-count curve (4 tools) ────────────────────────────────────────
    print("\n[C] Recall on held-out tool vs #training tools k (avg over combos & seeds)")
    print(f"{'held-out tool':<16}" + "".join(f"k={k:<6}" for k in range(1, len(tools))))
    for T in tools:
        others = [t for t in tools if t != T]
        te = tool_atk[tool_atk["tool"] == T]
        row = []
        for k in range(1, len(others) + 1):
            vals = [fit_recall(ben_tr, tool_atk[tool_atk["tool"].isin(c)], te, ALL_FEATS, seeds)[0]
                    for c in itertools.combinations(others, k)]
            row.append(np.mean(vals))
        print(f"{T:<16}" + "".join(f"{v:<8.3f}" for v in row))

    # ── D: feature-class split ───────────────────────────────────────────────
    print("\n[D] LOTO recall by feature class — RATE vs RELATIONAL vs ALL (mean over seeds)")
    print(f"{'held-out tool':<16}{'RATE':>8}{'REL':>8}{'ALL':>8}")
    for T in tools:
        te = tool_atk[tool_atk["tool"] == T]; tr = tool_atk[tool_atk["tool"] != T]
        r = {nm: fit_recall(ben_tr, tr, te, fe, seeds)[0]
             for nm, fe in [("RATE", RATE_FEATS), ("REL", REL_FEATS), ("ALL", ALL_FEATS)]}
        print(f"{T:<16}{r['RATE']:>8.3f}{r['REL']:>8.3f}{r['ALL']:>8.3f}")

    # ── E: cross-CONTEXT, same tool ──────────────────────────────────────────
    print("\n[E] Same-tool cross-context: train one context -> test the other (both ways)")
    for tool, ctx in CONTEXTS.items():
        pools = {c: allatk[allatk["scenario"].isin(s)] for c, s in ctx.items()}
        missing = [c for c, p in pools.items() if len(p) == 0]
        if missing:
            print(f"  {tool}: context '{missing[0]}' not captured yet -> SKIP "
                  f"(run S11 then re-extract)" if tool == "bettercap" else f"  {tool}: missing {missing}")
            continue
        cs = list(ctx.keys())
        for src in cs:
            in_mu, _ = fit_recall(ben_tr, pools[src], pools[src], ALL_FEATS, seeds)
            for dst in cs:
                if src == dst:
                    continue
                mu, sd = fit_recall(ben_tr, pools[src], pools[dst], ALL_FEATS, seeds)
                # Wilson 95% CI on seed-42 detection count (same convention as [A])
                m = rf(42).fit(pd.concat([ben_tr[ALL_FEATS], pools[src][ALL_FEATS]]),
                               np.r_[np.zeros(len(ben_tr)), np.ones(len(pools[src]))])
                det = int((m.predict(pools[dst][ALL_FEATS]) == 1).sum())
                lo, hi = wilson_ci(det, len(pools[dst]))
                print(f"  {tool}: train {src}({len(pools[src])}) -> test {dst}({len(pools[dst])}): "
                      f"recall={mu:.3f}±{sd:.3f} CI[{lo:.3f},{hi:.3f}]   (in-sample {src}->{src}={in_mu:.3f})")

    print("\n" + "=" * 74)
    print("Framing A: G3 high + [B] inversion + [E] same-tool cross-context ~0 (in-sample 1.0)")
    print("+ lowslow floor = signature is tool x context, not invariant. Per-tool [A] is")
    print("supporting only (arpspoof unstable). See notes/paper-outline-v3-pivot.md.")
    print("=" * 74)


if __name__ == "__main__":
    main()
