# Pilot Study Checklist — Validate trước khi viết paper

**Mục tiêu:** 3–4 tuần kiểm chứng kỹ thuật. Pass cả 3 Gates → tiến hành full study.  
**Nếu fail:** xem phần Pivot Plan ở cuối mỗi Gate.

---

## GATE 1 — Public dataset có đủ ARP traffic không
**Thời gian:** 2–3 ngày (hoàn thành: 2026-05-17)  
**Công cụ dùng thực tế:** Python + Scapy (`scripts/gate1_fast.py` — streaming, không load RAM)

### Chuẩn bị
- [ ] ~~Tạo tài khoản IEEE DataPort~~ — bỏ qua, IoTID20 không dùng được
- [ ] ~~Download IoTID20~~ — thử nhưng thay bằng CICIoT2023
- [x] Cài Python + Scapy: `pip install scapy` (dùng PcapReader thay tshark)
- [x] Xác định file pcap chứa MITM/ARP traffic: `MITM-ArpSpoofing.pcap` trong CICIoT2023

### Kiểm tra volume (dataset cuối cùng: CICIoT2023)
- [x] Chạy script đếm ARP packets: `python scripts/gate1_fast.py <path>/MITM-ArpSpoofing.pcap`
- [x] Ghi lại: **48,946 ARP packets**

### Kiểm tra diversity
- [x] Đếm MAC address unique: **76 unique MACs**
- [x] Phân bố opcode: request=**30,746** , reply=**18,200**
- [x] Gratuitous ARP: **13,436** — dấu hiệu rõ ràng của spoofing attack
- [x] MAC-IP binding changes: **553** — xác nhận poisoning đang diễn ra

### Kiểm tra có phân biệt attack vs normal không
- [x] MAC-IP changes = 553 → attack traffic tách biệt rõ với normal
- [x] Spot-check: 33 IoT devices bị tấn công đồng loạt, không phải 1 tool duy nhất

### Decision
- [x] **GO:** 48,946 ARP ✅ (>20,000) | 76 MACs ✅ (>5) | có cả request lẫn reply ✅
- [ ] ~~PARTIAL~~ — không cần
- [ ] ~~NO-GO~~ — không áp dụng

**Kết quả Gate 1:** `[x] GO` (với CICIoT2023)

| Dataset | ARP packets | Unique MACs | Kết quả | Lý do |
|---|---|---|---|---|
| IoTID20 | 1,069 | — | NO-GO | Full capture, ARP < 0.1% |
| Kitsune ARP MitM | 1,717 | 6 | NO-GO | Ettercap request-heavy, VMware OUI |
| Cap_1_10VM_1Apache (PMC 2022) | 784 | 12 | NO-GO | Docker Bridge (02:42:ac:), không đại diện LAN thực |
| **CICIoT2023 MITM-ArpSpoofing.pcap** | **48,946** | **76** | **GO ✅** | 33 IoT devices bị tấn công đồng loạt |

**Lưu ý thiết kế:**
- CICIoT2023 dùng cho **E2 (cross-environment test) ONLY** — không train trên dataset này
- Domain shift IoT ↔ LAN cần acknowledge trong Limitations section
- Training set: Testbed 100%; E2 test: CICIoT2023 attack-only (không có NORMAL_VM class)

---

