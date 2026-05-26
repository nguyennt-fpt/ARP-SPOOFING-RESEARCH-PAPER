# Migration Plan: VirtualBox Bridged → VMware Workstation Pro (Host-Only)

**Ngày lập:** 2026-05-25  
**Lý do chuyển:** VirtualBox Host-Only lỗi driver trên Windows → dùng VMware Host-Only (adapter VMnet1 cài tự động cùng VMware, không cần driver riêng)  
**Ước tính thời gian:** ~3–4 giờ (bao gồm download + import VM)  
**Mục tiêu:** Môi trường isolated, reproducible, không có background noise từ LAN thật

---

## Tại sao VMware Host-Only không bị lỗi driver?

| | VirtualBox Host-Only | VMware Host-Only |
|---|---|---|
| Cài adapter | Cần cài driver riêng (hay lỗi trên Windows 11) | **Tự cài cùng VMware** (VMnet1 adapter) |
| Cách tạo | VirtualBox Network Manager → Create | VMware Virtual Network Editor → VMnet1 có sẵn |
| Host IP | Phải cấu hình thủ công | **Tự động** — Windows thấy "VMware Network Adapter VMnet1" |
| Kết quả | ❌ Lỗi trên máy user | ✅ Hoạt động ngay sau khi cài VMware |

---

## Tổng quan thay đổi so với kế hoạch cũ

| Hạng mục | VirtualBox Bridged (cũ) | VMware Host-Only (mới) |
|---|---|---|
| Hypervisor | VirtualBox 7.1.4 | VMware Workstation Pro 17.0.0 |
| Network mode | Bridged (có background traffic) | **Host-Only VMnet1** (isolated) |
| OUI của VM NIC | `08:00:27` (Intel PRO/1000) | `00:0C:29` (VMware E1000/VMXNET3) |
| Host MAC trên mạng | Không xuất hiện (Bridged capture từ VM) | `00:50:56:C0:00:01` (VMnet1 adapter — cũng là VMware OUI) |
| Subnet | 192.168.2.x (shared với home LAN) | **192.168.3.0/24** (riêng biệt) |
| Gateway thật | 192.168.2.253 (router nhà) | **192.168.3.1** (Windows host — VMnet1) |
| VM_OUIS trong script | `08:00:27` | `00:0c:29` + `00:50:56` (đã có sẵn trong script) ✅ |

> **Lưu ý F6:** `VM_OUIS = {"08:00:27", "00:0c:29", "52:54:00", "00:50:56"}` — đã bao gồm cả VMware VM OUI (`00:0c:29`) và VMware Host OUI (`00:50:56`). Không cần sửa script.

> **Gateway thật vs imaginary:** Với VMware Host-Only, Windows host (192.168.3.1) **thực sự tồn tại** và respond ARP. Attack command dùng 192.168.3.1 thay vì imaginary 192.168.3.254 → thực tế hơn.

---

## PHASE 0 — Chuẩn bị (5 phút)

### 0.1 Backup pilot data cũ
```powershell
cd "d:\Workspace\ARP-SPOOFING"
mkdir data\pilot_bridged_backup
copy data\pilot\*.pcap data\pilot_bridged_backup\
```

### 0.2 Tắt tất cả VM trong VirtualBox
Đảm bảo VM-Attacker, VM-Victim, VM-Guest đã Powered Off.

---

## PHASE 1 — Cài đặt VMware Workstation Pro (30–60 phút)

### 1.1 Download VMware Workstation Pro

VMware Workstation Pro **miễn phí** từ tháng 5/2024 (Broadcom):

```
URL: https://support.broadcom.com/group/ecx/productdownloads?subfamily=VMware+Workstation+Pro
Yêu cầu: Đăng ký tài khoản Broadcom (miễn phí)
Version: VMware Workstation Pro 17.x for Windows
File: VMware-workstation-full-17.x.x-xxxxx.exe (~600 MB)
```

> Nếu URL khó tìm, search: `VMware Workstation Pro 17 free download Broadcom 2024`

### 1.2 Cài đặt

Chạy installer → **Typical installation** → Finish. Khởi động lại máy nếu được yêu cầu.

