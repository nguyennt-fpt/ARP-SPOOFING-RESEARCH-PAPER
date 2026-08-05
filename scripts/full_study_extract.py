"""
Full Study — Feature Extraction (per-MAC, per-window)
Reads scenario pcap files, extracts F1–F10 for each MAC per 30s window,
labels based on config/testbed.json, saves to data/full_study/features.csv

Usage: python scripts/full_study_extract.py [--step N]
  --step N   Sliding window step in seconds (default: 10).
             WINDOW=30s, step=10s → 3 overlapping windows per 30s of traffic.
             Declare in paper: "30s window, 10s step (2/3 overlap)."

Output: data/full_study/features.csv

Requires: pip install scapy pandas
"""

import os
import sys
import json
import warnings
import pandas as pd
warnings.filterwarnings("ignore")

from scapy.all import PcapReader, ARP
from collections import defaultdict

# ── Config ────────────────────────────────────────────────────────────────────
ROOT = os.path.join(os.path.dirname(__file__), "..")
CONFIG_PATH = os.path.join(ROOT, "config", "testbed.json")

def load_config():
    with open(CONFIG_PATH) as f:
        cfg = json.load(f)
    # Build MAC_ROLES dict: mac (lowercase) → int label
    mac_roles = {
        mac.lower(): int(v["label"])
        for mac, v in cfg["mac_roles"].items()
    }
    capture_cfg = cfg.get("capture", {})
    return mac_roles, capture_cfg

MAC_ROLES, _capture = load_config()
LABEL_NAMES = {0: "NORMAL", 1: "NORMAL_VM", 2: "ATTACK"}
VM_OUIS = {"08:00:27", "00:0c:29", "52:54:00", "00:50:56"}

# Window / step from config, overridable by --step CLI arg
WINDOW   = int(_capture.get("window_seconds", 30))
MIN_PKTS = int(_capture.get("min_packets_per_window", 3))
STEP     = int(_capture.get("step_seconds", 10))

for i, arg in enumerate(sys.argv[1:]):
    if arg == "--step" and i + 2 < len(sys.argv):
        STEP = int(sys.argv[i + 2])
    if arg == "--window" and i + 2 < len(sys.argv):
        WINDOW = int(sys.argv[i + 2])

DATA_DIR = os.path.join(ROOT, "data", "full_study")

# Scenario → filename + split
SCENARIOS = {
    "S1":  ("s1_normal.pcap",          "train"),
    "S2":  ("s2_vm_startup.pcap",       "train"),
    "S3":  ("s3_bettercap.pcap",        "test"),
    "S4":  ("s4_scapy_fakeoui.pcap",     "test"),
    "S5":  ("s5_arpspoof_oneway.pcap",  "train"),
    "S6":  ("s6_arpspoof_bidir.pcap",   "train"),
    "S7":  ("s7_vm_idle.pcap",          "train"),
    "S8":  ("s8_vm_restart.pcap",       "test"),
    "S9":  ("s9_mixed.pcap",            "test"),
    "S10": ("s10_low_and_slow.pcap",    "test"),   # adversarial: ~8 pkt/min
    "S11": ("s11_bettercap_isolated.pcap", "test"),  # bettercap ISOLATED context (pair w/ S3 busy)
}


# ── Feature extraction ────────────────────────────────────────────────────────

def is_vm_oui(mac: str) -> int:
    return 1 if mac[:8].lower() in VM_OUIS else 0


def extract_features_for_mac(mac: str, mac_pkts: list, all_pkts: list) -> list | None:
    """
    Extract F1–F10 for a single MAC in a single window.
    mac_pkts : ARP packets where hwsrc == mac
    all_pkts : all ARP packets in the window (for pairing context)
    Returns [f1..f10] or None if too few packets.
    """
    n = len(mac_pkts)
    if n < MIN_PKTS:
        return None

    replies  = [p for p in mac_pkts if p[ARP].op == 2]
    requests = [p for p in mac_pkts if p[ARP].op == 1]

    # F1: Reply/Request ratio — high for attackers, low for normals
    f1 = len(replies) / (len(requests) + 1)

    # F2: Unsolicited reply rate — replies sent for IPs nobody requested
    req_ips = {p[ARP].pdst for p in all_pkts if p[ARP].op == 1}
    unsolicited = [p for p in replies if p[ARP].psrc not in req_ips]
    f2 = len(unsolicited) / (len(replies) + 1)

    # F3: Gratuitous ARP rate (psrc == pdst) — counts BOTH GARP announcements
    # (op=1, what Linux/VMs send on link-up) and GARP replies (op=2). Previously
    # restricted to op==2, which missed all VM lifecycle GARP requests → F3≡0.
    grat = [p for p in mac_pkts if p[ARP].psrc == p[ARP].pdst]
    f3 = len(grat) / n

    # F4: IP-MAC binding changes for this MAC in the window
    seen_ip = None
    changes = 0
    for p in mac_pkts:
        ip = p[ARP].psrc
        if seen_ip is not None and seen_ip != ip:
            changes += 1
        seen_ip = ip
    f4 = changes

    # F5: Target IP diversity (distinct IPs this MAC claimed as reply target)
    claimed_targets = {p[ARP].pdst for p in replies}
    f5 = len(claimed_targets) / (len(replies) + 1)

    # F6: OUI vendor flag (1 = known VM hypervisor OUI)
    f6 = is_vm_oui(mac)

    # F7: Sender IP stability (1 = only 1 source IP used)
    src_ips = {p[ARP].psrc for p in mac_pkts}
    f7 = 1 if len(src_ips) <= 1 else 0

    # F8: Reply-to-Request pairing rate (legitimate replies answer specific requests)
    req_srcs = {p[ARP].psrc for p in all_pkts if p[ARP].op == 1}
    paired = [p for p in replies if p[ARP].pdst in req_srcs]
    f8 = len(paired) / (len(replies) + 1)

    # F9: placeholder — filled by caller with burst ratio
    f9 = 0.0

    # F10: No cross-MAC IP conflict (1 = no other MAC in window claims this MAC's IP)
    # Attacker spoofs victim IP → both MACs claim same IP → f10=0 for attacker
    other_claim = any(
        p[ARP].psrc in src_ips and p[ARP].hwsrc.lower() != mac
        for p in all_pkts
    )
    f10 = 0 if other_claim else 1

    return [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10]


