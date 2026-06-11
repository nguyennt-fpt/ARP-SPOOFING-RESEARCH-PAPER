# Generate realistic normal traffic FROM Windows host (192.168.3.1)
# This adds a second NORMAL MAC (00:50:56:C0:00:01) to the capture
# Run in PowerShell on Windows host while tshark captures on VM-Victim
#
# ARP is generated as side-effect of:
#   - ping → ICMP triggers ARP resolution
#   - TCP connection attempts → ARP for next-hop
#   - Flushing ARP cache → forces re-resolution
#
# Usage: .\scripts\capture\windows_host_traffic.ps1
# Stop: Ctrl+C

$VMs = @("192.168.3.100", "192.168.3.101", "192.168.3.102")
$Intervals = @(5, 8, 12, 15, 20)  # random-ish: not machine-perfect

Write-Host "Generating normal traffic from Windows host (Ctrl+C to stop)..."
Write-Host "Windows host MAC: 00:50:56:C0:00:01 → labeled NORMAL in dataset"
Write-Host ""

while ($true) {
    # Pick a random VM to ping
    $target = $VMs | Get-Random
    $count  = Get-Random -Minimum 2 -Maximum 6

    Write-Host "  ping $target -n $count" -ForegroundColor Gray
    ping $target -n $count | Out-Null

    # Random sleep from the interval list
    $sleep = $Intervals | Get-Random
    Start-Sleep -Seconds $sleep

    # Occasionally flush ARP cache → forces re-resolution on next connection
    if ((Get-Random -Minimum 0 -Maximum 5) -eq 0) {
        Write-Host "  [flush ARP cache]" -ForegroundColor DarkGray
        arp -d * 2>$null
        Start-Sleep -Seconds 1
        ping ($VMs | Get-Random) -n 1 | Out-Null  # immediate re-resolution
    }

    Start-Sleep -Seconds (Get-Random -Minimum 3 -Maximum 10)
}