Sau khi cài, kiểm tra trong **Control Panel → Network Connections**:
- Phải thấy: `VMware Network Adapter VMnet1` (Host-Only)
- Phải thấy: `VMware Network Adapter VMnet8` (NAT)

---

## PHASE 2 — Cấu hình VMnet1 (Host-Only Network) (10 phút)

### 2.1 Mở Virtual Network Editor

```
VMware Workstation → Edit → Virtual Network Editor
  → (Cần quyền Admin: click "Change Settings")
```

### 2.2 Cấu hình VMnet1

```
Chọn VMnet1 (Type = Host-only) → Cấu hình:

  ☐ Connect a host virtual adapter to this network  (TICK — để host có IP)
  ☐ Use local DHCP service to distribute IP...      (BỎ TICK — dùng static IP)
  
  Subnet IP:   192.168.3.0
  Subnet mask: 255.255.255.0
  
  → Apply → OK
```

### 2.3 Set IP cho Windows host trên VMnet1

```
Windows → Control Panel → Network and Internet → Network Connections
  → Tìm "VMware Network Adapter VMnet1"
  → Right-click → Properties
  → Internet Protocol Version 4 (TCP/IPv4) → Properties
  → Use the following IP address:
     IP address:    192.168.3.1
     Subnet mask:   255.255.255.0
     Default gateway: (để trống)
  → OK → Close
```

> Sau bước này, Windows host có IP `192.168.3.1` trên VMnet1.  
> MAC của VMnet1 thường là `00:50:56:C0:00:01` (VMware Host OUI).

---

## PHASE 3 — Import VM từ VirtualBox sang VMware (60 phút)

### Cách A — Export OVF từ VirtualBox rồi Import vào VMware (khuyến nghị)

#### A1 — Export từ VirtualBox

```
VirtualBox → Chọn VM → Machine → Export to OCI
  Format: OVF 1.0
  Lưu vào: D:\Workspace\ARP-SPOOFING\vm_export\
  (Làm cho cả 3 VM: victim.ovf, guest.ovf, attacker.ovf)
```

```powershell
# Tạo thư mục trước:
mkdir "D:\Workspace\ARP-SPOOFING\vm_export"
```

#### A2 — Import vào VMware

```
VMware → File → Open → chọn victim.ovf
  VM name: ARP-Victim
  Storage: D:\VMware\ARP-Lab\Victim\
  → Import

(Lặp lại cho guest.ovf → ARP-Guest, attacker.ovf → ARP-Attacker)
```

> Nếu lỗi "OVF specification violation" → click **Retry** (VMware thường import được dù có warning này).

---

### Cách B — Tạo VM mới từ ISO (nếu import lỗi)

```
VMware → File → New Virtual Machine → Typical
  → ISO: ubuntu-22.04.x-live-server-amd64.iso  (hoặc kali-linux ISO)
  → Guest OS: Ubuntu 64-bit (hoặc Debian 64-bit cho Kali)
  → VM name: ARP-Victim / ARP-Guest / ARP-Attacker
  → Disk: 20 GB
  → Finish
```

**VM-Victim & VM-Guest:** Cài Ubuntu Server, username=`arplab`, password=`arplab123`  
Sau khi cài: `sudo apt install -y tshark` (chọn YES cho non-superusers)

**VM-Attacker:** Cài Kali Linux, username=`kali`

---

## PHASE 4 — Gán VMnet1 cho từng VM (5 phút)

```
VMware → Chọn ARP-Victim → Settings (Ctrl+D)
  → Hardware → Network Adapter
  → Network connection: ⦿ Host-only: A private network shared with the host
  → OK

(Làm tương tự cho ARP-Guest và ARP-Attacker)
```

> **Quan trọng:** Chọn "Host-only" (VMnet1) — không chọn "Bridged" hay "NAT".

---

## PHASE 5 — Cấu hình IP tĩnh trong từng VM (20 phút)

Bật từng VM, đăng nhập, **kiểm tra tên interface trước**:

```bash
ip link show
# VMware thường dùng: ens33 hoặc eth0
# Ghi lại tên interface và MAC address (00:0C:29:xx:xx:xx)
```

### 5.1 VM-Victim — IP 192.168.3.100

