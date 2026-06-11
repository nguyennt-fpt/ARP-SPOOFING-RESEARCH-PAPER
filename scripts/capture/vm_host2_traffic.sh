#!/bin/bash
# VM-Host2 — Regular workstation traffic simulation
# Run on VM-Host2 (Ubuntu 22.04, 192.168.3.103) during ALL capture sessions
# that include a NORMAL class (S1, S9).
#
# PURPOSE: Adds a 2nd NORMAL MAC to the dataset with a DIFFERENT traffic
# pattern than VM-Victim, forcing the model to learn behavioral features
# instead of memorizing a single host's ARP rhythm.
#
# TRAFFIC PROFILE: Simulates a developer workstation — periodic gateway checks,
# peer communication, TCP probes, reconnect bursts.
# Pattern is intentionally different from vm_victim_normal_traffic.sh.
#
# FIX (v2): Each phase flushes the ARP cache before pinging so that every
# ping sequence forces a real ARP exchange (≥3 ARP pkts/30s window).
# Sleep intervals capped at 25s so no window is starved of ARP traffic.
#
# Usage: bash scripts/capture/vm_host2_traffic.sh
# Stop : Ctrl+C

GATEWAY="192.168.3.1"
VICTIM="192.168.3.100"       # VM-Victim
IFACE="ens33"

flush() { sudo ip neigh flush dev "$IFACE" 2>/dev/null || true; sleep 1; }

echo "VM-Host2 normal traffic generator (v2)"
echo "  Profile: workstation — flush-before-ping, intervals 10-25s"
echo "  Ctrl+C to stop."
echo ""

# Show our MAC so it can be added to config/testbed.json
OWN_MAC=$(cat /sys/class/net/$IFACE/address 2>/dev/null || ip link show $IFACE | awk '/ether/{print $2}')
echo "  Add this MAC to config/testbed.json -> mac_roles if not already present:"
echo "    \"$OWN_MAC\": { \"label\": 0, \"name\": \"VM-Host2\", \"ip\": \"192.168.3.103\" }"
echo ""

sleep 3

phase=0
while true; do
    phase=$((phase + 1))

    case $((phase % 6)) in

    0)  # Gateway keepalive — flush ensures ARP exchange every cycle
        flush
        ping -c 3 -i 0.8 "$GATEWAY" > /dev/null 2>&1
        sleep $((RANDOM % 15 + 10))
        ;;

    1)  # Peer communication — flush + ping victim
        flush
        ping -c 3 -i 1.0 "$VICTIM" > /dev/null 2>&1
        sleep $((RANDOM % 15 + 10))
        ;;

    2)  # TCP probe + gateway re-resolution
        flush
        timeout 2 bash -c "echo > /dev/tcp/$GATEWAY/80" 2>/dev/null || true
        ping -c 2 -i 0.8 "$GATEWAY" > /dev/null 2>&1
        sleep $((RANDOM % 15 + 10))
        ;;

    3)  # Semi-idle — short rest then ARP keepalive so window is not empty
        sleep $((RANDOM % 15 + 12))
        flush
        ping -c 2 -i 1.0 "$GATEWAY" > /dev/null 2>&1
        sleep $((RANDOM % 10 + 8))
        ;;

    4)  # Reconnect burst — explicit cache flush simulating link down/up
        flush
        ping -c 2 "$GATEWAY" > /dev/null 2>&1
        sleep 3
        flush
        ping -c 2 "$VICTIM" > /dev/null 2>&1
        sleep $((RANDOM % 12 + 8))
        ;;

    5)  # Session start burst — several hosts resolved in quick succession
        flush
        for host in "$GATEWAY" "$VICTIM" "$GATEWAY"; do
            ping -c 1 "$host" > /dev/null 2>&1
            sleep 2
        done
        sleep $((RANDOM % 12 + 8))
        ;;

    esac
done
