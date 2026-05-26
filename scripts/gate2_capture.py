"""
Gate 2 — ARP capture script (Windows host, Scapy)
Usage: python gate2_capture.py <session_name> <duration_seconds>
Example: python gate2_capture.py pilot_normal 300
Output: data/pilot/<session_name>.pcap
"""

import sys
import os
import time
from scapy.all import sniff, wrpcap, get_if_list, conf

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "pilot")


def list_interfaces():
    print("Available interfaces:")
    for i, iface in enumerate(get_if_list()):
        print(f"  [{i}] {iface}")


def capture(session_name, duration, iface=None):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, f"{session_name}.pcap")

    if iface is None:
        list_interfaces()
        idx = input("Chọn interface số [0]: ").strip()
        iface = get_if_list()[int(idx) if idx else 0]

    print(f"\nCapturing ARP on [{iface}] for {duration}s → {out_path}")
    print("Press Ctrl+C to stop early.\n")

    start = time.time()
    packets = sniff(iface=iface, filter="arp", timeout=duration,
                    prn=lambda p: print(f"  {time.time()-start:.1f}s {p.summary()}"))

    wrpcap(out_path, packets)
    print(f"\nDone. {len(packets)} ARP packets saved to {out_path}")
    return out_path


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python gate2_capture.py <session_name> <duration_seconds> [interface_index]")
        print("Sessions: pilot_normal | pilot_vm | pilot_attack")
        list_interfaces()
        sys.exit(1)

    session = sys.argv[1]
    duration = int(sys.argv[2])
    iface_arg = None

    if len(sys.argv) >= 4:
        iface_arg = get_if_list()[int(sys.argv[3])]

    capture(session, duration, iface_arg)