> **Pivot Plan Gate 1:** Nếu IoTID20 không đủ → thử CICIoMT2024 (download từ https://www.unb.ca/cic/datasets/iomt-dataset-2024.html). Nếu cả hai đều ít → bỏ public dataset, dùng testbed 100% + đổi claim thành "controlled cross-scenario study" thay vì "hybrid dataset".

---

## GATE 2 — Testbed capture được traffic đúng không
**Thời gian:** 3–5 ngày  
**Công cụ cần:** VirtualBox (hoặc VMware), Kali Linux ISO, Ubuntu ISO, Wireshark/tshark, Python + Scapy

### Cài đặt môi trường
- [x] ~~Cài VirtualBox~~ → **Chuyển sang VMware Workstation Pro 17.0.0** (VirtualBox Host-Only driver lỗi trên Windows 11)
- [x] Tạo VM-Attacker: Kali Linux, 192.168.3.102, MAC `00:0C:29:A6:71:5E`, network = **VMware Host-Only (VMnet1)**
- [x] Tạo VM-Victim: Ubuntu 22.04, 192.168.3.100, MAC `00:0C:29:21:AF:07`, network = **VMware Host-Only (VMnet1)**
- [x] Tạo VM-Guest: Ubuntu 22.04, 192.168.3.101, MAC `00:0C:29:90:95:30`, network = **VMware Host-Only (VMnet1)**
- [x] Verify cả 3 VM cùng subnet 192.168.3.0/24, gateway = 192.168.3.1 (Windows host VMnet1)
- [x] Cài tshark trên VM-Victim (Ubuntu Server, không có GUI): `sudo apt install tshark`

### Thu traffic Pilot (VMware Host-Only, subnet 192.168.3.0/24)

**Session A — Normal traffic:**
- [x] Bật VM-Victim, capture ARP traffic (arping loop để tạo dense ARP)
- [x] Capture trên VM-Victim: `sudo tshark -i ens33 -f "arp" -w /tmp/pilot_normal.pcap`
- [x] Ghi lại: **13 windows** (T=30s) ✅

**Session B — VM Guest traffic:**
- [x] Bật VM-Guest, simulate lifecycle: arping, gratuitous ARP, ip link down/up
- [x] Capture trên VM-Victim (observer): `sudo tshark -i ens33 -f "arp" -w /tmp/pilot_vm.pcap`
- [x] Ghi lại: **11 windows** (T=30s) ✅
- [x] Check OUI của VM-Guest: `00:0C:29:90:95:30` — **VMware OUI (00:0c:29)** — cùng OUI với Attacker

**Session C — Attack traffic:**
- [x] Trên VM-Attacker: `sudo arpspoof -i ens33 -t 192.168.3.100 192.168.3.1`
- [x] Capture trên VM-Victim: `sudo tshark -i ens33 -f "arp" -w /tmp/pilot_attack.pcap`
- [x] Ghi lại: **10 windows** (T=30s) ✅

### Kiểm tra feature extraction pipeline
- [x] Chạy `python scripts/gate3_ml_check.py` trên 3 file pcap
- [x] Kết quả: NORMAL=13 windows, NORMAL_VM=11 windows, ATTACK=10 windows (total=34)

### Kiểm tra visual separation
- [x] F1 (reply/request ratio) của attack >> normal và vm → **tách biệt rõ ràng** ✅
- [x] F6 (OUI): Cả 3 VM đều dùng OUI `00:0c:29` (VMware) → F6=1 cho mọi window → **F6 đơn lẻ không đủ**
- [x] **Finding quan trọng:** Khi attacker cùng hypervisor với VM-Guest → OUI filtering hoàn toàn fail → cần multi-feature → strengthen paper claim

### Decision
- [x] **GO:** Capture được cả 3 loại ✅ | Feature separation rõ ✅ | Pipeline hoạt động ✅

**Kết quả Gate 2:** `[x] GO`  
**Ghi chú:** Capture thực hiện từ VM-Victim (Ubuntu Server, tshark). Hypervisor: VMware Workstation Pro 17.0.0, Network: Host-Only VMnet1 (isolated). Tất cả VM dùng OUI `00:0c:29` — finding này hỗ trợ claim multi-feature mạnh hơn (không phải "OUI sai" mà "OUI không phân biệt được attacker vs legitimate VM").

---

> **Pivot Plan Gate 2:** Nếu bridged mode không capture được → thử host-only network + port mirroring. Nếu F1 overlap hoàn toàn → xem lại window size (thử T=10s, T=60s). Đây thường là vấn đề kỹ thuật có thể fix, không phải vấn đề research.

---

## GATE 3 — Có signal ML không
**Thời gian:** 3–5 ngày  
**Công cụ cần:** Python, sklearn, imbalanced-learn, Jupyter Notebook

### Chuẩn bị dataset nhỏ
- [x] Dùng data từ Gate 2 (pilot_normal.pcap, pilot_vm.pcap, pilot_attack.pcap) — VMware Host-Only
- [x] Extract tất cả 10 features (F1–F10) cho mỗi window T=30 giây (`scripts/gate3_ml_check.py`)
- [x] Label: NORMAL=0, NORMAL_VM=1, ATTACK=2
- [x] Số windows: NORMAL=**13** VM=**11** ATTACK=**10** (total=**34**)

### Train quick model
- [x] Cài thư viện: `pip install scikit-learn`
- [x] Chạy 5-fold cross-validation (StratifiedKFold)
- [x] Ghi kết quả F1 macro: **0.944 ± 0.111**
- [x] Accuracy: **0.943 ± 0.114**

### Kiểm tra per-class performance
- [x] Pilot data 34 windows — đủ signal cho 5-fold CV, full per-class report sẽ chạy trên full study data

### Kiểm tra: OUI alone có đủ không? (quan trọng)
- [x] F1 của model chỉ dùng F6: **0.148**
- [x] F1 của model dùng F1–F10: **1.000**
- [x] Chênh lệch: **+0.852** → full >> OUI ✅
- [x] **Lý do gap lớn:** Cả 3 VM (Victim, Guest, Attacker) đều dùng OUI `00:0c:29` (VMware) → F6=1 cho mọi window → F6 là constant, không phân biệt được. Full model dùng F1 (ratio), F2 (unsolicited), F3 (gratuitous) → phân biệt được ATTACK vs NORMAL_VM.

### Kiểm tra attacker fake OUI
- [ ] Bỏ qua ở pilot — gap F6 vs full đã đủ lớn (+0.852). Sẽ thực hiện trong full study (Scenario S4: Scapy custom với fake OUI).

### Decision
- [x] **GO:** F1 macro = 0.944 ✅ (>0.75) | Full >> OUI-only ✅ (+0.852 > 0.1)

**Kết quả Gate 3:** `[x] GO`  
**Ghi chú:** Script `gate3_ml_check.py`. Pilot 34 windows, 5-fold CV. F1=0.944 trên pilot. Tất cả VM dùng OUI `00:0c:29` — finding quan trọng: OUI filtering fail khi attacker cùng hypervisor với VM hợp lệ → multi-feature approach được justify mạnh hơn.

---

> **Pivot Plan Gate 3:** Nếu fail → thử đổi window size. Nếu chỉ F6 đủ → thêm fake-OUI scenario vào design (thực ra làm paper mạnh hơn). Nếu F1 < 0.5 sau mọi tuning → pivot sang hướng đơn giản hơn: ARP-specific features + SHAP trên dataset công khai, không cần VM traffic.

---

## Tổng kết Pilot Study

| Gate | Kết quả | Ngày hoàn thành |
|---|---|---|
| Gate 1: ARP dataset feasibility | `[x] GO` (CICIoT2023) | 2026-05-17 |
| Gate 2: Testbed capture | `[x] GO` | 2026-05-17 |
| Gate 3: ML signal | `[x] GO` | 2026-05-17 |

### Quyết định cuối

- [x] **Cả 3 GO** → **Tiến hành full study theo Experiment Protocol.**
- [ ] ~~Gate 1 NO-GO~~ — không áp dụng
- [ ] ~~Gate 3 NO-GO~~ — không áp dụng

---

### Tóm tắt kết quả Pilot Study

| Hạng mục | Kết quả |
|---|---|
| Dataset E2 | CICIoT2023 MITM-ArpSpoofing.pcap (48,946 ARP, 76 MACs) |
| Testbed | VMware Workstation Pro 17.0.0, Host-Only VMnet1, subnet 192.168.3.0/24 |
| VMs | Victim `00:0C:29:21:AF:07`, Guest `00:0C:29:90:95:30`, Attacker `00:0C:29:A6:71:5E` |
| Signal ML | F1 macro = **0.944** (pilot, 34 windows, 5-fold CV) |
| OUI-only vs Full | **0.148 vs 1.000** — multi-feature justified (+0.852) |
| Finding bổ sung | Tất cả VM cùng OUI `00:0c:29` → F6 là constant, không phân biệt attacker vs legitimate VM trên cùng hypervisor → multi-feature approach là bắt buộc |

**Bước tiếp theo:** Full study — capture đầy đủ 9 scenarios (S1–S9), train final model, chạy E1/E2/E3 evaluation.

---

## Notes khi làm pilot

- Lưu **tất cả** pcap file, kể cả pilot — có thể dùng lại trong paper
- Document mọi thứ: version tool, IP của VM, thời gian capture — cần cho Reproducibility section
- Nếu gặp vấn đề kỹ thuật (VirtualBox, tshark) → đây là vấn đề setup, không phải vấn đề research, có thể fix
