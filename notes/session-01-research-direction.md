# Session 01 — Research Direction & Experiment Protocol

**Date:** 2026-05-16  
**Status:** Pilot study chưa bắt đầu — xem Checklist bên dưới

---

## 1. Vấn đề nghiên cứu

**ARP Spoofing** là tấn công Layer-2 cho phép MITM. Câu hỏi: dùng ML để detect tốt hơn rule-based (DAI) không?

### Điểm yếu của existing work (gap thực sự)

Sau khi phân tích landscape 2023–2025:

- **Direction B đơn thuần (ARP-specific features) không còn đủ mới.** Đã có ít nhất 5 bài 2023–2025 làm điều này (IEEE 2025 Behavioral Analysis, Springer 2024, ARP-PROBE 2023, arXiv 2507.21087).
- **Gap còn mở:** Các model hiện tại không phân biệt được **VM guest traffic (VMware Host-Only, VMnet1)** với ARP spoofing → false positive rate cao trên môi trường có VM. Bài Hindawi 2022 xác nhận gap này nhưng giải pháp là rule-based, chưa có ML approach.

---

## 2. Hướng đi được chọn

**"VM-aware ARP Spoofing Detection using ML"**

> Thiết kế feature set ARP-specific có khả năng phân biệt VM guest traffic hợp lệ với ARP spoofing, train ML classifier, so sánh FPR với baseline trên môi trường có VM.

### Core claim của paper

> Existing ML-based ARP detectors generate high false positives when VM guests operate in a Host-Only network (VMware VMnet1). We propose an ARP-specific feature set that captures protocol-level behavioral differences between legitimate VM traffic and spoofing attacks, reducing FPR_VM while maintaining detection accuracy.

---

## 3. Dataset Strategy — Hybrid Approach

**Vấn đề với dataset thuần nhân tạo:** reviewer sẽ challenge generalizability. Cross-dataset accuracy drop từ 99% xuống near-chance đã được chứng minh trong literature.

**Chiến lược Hybrid:**

| Nguồn | Vai trò | Lý do |
|---|---|---|
| IoTID20 (pcap) | Supplementary attack traffic | Community-accepted, có raw pcap |
| CICIoMT2024 (pcap) | Backup nếu IoTID20 không đủ | Có ARP spoofing category |
| Testbed tự xây | **Primary dataset** | VM traffic không tồn tại trong public dataset nào |

**Quan trọng:** IoTID20/CICIoMT2024 chỉ dùng làm **cross-environment validation**, KHÔNG phải training data chính. Testbed là nguồn train chính.

---

## 4. Các Rủi ro đã xác định

| # | Risk | Mức độ | Giải pháp |
|---|---|---|---|
| R1 | IoTID20 ARP traffic quá ít / kém diversity | Trung bình | Gate 1 feasibility check trước |
| R2 | Domain shift: IoT traffic ≠ LAN traffic | Cao | Testbed = primary, public = test-only |
| R3 | Data leakage do random packet split | Cao | Scenario-based split, nhiều attack tools |
| R4 | Feature instability (absolute rate, byte count) | Trung bình | Chỉ dùng ratio/binary features |
| R5 | Class imbalance: VM traffic quá ít | Cao | SMOTE + per-class FPR evaluation |

---

## 5. Feature Set (10 features, tất cả stable)

Unit of analysis: behavior của một **MAC address trong cửa sổ T=30 giây**.

| # | Feature | Mô tả | Loại |
|---|---|---|---|
| F1 | Reply/Request ratio | `n_reply / (n_request + 1)` | Ratio |
| F2 | Unsolicited reply rate | `n_unsolicited / n_reply` | Ratio |
| F3 | Gratuitous ARP rate | `n_gratuitous / window_size` (normalized) | Ratio |
| F4 | MAC-IP binding changes | Số lần IP thay đổi trong window | Count (nhỏ) |
| F5 | Target IP diversity | `n_unique_dst_ip / n_reply` | Ratio |
| F6 | OUI is known VM vendor | VMware/VBox/QEMU OUI | Binary |
| F7 | Sender IP stability | IP không đổi trong window | Binary |
| F8 | Reply-to-Request pairing | `n_paired / n_reply` | Ratio |
| F9 | ARP burst at window start | `n_arp_first_5s / n_arp_total` | Ratio |
| F10 | One MAC per IP | Không có MAC conflict | Binary |