```bash
# Thay ens33 bằng tên interface thực tế
IFACE=ens33

# Set tạm thời (kiểm tra ngay)
sudo ip addr flush dev $IFACE
sudo ip addr add 192.168.3.100/24 dev $IFACE
sudo ip link set $IFACE up

# Test: ping Windows host
ping -c 3 192.168.3.1   # phải có reply

# Làm persistent (netplan):
sudo tee /etc/netplan/01-arplab.yaml << 'EOF'
network:
  version: 2
  ethernets:
    ens33:
      dhcp4: false
      addresses:
        - 192.168.3.100/24
      routes:
        - to: default
          via: 192.168.3.1
EOF
sudo netplan apply
```

### 5.2 VM-Guest — IP 192.168.3.101

```bash
IFACE=ens33   # kiểm tra lại

sudo ip addr flush dev $IFACE
sudo ip addr add 192.168.3.101/24 dev $IFACE
sudo ip link set $IFACE up

sudo tee /etc/netplan/01-arplab.yaml << 'EOF'
network:
  version: 2
  ethernets:
    ens33:
      dhcp4: false
      addresses:
        - 192.168.3.101/24
      routes:
        - to: default
          via: 192.168.3.1
EOF
sudo netplan apply
```

### 5.3 VM-Attacker — IP 192.168.3.102 (Kali)

```bash
# Kiểm tra tên connection
nmcli con show

# Set static IP (thay "Wired connection 1" bằng tên thực tế)
sudo nmcli con mod "Wired connection 1" \
  ipv4.method manual \
  ipv4.addresses 192.168.3.102/24 \
  ipv4.gateway 192.168.3.1

sudo nmcli con up "Wired connection 1"
ip addr show
```

---

## PHASE 6 — Verify Connectivity (5 phút)

### 6.1 Ping test từ VM-Victim

```bash
ping -c 3 192.168.3.1    # Windows host (gateway thật) → phải có reply
ping -c 3 192.168.3.101  # VM-Guest → phải có reply
ping -c 3 192.168.3.102  # VM-Attacker → phải có reply
```

### 6.2 Kiểm tra ARP sạch — không có thiết bị LAN thật

```bash
# Trên VM-Victim:
sudo tshark -i ens33 -f "arp" -c 30

# Được phép thấy:
# 00:0c:29:xx:xx:xx   ← VM MACs (Guest, Victim, Attacker)
# 00:50:56:c0:00:01   ← Windows host VMnet1 adapter (cũng VMware OUI)

# KHÔNG được thấy:
# c0:49:43:77:bd:5f   ← gateway router nhà cũ
# bc:03:58:88:6d:6e   ← thiết bị LAN thật
```

**✅ Chỉ thấy `00:0c:29:*` và `00:50:56:*` → Phase 2–5 thành công.**  
**❌ Vẫn thấy thiết bị lạ → kiểm tra lại Phase 4 (có thể chọn sai Bridged).**

---

## PHASE 7 — Fix Script gate3_ml_check.py ✅ ĐÃ FIX

Script đã được fix (F6 dominant MAC). Xem [scripts/gate3_ml_check.py](../scripts/gate3_ml_check.py) dòng 78–83.

**VM_OUIS** đã bao gồm cả VMware OUI — không cần thay đổi:
```python
VM_OUIS = {"08:00:27", "00:0c:29", "52:54:00", "00:50:56"}
#                       ↑ VMware VM    ↑ QEMU      ↑ VMware Host
```

---

## PHASE 8 — Re-capture Pilot trong VMware Host-Only (40 phút)

Cả 3 VM phải đang chạy và có IP. Mọi capture thực hiện trên **VM-Victim**.

### Session A — Normal traffic (5 phút)

**Mục tiêu:** ARP bình thường của VM-Victim giao tiếp với các host khác.

```bash
# === VM-Victim: Terminal 1 — Bắt đầu capture ===
sudo tshark -i ens33 -f "arp" -w /tmp/pilot_normal_v2.pcap -a duration:300
# Chờ thấy "Capturing on 'ens33'" rồi mới mở terminal 2

# === VM-Victim: Terminal 2 — Generate traffic ===
ping -c 60 192.168.3.101   # ping VM-Guest
ping -c 30 192.168.3.1     # ping Windows host (gateway thật)
```

