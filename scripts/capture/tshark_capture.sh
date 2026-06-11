#!/bin/bash
# Run on VM-Victim (Ubuntu 22.04, tshark installed)
# Usage: bash tshark_capture.sh <scenario_name> <duration_seconds>
# Example: bash tshark_capture.sh s1_normal 600
# Output: /tmp/full_study/<scenario_name>.pcap

set -e

SCENARIO="${1:?Usage: $0 <scenario_name> <duration_seconds>}"
DURATION="${2:?Usage: $0 <scenario_name> <duration_seconds>}"
IFACE="ens33"
OUT_DIR="/tmp/full_study"
OUT_FILE="$OUT_DIR/${SCENARIO}.pcap"

mkdir -p "$OUT_DIR"

echo "============================================"
echo "Scenario : $SCENARIO"
echo "Interface: $IFACE"
echo "Duration : ${DURATION}s"
echo "Output   : $OUT_FILE"
echo "============================================"
echo "Starting capture... (Ctrl+C to stop early)"

sudo tshark \
    -i "$IFACE" \
    -f "arp" \
    -a duration:"$DURATION" \
    -w "$OUT_FILE" \
    -q

echo ""
echo "Done. File: $OUT_FILE"
if command -v capinfos &>/dev/null; then
    capinfos -c "$OUT_FILE" 2>/dev/null | grep -i "number of packets"
else
    echo "Packet count: $(sudo tshark -r "$OUT_FILE" 2>/dev/null | wc -l) packets"
fi