def extract_per_mac_windows(pcap_path: str, scenario: str, split: str) -> list[dict]:
    rows = []
    arp_ts = []

    print(f"  Reading {os.path.basename(pcap_path)} ...", end=" ", flush=True)
    try:
        with PcapReader(pcap_path) as reader:
            for pkt in reader:
                if pkt.haslayer(ARP):
                    arp_ts.append((float(pkt.time), pkt))
    except FileNotFoundError:
        print("NOT FOUND — skipping.")
        return []

    if not arp_ts:
        print("0 ARP packets — skipping.")
        return []

    print(f"{len(arp_ts)} ARP packets")

    t0    = arp_ts[0][0]
    t_end = arp_ts[-1][0]
    t     = t0

    while t + WINDOW <= t_end + STEP:
        w_ts = [(ts, p) for ts, p in arp_ts if t <= ts < t + WINDOW]
        if len(w_ts) < MIN_PKTS:
            t += STEP
            continue

        all_pkts = [p for _, p in w_ts]

        mac_ts_map = defaultdict(list)
        for ts, p in w_ts:
            mac_ts_map[p[ARP].hwsrc.lower()].append((ts, p))

        for mac, pkt_list in mac_ts_map.items():
            label = MAC_ROLES.get(mac)
            if label is None:
                continue  # unknown MAC — skip (not in testbed.json)

            mac_pkts = [p for _, p in pkt_list]
            feats = extract_features_for_mac(mac, mac_pkts, all_pkts)
            if feats is None:
                continue

            # F9: burst ratio — fraction of this MAC's packets in first 5s
            feats[8] = sum(1 for ts, _ in pkt_list if ts < t + 5) / len(pkt_list)

            rows.append({
                "f1": feats[0], "f2": feats[1], "f3": feats[2],
                "f4": feats[3], "f5": feats[4], "f6": feats[5],
                "f7": feats[6], "f8": feats[7], "f9": feats[8],
                "f10": feats[9],
                "label":      label,
                "label_name": LABEL_NAMES[label],
                "scenario":   scenario,
                "mac":        mac,
                "split":      split,
                "window_start": round(t - t0, 1),
            })

        t += STEP

    return rows


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    print("=" * 62)
    print("Full Study — Feature Extraction (per-MAC, T=30s windows)")
    print(f"Window: {WINDOW}s  |  Step: {STEP}s  |  Overlap: {(WINDOW-STEP)/WINDOW*100:.0f}%")
    print(f"MAC roles loaded: {len(MAC_ROLES)} entries from config/testbed.json")
    print("=" * 62)

    # Show which MACs are tracked
    for mac, label in MAC_ROLES.items():
        print(f"  {mac}  →  {LABEL_NAMES[label]}")
    print()

    all_rows = []
    for scenario, (filename, split) in SCENARIOS.items():
        path = os.path.join(DATA_DIR, filename)
        print(f"[{scenario}] ({split})  {filename}")
        rows = extract_per_mac_windows(path, scenario, split)
        if rows:
            dist = pd.Series([r["label_name"] for r in rows]).value_counts().to_dict()
            print(f"  → {len(rows)} windows: {dist}")
        all_rows.extend(rows)

    if not all_rows:
        print("\nERROR: No windows extracted.")
        print(f"  Put pcap files in: {DATA_DIR}")
        print("  Then re-run this script.")
        return

    df = pd.DataFrame(all_rows)
    out_path = os.path.join(DATA_DIR, "features.csv")
    df.to_csv(out_path, index=False)

    print("\n" + "=" * 62)
    print("Summary")
    print("=" * 62)
    print(f"Total windows : {len(df)}")
    print(f"\nBy split × class:")
    print(df.groupby(["split", "label_name"]).size().unstack(fill_value=0).to_string())
    print(f"\nBy scenario:")
    print(df.groupby(["scenario", "label_name"]).size().unstack(fill_value=0).to_string())
    print(f"\nSaved → {out_path}")
    print("Next  → python scripts/full_study_eval.py")


if __name__ == "__main__":
    main()
