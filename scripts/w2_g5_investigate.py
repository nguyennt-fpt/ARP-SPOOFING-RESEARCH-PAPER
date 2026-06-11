"""
W2 (label-sensitivity) + G5 (S9 characterization & asymmetry) investigation.

G5a  Same tool, different context: S5/S6 and S9 BOTH run vm_attacker_s5.sh (arpspoof).
     S5/S6 = isolated; S9 = arpspoof inside a busy multi-host network. Compare the
     attacker MAC's feature signature -> does the SAME tool change signature by context?
G5b  Asymmetry bettercap(held-out recall 0.99) vs mixed(0.025): RF feature importances
     in each held-out fold + what class mixed windows get predicted as.
W2   Benign false-alarm split: clean-scenario benign vs during-attack benign (the
     MAC-role-labeled NORMAL windows that occur while an attack is running). If the
     during-attack benign FA >> clean FA, the 'NORMAL' labels are contaminated.

Usage: python scripts/w2_g5_investigate.py
"""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

FEATS = ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10"]
ATTACKER = "00:0c:29:a6:71:5e"   # Kali, runs the same arpspoof script in S5/S6/S9
TOOLS = {"arpspoof": ["S5", "S6"], "bettercap": ["S3"], "scapy_fakeoui": ["S4"],
         "mixed": ["S9"], "lowslow": ["S10"]}
CSV = os.path.join(os.path.dirname(__file__), "..", "data", "full_study", "features.csv")


def rf(seed=42):
    return RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                  random_state=seed, n_jobs=-1)


def main():
    df = pd.read_csv(CSV)
    df["y"] = (df["label"] == 2).astype(int)

    # ── G5a: same tool (arpspoof), different context ─────────────────────────
    print("=" * 72)
    print("[G5a] SAME attack script (vm_attacker_s5.sh = arpspoof) in different contexts")
    print("      S5/S6 = isolated  |  S9 = arpspoof inside busy multi-host network")
    print("=" * 72)
    rows = []
    for scen in ["S5", "S6", "S9"]:
        sub = df[(df.scenario == scen) & (df.mac == ATTACKER) & (df.label == 2)]
        rows.append(pd.Series(sub[FEATS].mean(), name=f"{scen} (arpspoof,n={len(sub)})"))
    # bettercap for comparison (what S9 ends up resembling)
    bc = df[(df.scenario == "S3") & (df.label == 2)]
    rows.append(pd.Series(bc[FEATS].mean(), name=f"S3 (bettercap,n={len(bc)})"))
    print(pd.DataFrame(rows).round(3).to_string())
    print("\n  -> If S9 (arpspoof-busy) resembles S3 (bettercap) more than S5/S6 (arpspoof-")
    print("     isolated), the behavioral signature is a TOOL x CONTEXT fingerprint, not tool alone.")

    # ── G5b: asymmetry via feature importance ────────────────────────────────
    print("\n" + "=" * 72)
    print("[G5b] Why bettercap held-out=0.99 but mixed held-out=0.025 (same f8~0.7, f10=0)")
    print("=" * 72)
    attack = df[df.y == 1].copy()
    scen2tool = {s: t for t, ss in TOOLS.items() for s in ss}
    attack["tool"] = attack["scenario"].map(scen2tool)
    benign = df[df.y == 0]
    for held in ["bettercap", "mixed"]:
        tr_atk = attack[attack["tool"] != held]
        te_atk = attack[attack["tool"] == held]
        Xtr = pd.concat([benign[FEATS], tr_atk[FEATS]])
        ytr = np.r_[np.zeros(len(benign)), np.ones(len(tr_atk))]
        m = rf().fit(Xtr, ytr)
        imp = pd.Series(m.feature_importances_, index=FEATS).sort_values(ascending=False)
        rec = (m.predict(te_atk[FEATS]) == 1).mean()
        print(f"\n  held-out={held}  recall={rec:.3f}  top feature importances:")
        print("   ", {k: round(v, 3) for k, v in imp.head(4).items()})
    print("\n  -> Read with [G5a] table: bettercap's extreme f4 (~7200) lets the RF key on f4;")
    print("     when bettercap is IN training (mixed fold), the model learns f4/f2 attack rules")
    print("     that mixed (f4~0, f2~0) does not match -> mixed missed despite high f8.")

    # ── W2: benign false-alarm — clean vs during-attack ──────────────────────
    print("\n" + "=" * 72)
    print("[W2] Label-contamination test: benign FA on clean vs during-attack scenarios")
    print("=" * 72)
    clean_scen = ["S1", "S2", "S7", "S8"]            # no active attacker
    attack_scen = ["S3", "S4", "S5", "S6", "S9", "S10"]  # attacker running
    # Train on benign + ALL attacks (worst case for contamination), measure FA by group.
    Xtr = pd.concat([benign[FEATS], attack[FEATS]])
    ytr = np.r_[np.zeros(len(benign)), np.ones(len(attack))]
    m = rf().fit(Xtr, ytr)
    for grp, scens in [("clean-scenario benign", clean_scen),
                       ("during-attack benign", attack_scen)]:
        sub = benign[benign.scenario.isin(scens)]
        fa = (m.predict(sub[FEATS]) == 1).mean()
        print(f"  {grp:<24} n={len(sub):>4}  FA={fa:.3f}")
    print("\n  -> If during-attack FA >> clean FA, the MAC-role 'NORMAL' labels on victim/")
    print("     gateway windows during an attack are contaminated (look attack-like).")
    print("=" * 72)


if __name__ == "__main__":
    main()
