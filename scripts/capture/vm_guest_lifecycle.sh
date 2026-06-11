#!/bin/bash
# VM-Guest lifecycle simulation
# Run on VM-Guest (Ubuntu 22.04 Server, 192.168.3.101)
# Usage: bash vm_guest_lifecycle.sh <mode>
#   mode = startup | idle | restart

IFACE="ens33"
GATEWAY="192.168.3.1"
VICTIM="192.168.3.100"
MODE="${1:?Usage: $0 <startup|idle|restart>}"

# Derive this host's own IP so gratuitous-ARP announcements use the correct
# address on any guest (VM-Guest=.101, VM-Guest2=.104) — was hardcoded .101.
SELF_IP=$(ip -4 addr show "$IFACE" | awk '/inet /{print $2}' | cut -d/ -f1)

case "$MODE" in

# ----------------------------------------------------------------
# S2: VM startup — simulates boot sequence
# Gratuitous ARP burst then settle into normal traffic
# ----------------------------------------------------------------
startup)
    echo "VM-Guest lifecycle: STARTUP"
    echo "  Phase 1: Gratuitous ARP burst (simulates DHCP/boot)"
    for i in $(seq 1 10); do
        # Send gratuitous ARP (ARP announcement)
        arping -U -i "$IFACE" -c 3 "$SELF_IP"
        sleep 1
    done

    echo "  Phase 2: Neighbor discovery (normal ARP requests)"
    for i in $(seq 1 15); do
        arping -i "$IFACE" -c 3 "$GATEWAY"
        sleep 8
    done

    echo "  Phase 3: Idle ARP refresh (normal periodic)"
    for i in $(seq 1 10); do
        arping -i "$IFACE" -c 2 "$VICTIM"
        sleep 15
    done
    echo "VM-Guest startup sequence complete."
    ;;

# ----------------------------------------------------------------
# S7: VM idle — already running, occasional ARP refresh
# ----------------------------------------------------------------
idle)
    echo "VM-Guest lifecycle: IDLE (10 minutes)"
    # Rate: ~5 pkts per 35s cycle → ~4-5 pkts per 30s window (above MIN_PKTS=3)
    END=$(($(date +%s) + 600))
    while [ $(date +%s) -lt $END ]; do
        # Occasional ARP request (cache refresh)
        arping -i "$IFACE" -c 3 "$GATEWAY" 2>/dev/null
        sleep 18

        arping -i "$IFACE" -c 2 "$VICTIM" 2>/dev/null
        sleep 14
    done
    echo "VM-Guest idle complete."
    ;;

# ----------------------------------------------------------------
# S8: VM restart — ip link down/up triggers gratuitous ARP burst
# ----------------------------------------------------------------
restart)
    echo "VM-Guest lifecycle: RESTART (simulated)"
    echo "  Phase 1: Initial idle"
    for i in $(seq 1 3); do
        arping -i "$IFACE" -c 2 "$GATEWAY"
        sleep 10
    done

    echo "  Phase 2: Link down/up (simulates VM restart)"
    echo ""
    echo "  ╔══════════════════════════════════════════════════════════╗"
    echo "  ║  STOP — DO NOT RUN THIS OVER SSH                        ║"
    echo "  ║  'ip link down' kills the network interface.             ║"
    echo "  ║  Run this in VMware console or inside screen/tmux only. ║"
    echo "  ╚══════════════════════════════════════════════════════════╝"
    echo ""
    read -r -p "  Are you on the VM console (not SSH)? [y/N] " confirm
    if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
        echo "  Aborted. Switch to VM console then re-run."
        exit 1
    fi
    sudo ip link set "$IFACE" down
    sleep 3
    sudo ip link set "$IFACE" up
    sleep 2

    echo "  Phase 3: Post-restart GARP burst (DHCP-style re-announcement)"
    for i in $(seq 1 8); do
        arping -U -i "$IFACE" -c 4 "$SELF_IP"
        sleep 1
    done

    echo "  Phase 4: Normal recovery ARP"
    for i in $(seq 1 10); do
        arping -i "$IFACE" -c 2 "$GATEWAY"
        sleep 15
    done
    echo "VM-Guest restart sequence complete."
    ;;

*)
    echo "Unknown mode: $MODE"
    echo "Use: startup | idle | restart"
    exit 1
    ;;
esac