### Session B — VM Guest traffic (5–10 phút)

**Mục tiêu:** ARP từ VM-Guest lifecycle — startup ARP, gratuitous ARP, interface restart.

```bash
# === VM-Victim — Bắt đầu capture ===
sudo tshark -i ens33 -f "arp" -w /tmp/pilot_vm_v2.pcap -a duration:600

# === VM-Guest — Simulate VM lifecycle (sau khi capture bắt đầu) ===

# Bước 1: Gratuitous ARP (simulate VM vừa khởi động)
sudo arping -A -c 5 192.168.3.101 -I ens33

# Bước 2: ARP requests bình thường
arping -c 20 192.168.3.100   # resolve VM-Victim
arping -c 10 192.168.3.1     # resolve gateway

# Bước 3: Simulate interface restart → GARP burst (quan trọng!)
sudo ip link set ens33 down
sleep 3
sudo ip link set ens33 up
sudo ip addr add 192.168.3.101/24 dev ens33 2>/dev/null || true
sleep 2
sudo arping -A -c 3 192.168.3.101 -I ens33

# Bước 4: Normal traffic thêm
ping -c 30 192.168.3.100
```

### Session C — Attack traffic (5 phút)

**Mục tiêu:** arpspoof từ VM-Attacker giả mạo gateway (192.168.3.1 = Windows host).

```bash
# === VM-Victim — Bắt đầu capture ===
sudo tshark -i ens33 -f "arp" -w /tmp/pilot_attack_v2.pcap -a duration:300

# === VM-Attacker — Chạy attack ===
# Giả mạo gateway (192.168.3.1 = Windows host, IP có thật)
# Interface Kali: kiểm tra bằng "ip link show" trước (thường eth0 hoặc ens33)
sudo arpspoof -i eth0 -t 192.168.3.100 192.168.3.1
# Ctrl+C sau khi capture trên VM-Victim dừng
```

### Copy file về Windows

```bash
# Cách 1 — Python HTTP server trên VM-Victim:
cd /tmp && python3 -m http.server 8080
# Từ Windows: http://192.168.3.100:8080/pilot_normal_v2.pcap  (và các file khác)
```

```powershell
# Trên Windows — đặt vào đúng thư mục:
cd "d:\Workspace\ARP-SPOOFING"
copy <path>\pilot_normal_v2.pcap  data\pilot\pilot_normal.pcap
copy <path>\pilot_vm_v2.pcap      data\pilot\pilot_vm.pcap
copy <path>\pilot_attack_v2.pcap  data\pilot\pilot_attack.pcap
```

---

## PHASE 9 — Re-validate (10 phút)

```powershell
cd "d:\Workspace\ARP-SPOOFING"
python scripts/gate3_ml_check.py
```

**Kết quả kỳ vọng:**
```
Feature extraction (T=30s windows)
  NORMAL:    8–15 windows
  NORMAL_VM: 8–15 windows  ← nếu < 5: xem troubleshoot bên dưới
  ATTACK:    8–15 windows

5-Fold Cross-Validation Results:
  F1 macro : >= 0.80     ← mục tiêu >= 0.75
  Accuracy : >= 0.85

OUI-only model (F6) vs full model comparison:
  F1 (F6 OUI only) : ~0.167  ← Attacker và VM-Guest cùng OUI (00:0c:29) → không phân biệt được
  F1 (F1-F10 full) : >= 0.85
  Difference       : >= 0.60  full > OUI [OK]
```

**Troubleshoot — NORMAL_VM có ít windows:**
```bash
# Session B cần dài hơn hoặc nhiều activity hơn:
sudo tshark -i ens33 -f "arp" -w /tmp/pilot_vm_v2.pcap -a duration:900  # 15 phút
# Và thêm nhiều vòng ip link down/up (mỗi vòng = 1 GARP burst mới)
```

---

## PHASE 10 — Cập nhật Documents (15 phút)

### 10.1 notes/pilot-study-checklist.md

