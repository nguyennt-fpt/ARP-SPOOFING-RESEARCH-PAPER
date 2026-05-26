"""
Gate 3 — ML signal check
Extracts features from 3 pilot pcaps, trains RF, checks F1 macro.
Usage: python scripts/gate3_ml_check.py
"""

import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
from scapy.all import rdpcap, ARP

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "pilot")

VM_OUIS = {"08:00:27", "00:0c:29", "52:54:00", "00:50:56"}  # VBox, VMware, QEMU, VMware

WINDOW = 30  # seconds


def oui(mac):
    return mac[:8].lower()


def is_vm_oui(mac):
    return 1 if oui(mac) in VM_OUIS else 0


def extract_windows(pcap_path, label):
    pkts = rdpcap(pcap_path)
    arp_pkts = [(float(p.time), p) for p in pkts if p.haslayer(ARP)]
    if not arp_pkts:
        return []

    t0 = arp_pkts[0][0]
    t_end = arp_pkts[-1][0]
    rows = []

    t = t0
    while t < t_end:
        window = [(ts, p) for ts, p in arp_pkts if t <= ts < t + WINDOW]
        if len(window) < 3:
            t += WINDOW
            continue

        pkts_w = [p for _, p in window]
        replies = [p for p in pkts_w if p[ARP].op == 2]
        requests = [p for p in pkts_w if p[ARP].op == 1]
        n_arp = len(pkts_w)

        # F1: reply/request ratio
        f1 = len(replies) / (len(requests) + 1)

        # F2: unsolicited reply rate (reply with no matching request src)
        req_ips = {p[ARP].pdst for p in requests}
        unsolicited = [p for p in replies if p[ARP].psrc not in req_ips]
        f2 = len(unsolicited) / (len(replies) + 1)

        # F3: gratuitous ARP rate
        grat = [p for p in pkts_w if p[ARP].op == 2 and p[ARP].psrc == p[ARP].pdst]
        f3 = len(grat) / n_arp

        # F4: MAC-IP binding changes
        mac_ip = {}
        changes = 0
        for p in pkts_w:
            mac = p[ARP].hwsrc
            ip = p[ARP].psrc
            if mac in mac_ip and mac_ip[mac] != ip:
                changes += 1
            mac_ip[mac] = ip
        f4 = changes

        # F5: target IP diversity
        dst_ips = {p[ARP].pdst for p in replies}
        f5 = len(dst_ips) / (len(replies) + 1)

        # F6: OUI is known VM vendor (dominant MAC = primary actor in this window)
        # Fix: use dominant MAC, not any-MAC. Window-level check always =1 because
        # VM-Victim (08:00:27 or 00:0c:29) appears in every window as observer.
        from collections import Counter
        mac_counts = Counter(p[ARP].hwsrc for p in pkts_w)
        dominant_mac = mac_counts.most_common(1)[0][0]
        f6 = is_vm_oui(dominant_mac)

        # F7: sender IP stability (1 = stable, 0 = changes)
        src_ips = {p[ARP].psrc for p in pkts_w}
        f7 = 1 if len(src_ips) <= 2 else 0

        # F8: reply-to-request pairing rate
        req_srcs = {p[ARP].psrc for p in requests}
        paired = [p for p in replies if p[ARP].pdst in req_srcs]
        f8 = len(paired) / (len(replies) + 1)

        # F9: ARP burst at window start (first 5s)
        first5 = [p for _, p in window if _ < t + 5]
        f9 = len(first5) / n_arp

        # F10: one MAC per IP (no conflict)
        ip_macs = {}
        for p in pkts_w:
            ip = p[ARP].psrc
            mac = p[ARP].hwsrc
            if ip not in ip_macs:
                ip_macs[ip] = set()
            ip_macs[ip].add(mac)
        f10 = 1 if all(len(v) == 1 for v in ip_macs.values()) else 0

        rows.append([f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, label])
        t += WINDOW

    return rows


