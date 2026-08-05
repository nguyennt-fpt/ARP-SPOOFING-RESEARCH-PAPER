# Full Study — Capture Protocol (9 Scenarios)

## Testbed

| VM | Role | IP | MAC | Interface |
|---|---|---|---|---|
| VM-Victim | Observer/Capture | 192.168.3.100 | 00:0C:29:21:AF:07 | ens33 |
| VM-Guest | Legitimate VM | 192.168.3.101 | 00:0C:29:90:95:30 | ens33 |
| VM-Attacker | Attacker | 192.168.3.102 | 00:0C:29:A6:71:5E | ens33 |
| Gateway | Windows host VMnet1 | 192.168.3.1 | 00:50:56:C0:00:01 | — |

Network: VMware Workstation Pro 17.0.0, Host-Only VMnet1, subnet 192.168.3.0/24

---

## Split Plan

| Set | Scenarios | Labels present |
|---|---|---|
| **Train** | S1, S2, S5, S6, S7 | NORMAL, NORMAL_VM, ATTACK |
| **Test** | S3, S4, S8, S9, S10 | NORMAL, NORMAL_VM, ATTACK (S9 mixed has all 3 classes; S3/S4/S10 ATTACK only; S8 NORMAL_VM only) |

---

## Scenario Definitions

| # | Name | Duration | Class(es) | Notes |
|---|---|---|---|---|
| S1 | Normal only | **30 min** | NORMAL | No attack, VM-Guest OFF — 3 NORMAL MACs (Victim + WinHost + Host2) |
| S2 | VM startup | **15 min** | NORMAL_VM | VM-Guest boot + DHCP + real traffic |
| S3 | bettercap | **20 min** | ATTACK | Test-only — unseen tool |
| S4 | Scapy fake OUI | **20 min** | ATTACK | Test-only — unseen tool + fake MAC OUI (Dell 00:14:22); F6=0 |
| S5 | arpspoof one-way | **20 min** | ATTACK | Train: Attacker→Victim |
| S6 | arpspoof bidir | **20 min** | ATTACK | Train: both directions |
| S7 | VM-Guest idle | **20 min** | NORMAL_VM | Train: VM-Guest running, no events |
| S8 | VM-Guest restart | **15 min** | NORMAL_VM | Test: restart burst + recovery |
| S9 | Mixed | **20 min** | NORMAL + NORMAL_VM + ATTACK | Test: all three active simultaneously |
| S10 | Low-and-slow | **30 min** | ATTACK | Test-only — adversarial: ~8 pkt/min evasion attempt |
| S11 | bettercap **isolated** | **~10 min** | ATTACK | Test-only — same bettercap config as S3 but ONLY attacker+victim active. Controlled context pair with S3 (busy) for the same-tool cross-context axis (Framing A). Script: `vm_attacker_s11_bettercap_isolated.sh` |

Total capture time: ~210 minutes + setup overhead (+~10 min for S11)

**S11 protocol (controlled context comparison):** capture on VM-Victim with
`bash scripts/capture/tshark_capture.sh s11_bettercap_isolated 600`; run attacker with
`bash scripts/capture/vm_attacker_s11_bettercap_isolated.sh`. Keep VM-Guest/VM-Guest2/VM-Host2
OFF or quiescent (the ONLY difference vs S3 must be network context). After transfer to
`data/full_study/`, re-run `python scripts/full_study_extract.py` (S11 auto-included) then
`python scripts/loto_cross_tool.py` (experiment [E] picks up bettercap isolated↔busy).

> **Window extraction strategy**: T=30s window, step=10s (2/3 overlap) → ~3× windows so với non-overlapping.
> 20 min capture × (60s/10s step) = 120 windows per scenario trước per-MAC.
> Paper framing: *"We extract feature windows of T=30s with a 10s step, yielding overlapping
> samples that improve class representation without relaxing the temporal evaluation constraint."*

---

## Output Files (save to data/full_study/)

```
data/full_study/
  s1_normal.pcap
  s2_vm_startup.pcap
  s3_bettercap.pcap
  s4_scapy_fakeoui.pcap
  s5_arpspoof_oneway.pcap
  s6_arpspoof_bidir.pcap
  s7_vm_idle.pcap
  s8_vm_restart.pcap
  s9_mixed.pcap
  s10_low_and_slow.pcap
  s11_bettercap_isolated.pcap
```

---

## VM-Host2 Setup (làm trước khi capture)

VM-Host2 là host NORMAL thứ 3, giải quyết vấn đề "chỉ 1 NORMAL MAC" trong testbed.

### Tạo VM trong VMware Workstation