**Chỗ 1 — Session B, VM-Guest MAC:**
```
CŨ:  30:03:c8:7c:17:cb — KHÔNG phải VirtualBox OUI
MỚI: 00:0C:29:XX:XX:XX (VMware) — là hypervisor OUI (00:0c:29)
     → F6 fail không phải vì OUI khác mà vì Attacker VM cùng OUI với VM-Guest
```

**Chỗ 2 — Gate 2 Notes:**
```
CŨ:  Capture thực hiện từ VM-Victim (Ubuntu Server). Network = Bridged.
MỚI: Capture thực hiện từ VM-Victim (Ubuntu Server). Network = VMware Host-Only (VMnet1).
     Hypervisor: VMware Workstation Pro 17.x
     Subnet: 192.168.3.0/24. Gateway: 192.168.3.1 (Windows host VMnet1).
     Isolated — không có thiết bị thật từ home LAN.
```

**Chỗ 3 — Gate 3, lý do F6=0.167:**
```
CŨ:  VM-Guest MAC 30:03:c8:7c:17:cb không phải VirtualBox OUI → F6-only fail
MỚI: Cả 3 VM đều dùng OUI 00:0c:29 (VMware) → F6=1 cho tất cả windows
     → F6 là constant, không phân biệt được NORMAL_VM vs ATTACK
     → Full model dùng F1 (ratio): attack>>vm≈normal → phân biệt được
```

### 10.2 notes/session-02-paper-plan.md — INSIGHT L1

```
CŨ:
  L1 — OUI alone fails: F6-only F1=0.167; VM-Guest MAC (30:03:c8:7c:17:cb)
       is not a VirtualBox OUI (08:00:27).

MỚI:
  L1 — OUI alone fails: F6-only F1=0.167 because all VMs — including the
       attacker — share the same hypervisor OUI (00:0C:29, VMware).
       OUI-based filtering cannot distinguish attacker VMs from legitimate
       VM-Guest traffic when both run on the same hypervisor.
```

### 10.3 notes/session-01-research-direction.md — Section 6

```
CŨ:
  VirtualBox — Bridged/Host-Only Network
  Host machine: tshark/Wireshark capture tất cả ARP

MỚI:
  VMware Workstation Pro 17.x — Host-Only Network (VMnet1, isolated)
  Subnet: 192.168.3.0/24
  Host/Gateway: 192.168.3.1 (Windows host VMnet1 adapter, MAC 00:50:56:C0:00:01)
  VM-Attacker: Kali Linux, 192.168.3.102
  VM-Victim:   Ubuntu 22.04 Server, 192.168.3.100 ← capture point
  VM-Guest:    Ubuntu 22.04 Server, 192.168.3.101
  Capture: tshark 3.6.2 trên VM-Victim (promiscuous mode)
  Không có background traffic từ thiết bị thực (fully isolated)
```

---

## PHASE 11 — Chuẩn bị Full Study S1–S9

### Attack commands với gateway thật 192.168.3.1

| Scenario | Tool | Command |
|---|---|---|
| S1 | arpspoof | `sudo arpspoof -i eth0 -t 192.168.3.100 192.168.3.1` |
| S2 | ettercap | `sudo ettercap -T -q -M arp:remote /192.168.3.100// /192.168.3.1//` |
| S3 | bettercap | `sudo bettercap -eval "set arp.spoof.targets 192.168.3.100; arp.spoof on"` |
| S4 | Scapy | Custom script, target=`192.168.3.100`, gateway=`192.168.3.1` |

### Cài bettercap (S3)
```bash
# VM-Attacker (Kali):
sudo apt update && sudo apt install bettercap -y
bettercap --version
```

### Tạo thư mục full study
```powershell
cd "d:\Workspace\ARP-SPOOFING"
New-Item -ItemType Directory -Force -Path @(
  "data\full_study\S1_arpspoof_attack",
  "data\full_study\S2_ettercap_attack",
  "data\full_study\S3_bettercap_attack",
  "data\full_study\S4_scapy_attack",
  "data\full_study\S5_normal_browse",
  "data\full_study\S6_normal_multihost",
  "data\full_study\S7_vm_idle",
  "data\full_study\S8_vm_restart",
  "data\full_study\S9_mixed"
)
```

---

## Checklist Tổng Kết

