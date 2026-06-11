"""
Conflict-detector + hybrid table for the revision (P1-4).
Window-level binding-conflict rule: a window is flagged if any MAC-row in it has
f10==0 (another MAC in the window claims this MAC's IP). Reports, per scenario:
attack recall (conflict), and false-alarm on benign windows. Then the hybrid union
with the cross-tool behavioral RF (LOTO held-out prediction per tool/context).
"""
import os, itertools, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.ensemble import RandomForestClassifier

F = ["f1","f2","f3","f4","f5","f6","f7","f8","f9","f10"]
CSV = os.path.join(os.path.dirname(__file__), "..", "data", "full_study", "features.csv")
# scenario -> the held-out training set used for its behavioral RF prediction
TOOLSCEN = {"S5":"arpspoof","S6":"arpspoof","S3":"bettercap","S4":"scapy","S10":"lowslow"}

df = pd.read_csv(CSV)
key = ["scenario","split","window_start"]
df["win_conflict"] = df.groupby(key)["f10"].transform(lambda s:(s==0).any()).astype(int)

print("Window-level binding-conflict detector — per scenario")
print(f"{'scen':<5}{'role':<18}{'n_atk':>6}{'conflict_recall':>16}")
for s in ["S3","S4","S5","S6","S9","S10","S11"]:
    atk = df[(df.scenario==s)&(df.label==2)]
    if len(atk)==0: continue
    rec = atk["win_conflict"].mean()
    role = {"S3":"bettercap busy","S4":"scapy fake-OUI","S5":"arpspoof iso",
            "S6":"arpspoof iso","S9":"arpspoof busy","S10":"low-and-slow",
            "S11":"bettercap iso"}[s]
    print(f"{s:<5}{role:<18}{len(atk):>6}{rec:>16.3f}")

print("\nConflict false-alarm on benign windows (per benign scenario)")
for s in ["S1","S2","S7","S8"]:
    ben = df[(df.scenario==s)&(df.label!=2)]
    if len(ben)==0: continue
    print(f"  {s}: FA={ben['win_conflict'].mean():.3f}  (n={len(ben)})")
ben_all = df[df.label!=2]
print(f"  ALL benign windows: FA={ben_all['win_conflict'].mean():.3f}  (n={len(ben_all)})")

# Hybrid: behavioral RF (cross-tool held-out) OR conflict, per attack scenario
benign = df[df.label!=2]
scen2tool = TOOLSCEN
attack = df[(df.label==2)&(df.scenario.isin(scen2tool))].copy()
attack["tool"] = attack.scenario.map(scen2tool)
tools = sorted(set(scen2tool.values()))
print("\nHybrid (behavioral RF held-out ∨ conflict) per attack scenario")
print(f"{'scen':<5}{'RF':>8}{'conflict':>10}{'hybrid':>8}")
for s in ["S3","S4","S5","S6","S9","S10","S11"]:
    atk = df[(df.scenario==s)&(df.label==2)].copy()
    if len(atk)==0: continue
    tool = scen2tool.get(s)
    if tool:   # behavioral RF trained on the OTHER tools
        tr = attack[attack.tool!=tool]
        m = RandomForestClassifier(n_estimators=200,class_weight="balanced",
                                   random_state=42,n_jobs=-1).fit(
            pd.concat([benign[F],tr[F]]), np.r_[np.zeros(len(benign)),np.ones(len(tr))])
        rf_pred = (m.predict(atk[F])==1)
    else:      # S9/S11 are context variants — RF = behavioral trained on all 4 tools
        m = RandomForestClassifier(n_estimators=200,class_weight="balanced",
                                   random_state=42,n_jobs=-1).fit(
            pd.concat([benign[F],attack[F]]), np.r_[np.zeros(len(benign)),np.ones(len(attack))])
        rf_pred = (m.predict(atk[F])==1)
    cf = (atk["win_conflict"]==1).values
    rf_rec = rf_pred.mean(); cf_rec = cf.mean(); hy = (rf_pred|cf).mean()
    print(f"{s:<5}{rf_rec:>8.2f}{cf_rec:>10.2f}{hy:>8.2f}")