```
VM Name   : VM-Host2
OS        : Ubuntu 22.04 Server (same ISO as VM-Guest)
CPU/RAM   : 1 vCPU, 1 GB RAM (minimal)
Network   : Host-Only (VMnet1) — same as other VMs
IP        : 192.168.3.103 (static)
```

### Cấu hình IP tĩnh trên VM-Host2

```bash
# /etc/netplan/00-installer-config.yaml
sudo tee /etc/netplan/00-installer-config.yaml <<EOF
network:
  version: 2
  ethernets:
    ens33:
      addresses: [192.168.3.103/24]
      routes:
        - to: default
          via: 192.168.3.1
      nameservers:
        addresses: [8.8.8.8]
EOF
sudo netplan apply
```

### Lấy MAC address và cập nhật config

```bash
# Chạy trên VM-Host2:
ip link show ens33 | awk '/ether/{print $2}'
# Output ví dụ: 00:0c:29:xx:xx:xx
```

**Sau đó mở `config/testbed.json` và:**
1. Copy MAC vừa lấy được
2. Xóa entry `VM-Host2` khỏi section `"pending"`
3. Thêm vào section `"mac_roles"`:

```json
"00:0c:29:xx:xx:xx": { "label": 0, "name": "VM-Host2", "ip": "192.168.3.103", "note": "Second NORMAL host" }
```

### Cài đặt tools trên VM-Host2

```bash
sudo apt update && sudo apt install -y iputils-ping net-tools
```

---

## Step-by-Step Protocol

### Setup (before any capture)

On all VMs:
```bash
# Verify IPs
ip addr show ens33

# Verify connectivity
ping 192.168.3.1 -c 3
ping 192.168.3.100 -c 3
ping 192.168.3.101 -c 3
ping 192.168.3.102 -c 3
ping 192.168.3.103 -c 3   # VM-Host2 (sau khi tạo)
```

---

### S1 — Normal Only (Train: NORMAL)

**VM-Guest:** SHUT DOWN (not running)
**VM-Attacker:** SHUT DOWN or idle (no attack running)

**[Terminal 1 — VM-Victim]** start capture (30 minutes):
```bash
bash scripts/capture/tshark_capture.sh s1_normal 1800
```

**[Terminal 2 — VM-Victim]** realistic traffic (ARP as side-effect of real connections):
```bash
bash scripts/capture/vm_victim_normal_traffic.sh
```

**[Terminal 3 — VM-Host2]** 2nd NORMAL MAC, different traffic profile:
```bash
bash scripts/capture/vm_host2_traffic.sh
# Script tự in MAC address → copy vào config/testbed.json nếu chưa có
```

**[Windows host — PowerShell]** 3rd NORMAL MAC (Windows gateway):
```powershell
.\scripts\capture\windows_host_traffic.ps1
```

Wait 30 minutes, stop all. Transfer pcap.
Expected: ~180 windows, **3 distinct NORMAL MACs** (VM-Victim, VM-Host2, Win-Gateway).

---

### S2 — VM-Guest Startup (Train: NORMAL_VM)

**VM-Attacker:** SHUT DOWN or idle

**VM-Victim** — start capture (15 minutes):
```bash
bash scripts/capture/tshark_capture.sh s2_vm_startup 900
```

**VM-Guest** — run lifecycle script (lặp 2 lần để fill 15 phút):
```bash
bash scripts/capture/vm_guest_lifecycle.sh startup
bash scripts/capture/vm_guest_lifecycle.sh startup  # lặp lần 2
```

Wait 15 minutes. Transfer pcap. Expected: ~90 windows.

---

### S3 — bettercap (Test: ATTACK)

**VM-Guest:** idle (running, no events)

**VM-Victim** — start capture (20 minutes):
```bash
bash scripts/capture/tshark_capture.sh s3_bettercap 1200
```

**VM-Attacker** — start bettercap attack (wait 10s after capture starts):
```bash
bash scripts/capture/vm_attacker_s3_bettercap.sh 1180
```

Wait 20 minutes. Transfer pcap. Expected: ~120 windows.

---

### S4 — Scapy Fake OUI (Test: ATTACK)

**VM-Guest:** idle

**VM-Victim** — start capture (20 minutes):
```bash
bash scripts/capture/tshark_capture.sh s4_scapy_fakeoui 1200
```

**VM-Attacker** — start Scapy attack (wait 10s):
```bash
sudo python3 scripts/capture/vm_attacker_s4_scapy.py 1180
```

Wait 20 minutes. Transfer pcap. Expected: ~120 windows.

---

### S5 — arpspoof One-Way (Train: ATTACK)

**VM-Victim** — start capture (20 minutes):
```bash
bash scripts/capture/tshark_capture.sh s5_arpspoof_oneway 1200
```