def main():
    files = [
        (os.path.join(DATA_DIR, "pilot_normal.pcap"),  0, "NORMAL"),
        (os.path.join(DATA_DIR, "pilot_vm.pcap"),      1, "NORMAL_VM"),
        (os.path.join(DATA_DIR, "pilot_attack.pcap"),  2, "ATTACK"),
    ]

    all_rows = []
    print("=" * 55)
    print("Feature extraction (T=30s windows)")
    print("=" * 55)
    for path, label, name in files:
        rows = extract_windows(path, label)
        print(f"  {name}: {len(rows)} windows")
        all_rows.extend(rows)

    if not all_rows:
        print("ERROR: No windows extracted.")
        return

    data = np.array(all_rows)
    X = data[:, :10]
    y = data[:, 10].astype(int)

    print(f"\n  Total windows: {len(y)}")
    print(f"  Class dist: NORMAL={sum(y==0)}, VM={sum(y==1)}, ATTACK={sum(y==2)}")

    # --- Check: is pilot data enough for CV? ---
    min_class = min(sum(y==0), sum(y==1), sum(y==2))
    if min_class < 5:
        print(f"\n  WARNING: Smallest class has {min_class} windows — too few for 5-fold CV.")
        print("  Running simple train/test split (80/20) instead.\n")
        run_split(X, y)
    else:
        run_cv(X, y)

    # --- OUI-only model comparison ---
    print("\n" + "=" * 55)
    print("OUI-only model (F6) vs full model comparison")
    print("=" * 55)
    compare_oui_vs_full(X, y)


def run_cv(X, y):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import StratifiedKFold, cross_validate

    clf = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    results = cross_validate(clf, X, y, cv=cv,
                             scoring=["f1_macro", "accuracy"],
                             return_train_score=False)

    print("\n5-Fold Cross-Validation Results:")
    print(f"  F1 macro : {results['test_f1_macro'].mean():.3f} ± {results['test_f1_macro'].std():.3f}")
    print(f"  Accuracy : {results['test_accuracy'].mean():.3f} ± {results['test_accuracy'].std():.3f}")

    gate_decision(results["test_f1_macro"].mean())


def run_split(X, y):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)

    clf = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42)
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)

    print("Train/Test Split Results (80/20):")
    print(classification_report(y_test, y_pred,
                                 target_names=["NORMAL", "NORMAL_VM", "ATTACK"],
                                 zero_division=0))
    from sklearn.metrics import f1_score
    f1 = f1_score(y_test, y_pred, average="macro", zero_division=0)
    gate_decision(f1)


def compare_oui_vs_full(X, y):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import f1_score

    if len(y) < 6:
        print("  Too few samples for comparison.")
        return

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)

    # F6-only
    clf_oui = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42)
    clf_oui.fit(X_train[:, [5]], y_train)
    f1_oui = f1_score(y_test, clf_oui.predict(X_test[:, [5]]), average="macro", zero_division=0)

    # Full
    clf_full = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42)
    clf_full.fit(X_train, y_train)
    f1_full = f1_score(y_test, clf_full.predict(X_test), average="macro", zero_division=0)

    print(f"  F1 (F6 OUI only) : {f1_oui:.3f}")
    print(f"  F1 (F1-F10 full) : {f1_full:.3f}")
    diff = f1_full - f1_oui
    verdict = "full > OUI [OK]" if diff > 0.1 else "< 0.1 gap -- consider fake-OUI scenario"
    print(f"  Difference       : {diff:+.3f}  {verdict}")


def gate_decision(f1):
    print("\n" + "=" * 55)
    print("GATE 3 DECISION")
    print("=" * 55)
    if f1 >= 0.75:
        print(f"  F1 macro = {f1:.3f}  ->  [GO]")
    elif f1 >= 0.5:
        print(f"  F1 macro = {f1:.3f}  ->  [INVESTIGATE] -- try different window size")
    else:
        print(f"  F1 macro = {f1:.3f}  ->  [NO-GO] -- feature set needs redesign")


if __name__ == "__main__":
    main()
