"""
Verify F4 for bettercap (S3): is ~7200 a genuine behavioral count or an artifact?
Reads the raw pcap, isolates the attacker MAC's ARP, and for the first few 30s
windows reports packet count, psrc-change count (= F4 as the extractor computes it),
distinct source IPs, and the change/packet ratio.
"""
import os
from collections import Counter
from scapy.all import PcapReader, ARP

PCAP = os.path.join(os.path.dirname(__file__), "..", "data", "full_study", "s3_bettercap.pcap")
ATTACKER = "00:0c:29:a6:71:5e"
WIN = 30.0

# collect attacker ARP (time, psrc)
events = []
t0 = None
with PcapReader(PCAP) as r:
    for p in r:
        if not p.haslayer(ARP):
            continue
        if p[ARP].hwsrc.lower() != ATTACKER:
            continue
        t = float(p.time)
        if t0 is None:
            t0 = t
        events.append((t - t0, p[ARP].psrc, p[ARP].pdst, p[ARP].op))

print(f"Attacker ARP packets total: {len(events)}  span={events[-1][0]:.1f}s  "
      f"rate={len(events)/max(1,events[-1][0]):.1f}/s")
print(f"Distinct psrc claimed overall: {len(set(e[1] for e in events))}")
print(f"Top psrc claimed: {Counter(e[1] for e in events).most_common(5)}")
print(f"op distribution (1=req,2=reply): {Counter(e[3] for e in events)}")
print()
print(f"{'window':<8}{'n_pkts':>8}{'F4(changes)':>13}{'distinct_psrc':>15}{'F4/n':>7}")
for w in range(4):
    lo, hi = w * WIN, (w + 1) * WIN
    win = [e for e in events if lo <= e[0] < hi]
    if not win:
        continue
    changes, seen = 0, None
    for _, psrc, _, _ in win:
        if seen is not None and seen != psrc:
            changes += 1
        seen = psrc
    distinct = len(set(e[1] for e in win))
    ratio = changes / max(1, len(win))
    print(f"{w:<8}{len(win):>8}{changes:>13}{distinct:>15}{ratio:>7.2f}")

# Sample the psrc sequence to see the alternation pattern
print("\nFirst 12 psrc claimed by attacker:")
print("  " + " -> ".join(e[1] for e in events[:12]))
