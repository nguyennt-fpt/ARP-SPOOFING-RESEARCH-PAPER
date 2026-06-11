#!/bin/bash
# Generate REALISTIC normal traffic on VM-Victim
# ARP là side-effect của real TCP/ICMP traffic — không phải arping trực tiếp
# Run on VM-Victim during S1 (normal) and S9 (mixed) capture
#
# This produces realistic ARP patterns:
#   - ARP triggered by first TCP connection to each host
#   - ARP cache refreshes (every ~60s OS-level)
#   - Irregular timing (not machine-perfect intervals)

GATEWAY="192.168.3.1"
GUEST="192.168.3.101"

echo "Generating realistic normal traffic (run during tshark capture)..."
echo "Ctrl+C to stop."

while true; do
    # Ping gateway — triggers ARP for gateway, realistic ICMP
    ping -c 3 -i 0.5 "$GATEWAY" > /dev/null 2>&1

    # Random sleep: 5–20s (mimics real inter-request intervals)
    sleep $((RANDOM % 15 + 5))

    # Ping guest VM — triggers ARP neighbor resolution
    ping -c 2 "$GUEST" > /dev/null 2>&1
    sleep $((RANDOM % 20 + 8))

    # SSH-like connection attempt (generates ARP + TCP SYN)
    # Will fail but still triggers ARP
    timeout 2 bash -c "echo > /dev/tcp/$GATEWAY/22" 2>/dev/null || true
    sleep $((RANDOM % 10 + 5))

    # Flush ARP cache occasionally → forces fresh ARP resolution
    if [ $((RANDOM % 5)) -eq 0 ]; then
        sudo ip neigh flush dev ens33 2>/dev/null || true
        sleep 2
        ping -c 1 "$GATEWAY" > /dev/null 2>&1  # immediate re-resolution
    fi

    sleep $((RANDOM % 15 + 5))
done
