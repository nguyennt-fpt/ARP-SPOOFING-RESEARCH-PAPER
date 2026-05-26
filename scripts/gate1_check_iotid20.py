"""
Gate 1 — IoTID20 ARP Feasibility Check
Replaces tshark commands in pilot-study-checklist.md
Usage: python gate1_check_iotid20.py <path_to_pcap_or_dir>
"""

import sys
import os
from collections import Counter

try:
    from scapy.all import rdpcap, ARP
    from scapy.error import Scapy_Exception
except ImportError:
    print("ERROR: scapy not installed. Run: pip install scapy")
    sys.exit(1)


def analyze_pcap(filepath):
    print(f"\n{'='*60}")
    print(f"File: {os.path.basename(filepath)}")
    print(f"{'='*60}")

    try:
        pkts = rdpcap(filepath)
    except (Scapy_Exception, Exception) as e:
        print(f"  ERROR reading file: {e}")
        return None

    arp_pkts = [p for p in pkts if p.haslayer(ARP)]

    if not arp_pkts:
        print("  No ARP packets found in this file.")
        return None

    total_arp = len(arp_pkts)
    requests = [p for p in arp_pkts if p[ARP].op == 1]
    replies = [p for p in arp_pkts if p[ARP].op == 2]
    unique_macs = set(p[ARP].hwsrc for p in arp_pkts if p[ARP].hwsrc != "00:00:00:00:00:00")

    # Unsolicited replies (reply without preceding request from same src)
    request_ips = set(p[ARP].pdst for p in requests)
    unsolicited = [p for p in replies if p[ARP].psrc not in request_ips]

    # Gratuitous ARP: sender IP == target IP in request, or reply with same src/dst IP
    gratuitous = [p for p in arp_pkts if p[ARP].psrc == p[ARP].pdst]

    # MAC-IP binding changes
    mac_ip_map = {}
    binding_changes = 0
    for p in arp_pkts:
        mac = p[ARP].hwsrc
        ip = p[ARP].psrc
        if mac and ip and ip != "0.0.0.0":
            if mac in mac_ip_map and mac_ip_map[mac] != ip:
                binding_changes += 1
            mac_ip_map[mac] = ip

    reply_ratio = len(replies) / (len(requests) + 1)

    print(f"  Total ARP packets  : {total_arp:,}")
    print(f"  Requests (op=1)    : {len(requests):,}")
    print(f"  Replies  (op=2)    : {len(replies):,}")
    print(f"  Reply/Request ratio: {reply_ratio:.3f}")
    print(f"  Unique MACs        : {len(unique_macs)}")
    print(f"  Unsolicited replies: {len(unsolicited):,}")
    print(f"  Gratuitous ARP     : {len(gratuitous):,}")
    print(f"  MAC-IP changes     : {binding_changes}")

    # Sample MACs
    print(f"\n  Sample MACs (up to 10):")
    for mac in list(unique_macs)[:10]:
        ip = mac_ip_map.get(mac, "?")
        oui = mac[:8].upper()
        vm_flag = " <-- VM OUI" if oui in ("08:00:27", "00:0C:29", "00:50:56", "52:54:00") else ""
        print(f"    {mac}  [{ip}]{vm_flag}")

    return {
        "file": os.path.basename(filepath),
        "total_arp": total_arp,
        "requests": len(requests),
        "replies": len(replies),
        "unique_macs": len(unique_macs),
        "unsolicited": len(unsolicited),
        "gratuitous": len(gratuitous),
        "binding_changes": binding_changes,
        "reply_ratio": reply_ratio,
    }


def gate1_decision(results):
    print(f"\n{'='*60}")
    print("GATE 1 — DECISION")
    print(f"{'='*60}")

    total_arp = sum(r["total_arp"] for r in results)
    total_macs = max(r["unique_macs"] for r in results) if results else 0

    has_replies = any(r["replies"] > 0 for r in results)
    has_requests = any(r["requests"] > 0 for r in results)

    print(f"  Combined ARP packets: {total_arp:,}")
    print(f"  Max unique MACs     : {total_macs}")
    print(f"  Has both req+reply  : {has_requests and has_replies}")

    if total_arp >= 20000 and total_macs >= 5 and has_requests and has_replies:
        verdict = "GO"
        note = "Sufficient ARP traffic for cross-environment validation."
    elif 10000 <= total_arp < 20000:
        verdict = "PARTIAL"
        note = "Borderline. Consider supplementing with CICIoMT2024."
    else:
        verdict = "NO-GO"
        note = "Insufficient. Use testbed-only study. See Pivot Plan in checklist."

    print(f"\n  RESULT: [{verdict}]")
    print(f"  Note  : {note}")
    return verdict


def main():
    if len(sys.argv) < 2:
        print("Usage: python gate1_check_iotid20.py <file.pcap|dir> [file2.pcap ...]")
        print("Example: python gate1_check_iotid20.py D:/data/iotid20/")
        sys.exit(1)

    pcap_files = []
    for target in sys.argv[1:]:
        if os.path.isfile(target):
            pcap_files.append(target)
        elif os.path.isdir(target):
            for root, _, files in os.walk(target):
                for f in files:
                    if f.lower().endswith((".pcap", ".pcapng", ".cap")):
                        pcap_files.append(os.path.join(root, f))
            print(f"Found {len(pcap_files)} pcap file(s) in {target}")
        else:
            print(f"WARNING: {target} is not a file or directory, skipping.")

    pcap_files.sort()
    if not pcap_files:
        print("No pcap files found.")
        sys.exit(1)

    if not pcap_files:
        print("No pcap files found.")
        sys.exit(1)

    results = []
    for f in pcap_files:
        r = analyze_pcap(f)
        if r:
            results.append(r)

    if results:
        gate1_decision(results)


if __name__ == "__main__":
    main()
