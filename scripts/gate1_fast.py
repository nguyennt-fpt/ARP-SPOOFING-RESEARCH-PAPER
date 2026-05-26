"""
Gate 1 — Fast streaming version (dùng PcapReader thay rdpcap)
Xử lý file lớn mà không load hết vào RAM.
Usage: python gate1_fast.py <file.pcapng>
"""

import sys
import os
from collections import defaultdict

try:
    from scapy.all import PcapReader, ARP
except ImportError:
    print("ERROR: pip install scapy")
    sys.exit(1)

import warnings
warnings.filterwarnings("ignore")


def analyze(filepath):
    print(f"Analyzing: {os.path.basename(filepath)} ({os.path.getsize(filepath)//1024//1024} MB)")
    print("Reading packets (streaming)...\n")

    total = 0
    arp_total = 0
    requests = 0
    replies = 0
    unsolicited = 0
    gratuitous = 0
    binding_changes = 0
    unique_macs = set()
    mac_ip = {}
    request_targets = set()
    reply_sources = []

    with PcapReader(filepath) as reader:
        for i, pkt in enumerate(reader):
            total += 1
            if i % 100000 == 0 and i > 0:
                print(f"  ... {i:,} packets read, ARP so far: {arp_total:,}")

            if not pkt.haslayer(ARP):
                continue

            a = pkt[ARP]
            arp_total += 1
            src_mac = a.hwsrc
            src_ip  = a.psrc
            dst_ip  = a.pdst

            if src_mac and src_mac != "00:00:00:00:00:00":
                unique_macs.add(src_mac)

            if a.op == 1:   # request
                requests += 1
                request_targets.add(dst_ip)
            elif a.op == 2: # reply
                replies += 1
                reply_sources.append(src_ip)

            if a.psrc == a.pdst:
                gratuitous += 1

            if src_mac and src_ip and src_ip != "0.0.0.0":
                if src_mac in mac_ip and mac_ip[src_mac] != src_ip:
                    binding_changes += 1
                mac_ip[src_mac] = src_ip

    # Unsolicited: reply whose source IP was never a request target
    for ip in reply_sources:
        if ip not in request_targets:
            unsolicited += 1

    ratio = replies / (requests + 1)

    print(f"\n{'='*60}")
    print(f"File: {os.path.basename(filepath)}")
    print(f"{'='*60}")
    print(f"  Total packets      : {total:,}")
    print(f"  Total ARP packets  : {arp_total:,}")
    print(f"  Requests  (op=1)   : {requests:,}")
    print(f"  Replies   (op=2)   : {replies:,}")
    print(f"  Reply/Request ratio: {ratio:.3f}")
    print(f"  Unique MACs        : {len(unique_macs)}")
    print(f"  Unsolicited replies: {unsolicited:,}")
    print(f"  Gratuitous ARP     : {gratuitous:,}")
    print(f"  MAC-IP changes     : {binding_changes:,}")

    print(f"\n  Sample MACs (up to 10):")
    for mac in list(unique_macs)[:10]:
        ip = mac_ip.get(mac, "?")
        oui = mac[:8].upper()
        vm_flag = " <-- VM OUI" if oui in ("08:00:27", "00:0C:29", "00:50:56", "52:54:00") else ""
        print(f"    {mac}  [{ip}]{vm_flag}")

    # Gate 1 decision
    print(f"\n{'='*60}")
    print("GATE 1 — DECISION")
    print(f"{'='*60}")
    print(f"  Total ARP packets : {arp_total:,}  (threshold: 20,000)")
    print(f"  Unique MACs       : {len(unique_macs)}  (threshold: 5)")
    print(f"  Has req + reply   : {requests > 0 and replies > 0}")

    if arp_total >= 20000 and len(unique_macs) >= 5 and requests > 0 and replies > 0:
        verdict, note = "GO", "Sufficient ARP traffic for cross-environment validation."
    elif 10000 <= arp_total < 20000:
        verdict, note = "PARTIAL", "Borderline. Consider supplementing with another dataset."
    else:
        verdict, note = "NO-GO", "Insufficient. Use testbed-only study."

    print(f"\n  RESULT: [{verdict}]")
    print(f"  Note  : {note}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python gate1_fast.py <file.pcap|pcapng>")
        sys.exit(1)
    analyze(sys.argv[1])