**VM-Attacker** — one-way spoofing (wait 10s):
```bash
bash scripts/capture/vm_attacker_s5.sh 1180
```

Wait 20 minutes. Transfer pcap. Expected: ~120 windows.

---

### S6 — arpspoof Bidirectional (Train: ATTACK)

**VM-Victim** — start capture (20 minutes):
```bash
bash scripts/capture/tshark_capture.sh s6_arpspoof_bidir 1200
```

**VM-Attacker** — bidirectional spoofing (wait 10s):
```bash
bash scripts/capture/vm_attacker_s6.sh 1180
```

Wait 20 minutes. Transfer pcap.

---

### S7 — VM-Guest Idle (Train: NORMAL_VM)

**VM-Guest:** run idle script (2×) to ensure ≥3 packets/window  
**VM-Attacker:** SHUT DOWN or idle

**VM-Victim** — start capture:
```bash
bash scripts/capture/tshark_capture.sh s7_vm_idle 1200
```

**VM-Guest** — run idle script (loop 2× để fill 20 phút):
```bash
bash scripts/capture/vm_guest_lifecycle.sh idle  # script chạy 10 phút
bash scripts/capture/vm_guest_lifecycle.sh idle  # lặp lần 2
```

Wait 20 minutes. Transfer pcap. Expected: ~120 windows.

---

### S8 — VM-Guest Restart (Test: NORMAL_VM)

**VM-Attacker:** SHUT DOWN or idle

**VM-Victim** — start capture (15 minutes — cần đủ thời gian trước + sau burst):
```bash
bash scripts/capture/tshark_capture.sh s8_vm_restart 900
```

**VM-Guest** — restart sequence (lặp 2× để capture nhiều burst event):
```bash
bash scripts/capture/vm_guest_lifecycle.sh restart
bash scripts/capture/vm_guest_lifecycle.sh restart  # lần 2
```

Wait 15 minutes. Transfer pcap. Expected: ~90 windows.

---

### S9 — Mixed (Test: NORMAL + NORMAL_VM + ATTACK)

All VMs active simultaneously. Per-MAC extraction tự động tách thành 3 classes.

**VM-Victim** — start capture (20 minutes):
```bash
bash scripts/capture/tshark_capture.sh s9_mixed 1200
```

**VM-Guest** — lifecycle events (wait 30s after capture):
```bash
bash scripts/capture/vm_guest_lifecycle.sh idle
bash scripts/capture/vm_guest_lifecycle.sh idle
```

**VM-Attacker** — arpspoof attack (wait 60s — cho phép vài NORMAL windows trước):
```bash
bash scripts/capture/vm_attacker_s5.sh 1140
```

Wait 20 minutes. Transfer pcap. Expected: ~360 windows (3 MACs × 120 windows).

---

### S10 — Low-and-Slow Attack (Test: ATTACK adversarial)

**Mục đích:** Test xem model có detect được attacker cố ý giảm tốc độ xuống ~8 pkt/min
để tránh threshold-based monitors. Nếu detect được → behavioral features robust.
Nếu không → honest limitation trong §VI.

**VM-Guest:** idle (running)

**VM-Victim** — start capture (30 phút — cần dài vì ~8 pkt/min = chỉ ~240 pkts):
```bash
bash scripts/capture/tshark_capture.sh s10_low_and_slow 1800
```

**VM-Attacker** — low-and-slow attack (wait 15s):
```bash
bash scripts/capture/vm_attacker_s10_lowslow.sh 1780
```

Wait 30 minutes. Transfer pcap.
Expected: ~180 windows (step=10s), ~8–12 attack packets per window (above MIN_PKTS=3).

> **Note:** S10 uses `arpspoof` directly (not the S4 Scapy script).
> Real attacker OUI — single adversarial dimension: low packet rate only.

---

## Transfer pcap to Windows Host

From VM-Victim, copy to shared folder (VMware shared folder or SCP):

```bash
# Option 1: VMware shared folder (if configured)
cp /tmp/full_study/*.pcap /mnt/hgfs/shared/full_study/

# Option 2: SCP to Windows host
scp /tmp/full_study/*.pcap user@192.168.3.1:/path/to/ARP-SPOOFING/data/full_study/

# Option 3: python http server on Victim, download on Windows
cd /tmp/full_study
python3 -m http.server 8888
# Then on Windows: curl http://192.168.3.100:8888/s1_normal.pcap -o data\full_study\s1_normal.pcap
```

---

## After Transfer: Run Analysis

```powershell
# On Windows host, in project root:
python scripts/full_study_extract.py
python scripts/loto_cross_tool.py
```