### Phase 0 — Chuẩn bị
- [ ] Backup pilot data cũ vào `data/pilot_bridged_backup/`
- [ ] Tắt tất cả VM trong VirtualBox

### Phase 1 — VMware
- [ ] Download VMware Workstation Pro 17 (Broadcom, free)
- [ ] Cài xong, thấy "VMware Network Adapter VMnet1" trong Network Connections ✅

### Phase 2 — VMnet1 Config
- [ ] Virtual Network Editor: VMnet1 subnet = 192.168.3.0/255.255.255.0, DHCP off
- [ ] Windows host: VMnet1 IP = 192.168.3.1

### Phase 3 — Import VM
- [ ] ARP-Victim import/tạo xong, login được
- [ ] ARP-Guest import/tạo xong, login được
- [ ] ARP-Attacker import/tạo xong, login được

### Phase 4 — Gán VMnet1
- [ ] ARP-Victim → Host-only (VMnet1)
- [ ] ARP-Guest → Host-only (VMnet1)
- [ ] ARP-Attacker → Host-only (VMnet1)

### Phase 5 — IP Config
- [ ] VM-Victim: 192.168.3.100, gateway 192.168.3.1
- [ ] VM-Guest: 192.168.3.101, gateway 192.168.3.1
- [x] VM-Attacker: 192.168.3.102, gateway 192.168.3.1
- [x] Ghi lại MAC của từng VM: Victim=`00:0C:29:21:AF:07`, Guest=`00:0C:29:90:95:30`, Attacker=`00:0C:29:A6:71:5E`

### Phase 6 — Verify
- [ ] ping VM-Victim → 192.168.3.1 (Windows host): ✅
- [ ] ping VM-Victim → 192.168.3.101 (VM-Guest): ✅
- [ ] tshark: chỉ thấy 00:0c:29:* và 00:50:56:* ✅

### Phase 7 — Script Fix ✅ ĐÃ XONG
- [x] F6 dominant MAC đã fix

### Phase 8 — Re-capture
- [x] Session A: pilot_normal.pcap (5 phút)
- [x] Session B: pilot_vm.pcap (10 phút, arping + ip link down/up)
- [x] Session C: pilot_attack.pcap (5 phút, arpspoof → 192.168.3.1)
- [x] Copy 3 file về data/pilot/

### Phase 9 — Re-validate
- [x] `python scripts/gate3_ml_check.py` → F1 macro = **0.944** ✅ (target ≥ 0.75)
- [x] F6-only = 0.148, Full = 1.000, delta = **+0.852** ✅ (target ≥ 0.60)
- [x] Windows: NORMAL=13, NORMAL_VM=11, ATTACK=10 (total=34) ✅

### Phase 10 — Documents
- [x] pilot-study-checklist.md: sửa MAC + F6 + network mode + Gate 3 numbers
- [x] session-02-paper-plan.md: sửa INSIGHT L1 + core_novelty delta
- [x] session-01-research-direction.md: sửa testbed description

### Phase 11 — Full Study Prep
- [ ] Cài bettercap trên VM-Attacker
- [ ] Tạo thư mục data/full_study/S1–S9

---

## Testbed Specs (final — điền MAC sau Phase 5)

| Component | Detail |
|---|---|
| Hypervisor | VMware Workstation Pro 17.0.0 |
| Network mode | **Host-Only (VMnet1)** — isolated from physical LAN |
| Subnet | 192.168.3.0/24 |
| Gateway | 192.168.3.1 (Windows host — VMware Network Adapter VMnet1) |
| Host MAC | `00:50:56:C0:00:01` (VMware Host OUI) |
| VM-Attacker | Kali Linux Rolling, 192.168.3.102, MAC `00:0C:29:A6:71:5E` |
| VM-Victim | Ubuntu 22.04 Server, 192.168.3.100, MAC `00:0C:29:21:AF:07` |
| VM-Guest | Ubuntu 22.04 Server, 192.168.3.101, MAC `00:0C:29:90:95:30` |
| RAM per VM | 2048 MB |
| NIC type | VMware E1000 (default) hoặc VMXNET3 |
| Capture tool | tshark 3.6.2 on VM-Victim |
| Attack tool (S1) | dsniff 2.4b1 (arpspoof) |