**Loại bỏ:** packet_rate (abs), byte_count, flow_duration, inter-packet interval (abs).

---

## 6. Testbed Topology

```
VMware Workstation Pro 17.0.0 — Host-Only Network (VMnet1, isolated)
Subnet: 192.168.3.0/24  |  Gateway: 192.168.3.1 (Windows host VMnet1, MAC 00:50:56:C0:00:01)

├── VM-Attacker (Kali Linux Rolling)   192.168.3.102  MAC 00:0C:29:A6:71:5E
│     → arpspoof, ettercap, bettercap, Scapy
├── VM-Victim   (Ubuntu 22.04 Server)  192.168.3.100  MAC 00:0C:29:21:AF:07
│     → capture point (tshark), traffic bình thường
└── VM-Guest    (Ubuntu 22.04 Server)  192.168.3.101  MAC 00:0C:29:90:95:30
      → VM hợp lệ ← phần mới (legitimate VM traffic class)

Capture: tshark trên VM-Victim (promiscuous mode)
Isolated — không có background traffic từ thiết bị thật (home LAN)
Tất cả VM OUI = 00:0C:29 (VMware) → F6 alone không phân biệt được ATTACK vs NORMAL_VM
```

### 9 Scenarios (split theo session, không random)

| ID | Loại | Tool | Label | Split |
|---|---|---|---|---|
| S1 | Attack | arpspoof | ATTACK | Train |
| S2 | Attack | ettercap | ATTACK | Train |
| S3 | Attack | bettercap | ATTACK | **Test only** |
| S4 | Attack | Scapy custom | ATTACK | **Test only** |
| S5 | Normal | Browse, ping | NORMAL | Train |
| S6 | Normal | Multi-host, DHCP | NORMAL | Train |
| S7 | VM Guest | VM bật, idle | NORMAL_VM | Train |
| S8 | VM Guest | VM restart nhiều lần | NORMAL_VM | **Test only** |
| S9 | Mixed | S6 + S7 cùng lúc | Mixed | **Test only** |

---

## 7. Evaluation Protocol

**Primary metric:** FPR_NORMAL_VM (FP rate riêng cho VM traffic class)

**Ba evaluation scenarios:**

- **E1 (main result):** Train S1+S2+S5+S6+S7 → Test S3+S4+S8+S9
- **E2 (cross-environment):** Train testbed → Test IoTID20 pcap (re-extracted)
- **E3 (ablation):** Bỏ từng feature, đo impact lên FPR_VM và F1

**Baseline cần beat:**

| Baseline | Mô tả |
|---|---|
| B1 | RF trên CICFlowMeter generic features |
| B2 | Rule-based MAC-IP binding check only |
| B3 | RF trên F1–F10 nhưng không có SMOTE (ablation) |

---

## 8. Paper Narrative

> "Existing ML detectors treat VM bridged traffic as potential attack, causing operational false positives. We engineer 10 ARP protocol-level features, apply scenario-based training to avoid leakage, handle VM class imbalance with SMOTE, and demonstrate FPR_VM reduction from ~0.4 (baseline) to ~0.07 (proposed) while maintaining F1 > 0.93 on attack detection."

---

## Tài liệu tham khảo quan trọng cần tìm full text

- [ ] IEEE 2025: "ML-Based Detection of ARP Spoofing Using Behavioral Analysis" (doc: 11030930)
- [ ] Hindawi 2022: "ASD: ARP Spoofing Detector" — bài xác nhận VM FP gap
- [ ] Springer 2024 (KAIS): "ARP spoofing detection using ML classifiers: experimental study"
- [ ] ARP-PROBE 2023 (ScienceDirect) — XAI approach cho IoT
- [ ] arXiv 2507.21087 — Multi-layered ML IoT (most recent overlap)
- [ ] ACM 2021: "On Generating Network Traffic Datasets with Synthetic Attacks" — cite để justify hybrid approach
- [ ] ScienceDirect 2023: Pattern leakage in ML-based IDS — cite để justify scenario split
