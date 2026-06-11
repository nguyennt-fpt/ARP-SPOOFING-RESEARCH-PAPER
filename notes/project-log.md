# Project Log — AI-based ARP Spoofing Detection

Bản ghi chép hợp nhất của dự án, theo thứ tự thời gian. Gộp từ các file cũ:
`session-01-research-direction.md`, `pilot-study-checklist.md`, `migration-plan-vmware.md`,
`dataset-improvement-plan.md`, `session-03-eval-results.md`, `improvement-plan-2026-06-10.md`
(đã xóa sau khi gộp, 2026-06-10). Kế hoạch viết bài chi tiết vẫn ở `session-02-paper-plan.md`.

---

## 2026-05-16 — Hướng nghiên cứu (Session 01)

**Vấn đề:** ARP Spoofing là tấn công Layer-2 cho phép MITM. ML detect tốt hơn rule-based (DAI) không?

**Gap được chọn:** ARP-specific features đơn thuần không còn mới (≥5 bài 2023–2025). Gap còn mở:
các model hiện tại không phân biệt được **VM guest traffic** với ARP spoofing → FPR cao trong môi
trường có VM. Hindawi/Jeong 2022 xác nhận gap nhưng chỉ giải quyết bằng rule-based.

**Hướng đi:** "VM-aware ARP Spoofing Detection using ML" — 3 lớp NORMAL / NORMAL_VM / ATTACK.

**Rủi ro đã xác định:**

| # | Risk | Mức độ | Giải pháp |
|---|---|---|---|
| R1 | Public dataset ARP quá ít | Trung bình | Gate 1 feasibility check |
| R2 | Domain shift IoT ≠ LAN | Cao | Testbed = primary |
| R3 | Data leakage do random split | Cao | Scenario-based split, nhiều attack tools |
| R4 | Feature instability | Trung bình | Chỉ dùng ratio/binary features |
| R5 | Class imbalance VM | Cao | SMOTE + per-class FPR |

**Feature set F1–F10** (unit: per-MAC, cửa sổ T=30s; loại bỏ packet_rate, byte_count,
flow_duration, inter-packet interval vì không stable):

| # | Feature | Mô tả | Loại |
|---|---|---|---|
| F1 | Reply/Request ratio | `n_reply / (n_request + 1)` | Ratio |
| F2 | Unsolicited reply rate | `n_unsolicited / n_reply` | Ratio |
| F3 | Gratuitous ARP rate | `n_gratuitous / n` | Ratio |
| F4 | MAC-IP binding changes | Số lần IP đổi trong window | Count |
| F5 | Target IP diversity | `n_unique_dst_ip / n_reply` | Ratio |
| F6 | OUI is known VM vendor | VMware/VBox/QEMU OUI | Binary |
| F7 | Sender IP stability | IP không đổi trong window | Binary |
| F8 | Reply-to-Request pairing | `n_paired / n_reply` | Ratio |
| F9 | ARP burst at window start | `n_arp_first_5s / n_arp_total` | Ratio |
| F10 | One MAC per IP | Không có MAC conflict | Binary |

---

## 2026-05-17 — Pilot Study: 3 Gates đều GO

| Gate | Nội dung | Kết quả |
|---|---|---|
| Gate 1 | Public dataset có đủ ARP? | **GO** — CICIoT2023 MITM-ArpSpoofing.pcap: 48,946 ARP, 76 MACs (IoTID20: 1,069 ARP NO-GO; Kitsune: 1,717 NO-GO; PMC 2022 Docker: 784 NO-GO) |
| Gate 2 | Testbed capture đúng? | **GO** — capture đủ 3 lớp, NORMAL=13 / VM=11 / ATTACK=10 windows |
| Gate 3 | Có ML signal? | **GO** — 5-fold CV F1 macro = 0.944 (34 windows); F6-only = 0.148 vs Full = 1.000 (Δ +0.852) |

**Finding quan trọng:** cả 3 VM cùng OUI `00:0c:29` (VMware) → F6 là hằng số, không phân biệt
attacker vs legitimate VM cùng hypervisor → multi-feature approach là bắt buộc.

Ghi chú: CICIoT2023 ban đầu định dùng cho cross-domain test, sau đã bỏ (xem 2026-05-30).
Pcap còn lưu ở `data/cic_iot_dataset2023/`.

---

## 2026-05-25 — Migration VirtualBox → VMware Workstation Pro

**Lý do:** VirtualBox Host-Only lỗi driver trên Windows 11; VMware VMnet1 cài tự động.

**Thay đổi chính:** Bridged (192.168.2.x, có nhiễu LAN thật) → **Host-Only VMnet1
(192.168.3.0/24, isolated)**. OUI VM: `08:00:27` → `00:0c:29`. Gateway thật = Windows host
192.168.3.1 (MAC `00:50:56:C0:00:01`). `VM_OUIS` trong script đã bao gồm sẵn cả hai.

**Testbed specs (final, dùng cho §IV reproducibility):**

| Component | Detail |
|---|---|
| Hypervisor | VMware Workstation Pro 17.0.0, Host-Only VMnet1, subnet 192.168.3.0/24 |
| Gateway | 192.168.3.1 — Windows host VMnet1, MAC `00:50:56:C0:00:01` (NORMAL) |
| VM-Victim | Ubuntu 22.04 Server, 192.168.3.100, MAC `00:0C:29:21:AF:07` (NORMAL, capture point) |
| VM-Guest | Ubuntu 22.04 Server, 192.168.3.101, MAC `00:0C:29:90:95:30` (NORMAL_VM) |
| VM-Attacker | Kali Linux Rolling, 192.168.3.102, MAC `00:0C:29:A6:71:5E` (ATTACK) |
| VM-Host2 | Ubuntu 22.04 Server, 192.168.3.103, MAC `00:0C:29:83:E5:19` (NORMAL thứ 3) |
| S4 fake OUI | MAC `00:14:22:01:23:45` (Dell OUI, Scapy) — F6=0 |
| RAM/VM, NIC | 2048 MB, VMware E1000 |
| Tools | tshark 3.6.2 (promiscuous, trên VM-Victim), dsniff 2.4b1 (arpspoof), bettercap, Scapy |
| Window | T=30s, step=10s (overlap 2/3), min 3 packets/window |

Pilot được re-capture và re-validate trên VMware: F1 macro = 0.944, F6-only = 0.148 ✅.

---

## 2026-05-27 — Cải thiện dataset (Mức 1 + 2)

**Vấn đề:** dataset gốc chỉ có 3 MACs (1 MAC/lớp) → reviewer sẽ hỏi "model học feature hay
memorize MAC identity?"

**Đã làm:** (1) thay arping loop bằng real traffic script cho VM-Victim; (2) thêm Windows host
làm NORMAL MAC thứ 2; (3) thêm S10 low-and-slow adversarial (~8 pkt/min, real OUI, test-only);
(4) `config/testbed.json` làm single source of truth cho MAC roles (extractor tự đọc);
(5) thêm VM-Host2 (NORMAL thứ 3, traffic profile riêng). **Skip VM-Guest2** (NORMAL_VM thứ 2) —
impact thấp, đưa vào future work.

⚠ **Lỗ hổng thực thi (phát hiện 2026-06-10):** VM-Host2 theo kế hoạch chạy trong S1 và S9,
nhưng dữ liệu thực tế chỉ có trong S1 → test NORMAL gần như chỉ còn 1 MAC (gateway, 274/277 windows).

**Cấu trúc capture scripts:** xem `scripts/capture/README_capture_protocol.md` (tshark_capture,
vm_victim_normal_traffic, vm_host2_traffic, windows_host_traffic.ps1, vm_guest_lifecycle,
vm_attacker_s3_bettercap / s4_scapy / s5 / s6 / s10_lowslow).

---

## 2026-05-30 — Full Study E1/E2 (Session 03)

> ⚠ **CẢNH BÁO (2026-06-10):** Các con số dưới đây tái lập được nhưng review toàn dự án phát hiện
> 4 lỗi nghiêm trọng (xem mục 2026-06-10 bên dưới). KHÔNG viết §V từ các số này — chờ chạy lại
> sau khi sửa bug F3.

**Dataset:** 1760 windows. Train S1+S2+S5+S6+S7 = 931 (NORMAL=526, ATTACK=234, NORMAL_VM=171).
Test S3+S4+S8+S9+S10 = 829 (ATTACK=432, NORMAL=277, NORMAL_VM=120).

**E1 Results:**

| Model | FPR_VM↓ | F1_ATTACK | F1_NORMAL_VM | Macro-F1 | Accuracy |
|---|---|---|---|---|---|
| Proposed: RF core-4 (F1/F3/F4/F9) | 0.008 | 0.785 | 0.996 | 0.810 | 0.771 |
| B_full: RF all 10 (+ SMOTE) | 0.008 | 0.713 | 0.971 | 0.705 | 0.672 |
| B2: Rule-based (F4 threshold) | 1.000 | 0.440 | 0.000 | 0.334 | 0.481 |
| B3: RF all 10 (no SMOTE) | 0.008 | 0.712 | 0.971 | 0.705 | 0.671 |

**FPR_VM theo test scenario (Proposed):** S3=1.000 (n_VM=1 — quá nhỏ), S4=nan (0 VM windows),
S8=0.000 (42 VM windows), S9=0.000 (77 VM windows), S10=nan (0 VM windows).

**E2 Ablation (leave-one-out từ baseline all-10, FPR_VM=0.008 / Macro-F1=0.705):**
ΔFPR_VM = 0.000 cho mọi feature. ΔMacro-F1: F1 −0.003, F2 0.000, F3 −0.001, F4 −0.006,
F5 **+0.012** (hurt), F6 −0.001, F7 −0.011, F8 **+0.010** (hurt), F9 −0.001, F10 −0.010.

**Các quyết định:**
1. Proposed = 4 features F1/F3/F4/F9 (model 4-feature thắng model 10-feature trên test →
   ⚠ review 2026-06-10: đây là test-set-driven selection, phải làm lại bằng CV trên train).
2. Cross-domain test bỏ hẳn — không có public dataset phù hợp scope VM/hypervisor LAN;
   OUI-independence chứng minh qua ablation F6. Xử lý trong §VI Limitations.
3. SMOTE tác động không đáng kể (0.810 có vs ~0.827 không, trên 4-feature) — không claim
   là contribution; giữ B3 làm bằng chứng.

---

## 2026-06-10 — Review toàn dự án: 4 lỗi blocking

Số liệu session-03 tái lập chính xác, nhưng phân tích chi tiết phát hiện
(chi tiết đầy đủ trong memory `eval-critical-flaws`):

1. **Bug F3:** `full_study_extract.py` chỉ đếm GARP khi `op==2` (reply), nhưng testbed phát
   GARP **request** (op=1, psrc==pdst): S2 có 90, S8 có 64, GARP reply = 0. → F3 = 0.0 trên
   toàn bộ 1760 windows. Model "core-4" thực chất chỉ 3 features; hiện tượng động lực của
   paper (VM GARP burst) mô hình không nhìn thấy.
2. **S10 thất bại hoàn toàn, không được ghi nhận:** recall tấn công S10 = 0/87 = **0.000**
   (S3/S4/S9 đều 1.000); đồng thời 102/176 (58%) cửa sổ NORMAL của gateway trong S10 bị gắn
   nhãn ATTACK → tỷ lệ báo động giả NORMAL→ATTACK toàn test = 37%. F1_ATTACK=0.785 là số
   tổng hợp che giấu điều này. Cơ chế: S10 attacker F1≈3.0/F4=0 (vs train attack F1≈22/F4≈13)
   → rơi vào vùng NORMAL; cuộc tấn công làm nhiễm cửa sổ của gateway (F1≈12, F10=0).
3. **B2 là strawman:** cả 120 VM windows đi vào NORMAL (không phải ATTACK) → 0 báo động giả
   vận hành. Tuyên bố "rule-based phân loại nhầm toàn bộ VM thành attack" sai thực tế.
   Chỉ số "FPR_VM" thực chất là **VM miss rate** (1 − recall_VM).
4. **Chọn model trên tập test:** core-4 được thăng làm "Proposed" sau khi thấy nó thắng trên
   test. Ablation cũng không ủng hộ core-4 (F7/F10 giúp nhiều hơn F1/F3/F9; F5/F8 gây hại).

**Điểm yếu thứ cấp:** test NORMAL ≈ 1 MAC (gateway 274/277); FPR_VM=0.008 = 1 lỗi/120 cửa sổ
chồng lấp từ 1 VM instance duy nhất (lỗi duy nhất = cửa sổ VM đơn độc của S3); gán nhãn theo
MAC role đánh đồng "nạn nhân đang bị tấn công" với NORMAL; CLAUDE.md ghi 9 papers nhưng có 14;
tên "E2" dùng lẫn lộn (cross-domain vs ablation).

**Điểm vững:** scenario-based split đúng; pipeline config-driven tái lập hoàn toàn;
gap nghiên cứu vẫn khả thi và chưa ai chiếm.

---

## KẾ HOẠCH CẢI THIỆN (active — sửa đổi 2026-06-11)

**Nguyên tắc:** Dừng viết paper đến khi xong Phase 1–3. Mapping lỗi → phase: F3→P1,
S10/B2→P2+P2.5, model selection→P3, data gaps→P4.

**Sửa đổi 2026-06-11:** tích hợp 6 fix sau review kế hoạch + thêm Phase 2.5 (S10 hybrid)
dựa trên kết quả đã kiểm chứng bằng dữ liệu (xem "Kết quả điều tra S10" bên dưới).

### Phase 0 — Snapshot + recapture (DECISION: Option A, scope tối đa — 2026-06-11)
- [x] Copy `data/full_study/features.csv` → `features_pre_f3fix.csv` (file bị gitignore)
- [x] Sửa bug F3 trong full_study_extract.py (đếm GARP op=1 + op=2)
- [ ] **Recapture (testbed còn sống — làm TRƯỚC mọi đánh giá):**
      - Tạo **VM-Guest2** (192.168.3.104, NORMAL_VM) — chỉ đưa vào TEST (S8, S9), KHÔNG train →
        test tổng quát hóa sang VM instance chưa từng thấy (đòn mạnh nhất chống "n=1 VM").
      - S9: 5 máy đồng thời (Victim+Host2+Guest+Guest2+Attacker) — vá test-NORMAL-1-MAC + 2 VM instance
      - S8: thêm VM-Guest2 (2 VM instance trong restart test)
      - S3: VM-Guest hoạt động (>1 VM window)
      - S10: capture lại — kiểm tra gateway 740 unsolicited replies là artifact hay thật
      - Ghi đè 4 pcap (s3/s8/s9/s10) vào data/full_study/; cập nhật config khi có MAC VM-Guest2

### Phase 1 — Sửa F3, chạy lại toàn bộ (~15 phút)
- [ ] `full_study_extract.py` (~dòng 100): GARP = `psrc == pdst` cho CẢ op=1 lẫn op=2
- [ ] Re-extract → verify: S2/S8 VM windows có F3 > 0 (chuẩn đối chiếu: 90 + 64 GARP requests)
- [ ] Re-run eval → ghi số mới vào log này

### Phase 2 — Chỉ số trung thực + baseline thật (~1–2 giờ)
- [ ] Tách chỉ số: **VM miss rate** (= "FPR_VM" cũ, đổi tên) và **VM→ATTACK rate** (báo động giả thật)
- [ ] Bảng per-scenario attack recall + ATTACK precision + NORMAL→ATTACK false-alarm rate
- [ ] **B2 redesign — neo vào công cụ có thật (FIX #4):** luật kiểu **arpwatch / DAI** =
      "một IP bị ≥2 MAC claim, hoặc binding (IP→MAC) đổi so với lần thấy trước → ATTACK".
      θ (nếu cần) chỉ chỉnh trên TRAIN, ghi rõ nguồn gốc luật trong log. Không chỉnh để "thua đẹp".
- [ ] **B4 (premise test):** RF 2-class train KHÔNG có VM data (S1+S5+S6) → đo VM windows rơi vào đâu
- [ ] Wilson 95% CI; 5 seeds (mean ± std); nêu effective sample size (overlap 2/3)
- [ ] Robustness: 1 lần chạy `--step 30` (không chồng lấp)
- [ ] **GATE QUYẾT ĐỊNH sau Phase 2 (FIX #1 — chống sụp tiền đề):**
      - Nếu **B4 cho VM→ATTACK ≥ ~30%** → tiền đề "ML detector hiện có báo động nhầm VM" đứng vững,
        đi tiếp như kế hoạch.
      - Nếu **B4 cho VM→ATTACK < ~5%** (VM trông giống NORMAL hơn ATTACK) → tiền đề KHÔNG đứng trong
        testbed này. PIVOT: thu hẹp claim còn "rule-based / binding-check detectors báo động nhầm VM"
        (B2 vẫn chứng minh được), và dời trọng tâm đóng góp sang **hybrid behavioral+conflict** (Phase 2.5).
      - Ghi quyết định + số đo B4 vào log trước khi sang Phase 3.

### Phase 2.5 — Cải thiện S10 bằng hybrid detector (~1–2 giờ) ⭐ MỚI
Mục tiêu: biến S10 từ "detection floor 0.00" thành kết quả đã giải (đã kiểm chứng bằng dữ liệu).
- [ ] Thêm **bộ phát hiện xung đột binding ở mức network** (stateless, per-window):
      flag cửa sổ nếu ≥2 MAC cùng claim 1 IP. Đo lại: kỳ vọng S10≈1.00, clean S1/S2/S7≈0.00.
- [ ] **Hybrid = behavioral RF OR conflict alarm** (OR ở mức cửa sổ). Báo cáo recall từng kịch bản
      của: (a) RF đơn lẻ, (b) conflict đơn lẻ, (c) hybrid. Kỳ vọng hybrid phủ S3/S4/S9/S10.
- [ ] Ghi rõ **caveat trung thực**: conflict alarm là cảnh báo mức cửa sổ ("có xung đột trên IP X"),
      KHÔNG quy kết MAC nào là thủ phạm (cần binding anchor); và cần cả hai bên đều phát ARP trong
      cửa sổ (đúng với S10 vì gateway ồn ào; sai với S4 → đó là lý do cần RF cho S4).
- [ ] (Tùy chọn, có điều kiện) **Anchored binding-novelty:** nếu giả định có clean-bootstrap,
      feature "late claimant of an existing IP" quy kết đúng attacker (bằng chứng S9=0.99).
      Trình bày như assumption có điều kiện, KHÔNG phải claim phổ quát.

### Phase 3 — Feature selection hợp lệ (~1 giờ)
- [ ] Leave-one-scenario-out CV chỉ trên train (folds = S1/S2/S5/S6/S7)
- [ ] **Sửa fold thoái hóa (FIX #2):** các fold gần như đơn-lớp (S1=NORMAL, S5/S6=ATTACK, S7=VM) →
      KHÔNG trung bình Macro-F1 per-fold. Thay bằng: **pool predictions** qua cả 5 folds rồi tính
      metric MỘT lần. Giới hạn kích thước tập con 3–6 features. Dùng **quy tắc 1-SE** ưu tiên tập
      nhỏ hơn thay vì argmax tuyệt đối (tránh thắng do may rủi trên 1023 so sánh).
- [ ] Tập con CV chọn = "Proposed" (kể cả khi khác F1/F3/F4/F9); chạy E1 một lần với nó
- [ ] Lưu log selection cho §III-C

### Phase 4 — Lỗ hổng dữ liệu — CẦN QUYẾT ĐỊNH (làm ở Phase 0 nếu chọn A)
- **Option A** (recapture ~nửa ngày, cần testbed): S9 lại với VM-Host2; kéo dài S3 (>1 VM window);
  S10 lại với gateway traffic thực tế (gateway hiện phát 740 unsolicited replies — bất thường, là
  nguồn của 58% báo động giả); tùy chọn VM-Guest2.
  ⚠ Phải làm TRƯỚC Phase 1 (đổi tập test → chạy lại mọi thứ).
- **Option B** (0 effort, mặc định): scope claims trung thực — NORMAL diversity chỉ trong train,
  S3 n=1 ghi rõ, single-VM + single-instance limitation vào §VI.
- **FIX #5 (sức mạnh thống kê):** Wilson CI chỉ làm sự mỏng *hiện ra*, không sửa được bằng code.
  Chỉ Option A mới thực sự thêm mẫu. Nếu Option B: nêu rõ effective sample size trong §VI, không
  báo cáo 3 chữ số thập phân giả-chính-xác.

### Phase 5 — Sửa narrative + cổng kiểm tra cuối → viết
- [ ] Xóa claim "rule-based misclassifies all VM as attack" → thay bằng số đo B2(mới)/B4
- [ ] S10: trình bày như **giải được bằng hybrid** (không còn là "floor"), kèm caveat attribution
- [ ] Cập nhật CLAUDE.md (số mới, 14 papers, thống nhất "E2" = ablation)
- [ ] **CỔNG KIỂM TRA CUỐI (FIX #6):** checklist đối chiếu TỪNG claim trong abstract/intro/results
      ↔ một số đo cụ thể trong log. Không claim nào được vượt quá số đo. (Chính loại kiểm tra này
      đã phát hiện 4 lỗi blocking lần review 2026-06-10.)
- [ ] Viết: §III → §IV → §V → §II → §I → §VI/§VII → `/ars-outline`

### Không thay đổi
Scenario-based split; công thức 3 lớp; window 30s/10s (step=30 chỉ là robustness check);
per-MAC aggregation cho behavioral model.

---

## Kết quả điều tra S10 (2026-06-11 — đã kiểm chứng trên pcap hiện có)

Chi tiết đầy đủ trong memory `s10-detection-findings`. Tóm tắt để khỏi thử lại các hướng đã hỏng:

**Nguyên nhân gốc:** attacker low-and-slow phát 5 replies/phút; gateway hợp lệ phát 25/phút →
attacker *yên ắng hơn* host hợp lệ. Ở mọi window size (30/60/120/300s) F1_attacker < F1_gateway,
F4=0 cho cả hai.

**Đã loại (negative results — đừng thử lại):**
- Cửa sổ dài hơn (60/120/300s): không tách được — gateway luôn "attack-like" hơn attacker.
- Thêm F2/F8 hay bất kỳ tổ hợp feature đơn-cửa-sổ nào: S10 vẫn 0.00, làm sập S3 (1.00→0.31),
  báo động giả tăng gần gấp đôi.
- Binding-novelty "first-claimant = hợp lệ": NGƯỢC DẤU ở S5/S6/S10 (attack chạy trước capture →
  attacker thành "chủ đầu tiên"). Chỉ đúng ở S9 (normal chạy trước, novelty=0.99).

**ĐÃ HOẠT ĐỘNG — conflict detector mức network (≥2 MAC claim 1 IP/cửa sổ):**

| Kịch bản | Conflict recall | Ghi chú |
|---|---|---|
| S10 | **1.00** (176/176) | ← chính xác kịch bản RF bỏ lọt 0.00 |
| S3 | 0.91 | |
| S9 | 0.62 | |
| S4 | 0.00 | attacker fake OUI, không host nào khác claim IP đó → không thành cặp |
| S1/S2/S7 (clean) | 0.00 | không báo động giả |

→ Bổ trợ hoàn hảo với RF (RF mạnh ở S3/S4/S9, conflict mạnh ở S10). Hybrid OR phủ cả 4.

---

## 2026-06-11 (chiều) — Recapture + pipeline v2: TIỀN ĐỀ GỐC BỊ BÁC BỎ

Đã recapture S3/S8/S9/S10 (thêm VM-Guest2 test-only), sửa bug F3, re-extract (2515 windows),
chạy `scripts/full_study_eval_v2.py` (CV feature selection + metrics trung thực + B2 mới + B4 +
conflict/hybrid). **Số dưới đây thay thế toàn bộ số 2026-05-30.**

**Validation đã đạt:** F3 giờ ≠0 (56/2515; S8 VM mean 0.272, S2 VM mean 0.195; VM idle vẫn =0);
VM-Guest2 = 164 windows NORMAL_VM chỉ ở test (S8,S9); test NORMAL = 3 MAC (Gateway 449, Victim 192,
Host2 55).

**B4 — premise test (RF 2-class, KHÔNG có VM data, train S1+S5+S6):**
  → **455/455 VM windows → NORMAL, 0 → ATTACK** (attack recall 0.73).
  ⇒ ML detector KHÔNG báo động nhầm trên VM — VM trông như NORMAL, không như ATTACK.
  ⇒ Gate Phase 2 (B4<5%) → **PIVOT bắt buộc.** Tiền đề "ML nhầm VM thành attack" SAI.

**Phase 3 — CV train-only chọn `f2+f8+f10`** (khác core-4 cũ → core-4 cũ là test-set-selected):
  CV-train Macro-F1=0.962 NHƯNG test Macro-F1=0.636, F1_ATTACK=0.470.
  Per-scenario attack recall: S4=1.00, S3=0.33, S9=0.26, S10=0.00.
  ⇒ RF KHÔNG tổng quát hóa qua công cụ tấn công. Số 0.785 cũ là rò rỉ test-set.

**Phase 2 metrics (Proposed=f2+f8+f10, 5 seeds):** VM miss=0.367, VM→ATTACK=0.097,
  NORMAL→ATTACK FA=0.251, ATTACK precision=0.477. (3-class behavioral RF yếu toàn diện.)

**B2 (DAI-style: conflict OR binding-change → ATTACK):** Macro-F1=0.371, **VM→ATTACK=0.248**
  (rule-based THẬT SỰ báo động nhầm 24.8% VM — premise chỉ đúng cho rule-based).
  Attack recall: S3=1.00, S9=1.00, S10=1.00, S4=0.00.

**Phase 2.5 — Conflict detector (false-alarm tính lại đúng):**
  False-alarm = **0.000** trên MỌI kịch bản không attacker (S1/S2/S7/S8). Bắt S3=0.97, S9=1.00,
  S10=1.00; trượt S4 (fake OUI) + S5/S6. Hybrid RF∨conflict phủ cả 4 kịch bản test ở mức window.
  (82.6% trong lần chạy đầu là lỗi chỉ số — gộp cửa sổ benign nằm trong lúc S3/S9 đang bị tấn công.)

**THESIS GỐC ("3-class VM-aware behavioral RF giảm VM false positives") ĐÃ CHẾT:**
  - ML không báo động nhầm VM (B4) → không có vấn đề để giải.
  - Behavioral RF không tổng quát qua tool (0.470) → đóng góp behavioral yếu.
  - 3-class làm VM tệ hơn (miss 0.367) so với 2-class (VM→NORMAL sạch).

**3 phát hiện trung thực còn lại (ứng viên cho paper pivot):**
  A. Methodological: kết quả ML-ARP trước bị thổi phồng do test-set selection + train 1 tool;
     đúng protocol → behavioral RF chỉ đạt F1_ATTACK=0.470, fail cross-tool.
  B. VM KHÔNG phải nguồn false-alarm của ML (bác giả định phổ biến); CHỈ là nguồn false-alarm
     của rule-based/DAI (B2: 24.8%).
  C. Binding-conflict check mức network: 0.000 false-alarm trên benign (gồm cả VM lifecycle),
     bắt conflict-based attacks (S3/S9/S10); bổ trợ RF cho fake-OUI (S4).

**Chờ quyết định hướng pivot (xem AskUserQuestion 2026-06-11).**

---

## 2026-06-11 (tối, muộn) — G1+G2+G3: khóa số validity cho §V (đã chạy)

Sau review kế hoạch (outline-v3), chạy 3 thí nghiệm validity còn thiếu. Script:
`loto_cross_tool.py` (giờ đa seed + Wilson CI + baseline G3 + nhận `--csv`). Tất cả trên dữ liệu
hiện có, không recapture. **Cả 3 củng cố thesis.**

**G3 — Random-split baseline (chứng minh leakage tự thân, cho §V.1):**
RF acc **0.999±0.002** / F1_atk 0.998; KNN acc 0.998 / F1_atk 0.997 (step=10).
→ Cùng dữ liệu: random split ≈1.00 vs LOTO sụp 0.012 (lowslow). "Reproduce-then-break" không cần vay
Sumanasekara; mạnh hơn 0.94 vì overlap 2/3 làm leakage tệ hơn.

**G1 — LOTO đa seed (5) + Wilson CI:** std ≤0.009 → kết quả CỰC ổn định, loại bỏ lo "fluke 1-seed".
arpspoof 0.499±0.002 CI[0.44,0.56]; bettercap 0.993±0.009 CI[0.94,1.00]; scapy 1.000±0.000
CI[0.97,1.00]; **mixed 0.025±0.000 CI[0.01,0.07]; lowslow 0.012±0.000 CI[0.00,0.06]**; FA=0.000.

**G2 — Robustness step=30 (846 windows KHÔNG chồng lấp; n_eff≈282):** kết luận y nguyên —
arpspoof 0.500, bettercap 0.989, scapy 0.975, **mixed 0.025, lowslow 0.034**; inversion giữ
(f2 0.94 vs 0.006; f8 0.66 vs 0.012). G3 step=30 = RF 0.996/KNN 0.991 (tụt nhẹ = ít overlap-leakage).
→ Cross-tool collapse KHÔNG phải artifact của overlap. Dữ liệu lưu: `data/full_study/features_step30.csv`.

**Quyết G6:** C4 (VM premise) HẠ xuống 1 đoạn nhận xét §VI (nối Jeong ASD + baseline B2), KHÔNG làm
contribution — tránh loãng trục cross-tool. Dữ liệu B4 0/455 vs B2 24.8% vẫn dùng, chỉ đổi vai trò.

**Còn lại trước viết:** W2 label-sensitivity + G5 (mô tả S9/giải thích bất đối xứng bettercap↔mixed)
+ gộp bảng kết quả thống nhất. Xem `notes/paper-outline-v3-pivot.md`.

---

## 2026-06-11 (khuya) — W2 + G5: đã chạy. G5a là phát hiện sâu hơn cross-tool.

Script: `scripts/w2_g5_investigate.py`.

**W2 — KHÔNG có contamination.** Benign FA = 0.000 cho CẢ clean-scenario (n=886) lẫn during-attack
benign (n=962). Nhãn MAC-role "NORMAL" trên window victim/gateway trong lúc bị tấn công KHÔNG bị
gắn nhầm ATTACK trong khung binary cross-tool. (Lo ngại từ 3-class cũ không tái hiện ở đây.) → an tâm dùng nhãn hiện tại.

**G5a — CÙNG tool, khác ngữ cảnh → khác signature (phát hiện mạnh):** S9 chạy `vm_attacker_s5.sh`
= ARPSPOOF, y hệt S5/S6. Nhưng:
| | f2 | f8 | f10 |
|---|---|---|---|
| S5/S6 arpspoof *isolated* | 0.93–0.97 | ~0.00 | 0.99 |
| **S9 arpspoof *busy network*** | **0.00** | **0.70** | **0.00** |
| S3 bettercap | 0.006 | 0.67 | 0.00 |
→ **S9 (arpspoof trong mạng đông) GIỐNG bettercap hơn giống arpspoof-isolated.** Behavioral
signature là vân tay **TOOL × CONTEXT**, không phải tool đơn thuần. Hệ quả: phủ đủ tool khi train
vẫn KHÔNG đảm bảo generalize, vì cùng tool đổi hình theo ngữ cảnh. Đây là controlled experiment
sạch (cùng lệnh, chỉ đổi context).

**G5b — bất đối xứng giải thích được:** bettercap held-out recall 1.00 nhưng mixed(S9) 0.025 dù f8
giống nhau. RF keyed vào f2/f1 (importance top), f8 nhẹ ký. mixed dạy được f8 sạch (catch bettercap)
nhưng bettercap có f4=7206 cực đại làm RF học luật f4/f2 không chuyển sang mixed (f4≈0,f2≈0) → miss.
→ outlier feature cực đại gây luật không transferable + bất đối xứng generalization.

**Hệ quả framing (chờ xác nhận):** "mixed" KHÔNG phải tool riêng → nên đổi tên/ghi rõ = arpspoof-busy.
Đề xuất ban đầu: GIỮ cross-tool 4-tool làm trục chính + S5/S6-vs-S9 làm sub-finding.

**Stress-test framing (2026-06-11, chạy thêm) → CHỈNH khuyến nghị:**
- Context test SẠCH (no bettercap confound): train arpspoof-isolated(S5,S6)→test arpspoof-busy(S9)
  recall **0.025**; chiều ngược **0.004**; in-sample **1.000**. ⇒ controlled experiment mạnh nhất bài.
- LOTO 4-tool SẠCH (bỏ hẳn S9), 5 seeds: scapy 1.000±0.000, lowslow 0.012±0.000, bettercap
  0.968±0.032 (ổn định) NHƯNG **arpspoof 0.198±0.243** (tụt + dao động lớn → KHÔNG đáng tin làm hằng số).
- ⇒ KHÔNG đặt bảng recall per-tool làm headline. **Khuyến nghị mới:** headline = CƠ CHẾ
  (signature = attack *manifestation* = tool × context; gap-4 feature-mechanism + gap-2 low-rate, đều
  OPEN đã verify), chứng minh bằng 3 thí nghiệm ROBUST: (1) random-split 0.999 vs structured collapse
  [leakage], (2) feature inversion [B], (3) same-tool cross-context 0.025/0.004 vs in-sample 1.000.
  lowslow fail (0.012, ổn định) = low-rate floor. Per-tool recall đưa vào phần phụ kèm caveat
  arpspoof bất ổn. Định vị vs ARProof: họ đổi dataset; ta cô lập tool VÀ context.

---

## 2026-06-11 (chốt) — FRAMING A chọn + turnkey S11 + cập nhật file

**Quyết định: FRAMING A.** `loto_cross_tool.py` viết lại (v3): S9/S11 KHÔNG còn là "tool", chỉ là
context variant. Cross-tool LOTO chỉ trên 4 tool thật. Số canonical (split benign 70/30, 5 seeds):
- G3 random-split: RF 0.999±0.002 / KNN 0.998.
- [A] cross-tool: scapy 1.000±0.000, bettercap 0.979±0.042, lowslow 0.012±0.000,
  **arpspoof 0.000±0.000** (với full-benign là 0.198±0.243 → config-unstable, để vai phụ).
- [E] context: arpspoof isolated→busy 0.025, busy→isolated 0.004, in-sample 1.000; bettercap
  tự SKIP (chờ S11).
- [B] inversion + [C] curve (mixed bỏ): lowslow phẳng 0.003→0.012; bettercap/scapy tăng.

**Turnkey S11 đã chuẩn bị (chỉ chờ bạn capture trên testbed):**
- `scripts/capture/vm_attacker_s11_bettercap_isolated.sh` (clone caplet S3, context vắng).
- `full_study_extract.py`: thêm S11 (test); file thiếu được skip an toàn → chưa capture vẫn chạy.
- Sau capture: copy s11_bettercap_isolated.pcap vào data/full_study/ → re-run extract → re-run loto
  ([E] tự thêm bettercap isolated↔busy → trục context thành n=2 tool, 2 họ cơ chế).

**File đã cập nhật:** CLAUDE.md (progress), README_capture_protocol.md (S11), paper-outline-v3-pivot.md
(Framing A chốt), memory (vmware-arp pivot). features_step30.csv giữ làm robustness data.

**Còn lại:** capture S11 (tay bạn) → gộp 1 bảng kết quả thống nhất §V → viết §III→§IV→§V.

---

## 2026-06-11 (S11 captured) — Context-dependence là TÙY TOOL (giả thuyết đơn giản bị bác)

S11 (bettercap isolated, 53 ATTACK windows) đã extract (2578 windows tổng). Kết quả [E]:
- **arpspoof: context-FRAGILE** — isolated→busy 0.025, busy→isolated 0.004 (in-sample 1.000).
- **bettercap: context-ROBUST** — isolated→busy **1.000**, busy→isolated **1.000**.

⇒ Recapture KHÔNG xác nhận "context luôn quan trọng". Context-dependence chỉ đúng cho arpspoof.

**Cơ chế (giải thích được):** generalize qua một shift CHỈ khi feature phân biệt của tool *ổn định*
qua shift đó. arpspoof sống nhờ f2 (unsolicited rate) — *volatile* theo context (phụ thuộc victim có
request không): isolated f2=0.948 → busy f2=0.000 → fail. bettercap sống nhờ f8/relational — *ổn định*
qua context (f2≈0.007 cả hai) → robust. Signature bettercap CÓ đổi (f10: busy 0.000 ↔ isolated 0.981)
nhưng ở feature KHÔNG phải feature phân biệt → detection không sụp.

**THESIS TINH CHỈNH (trong Framing A, trung thực hơn):** behavioral ARP-ML generalization **brittle và
KHÔNG đoán trước được** qua CẢ tool LẪN context — vì behavioral features mã hóa manifestation, không
phải bất biến. Generalize chỉ khi feature phân biệt tình cờ ổn định qua shift. KHÔNG approach nào bất
biến hoàn toàn: rate bắt flood cross-tool (scapy 1.0) nhưng context-fragile (arpspoof); relational bắt
conflict robust (bettercap 1.0/1.0 cross-context) nhưng mù fake-OUI (scapy REL=0) + low-rate; lowslow
(low-rate) phá tất cả (floor 0.012). → thông điệp: KHÔNG dựa được vào behavioral ML vì không đoán trước
được khi nào fail; relational bổ trợ nhưng low-rate vẫn open. Đây là argument MẠNH HƠN cho relational
(ARProof) so với "uniform failure".

**Canonical numbers (post-S11, 5 seeds):** G3 RF 0.999/KNN 0.998. Cross-tool [A]: scapy 1.000,
bettercap 0.993, lowslow 0.012, arpspoof 0.099±0.198 (unstable). [D]: bettercap REL 1.0/RATE 0.0;
scapy RATE 0.98/REL 0.0; arpspoof REL 0.51; lowslow ~0. Context [E]: arpspoof fail, bettercap robust.

---

## 2026-06-11 (tối) — LOTO cross-tool: thí nghiệm quyết định (đã chạy)

Mục tiêu sau khi đọc ARProof (JNCA 2026): ARProof đã làm cross-*dataset* (đổi mạng/thiết bị) →
cú rớt lẫn lộn network+device+tool. Ta làm cross-*tool* trên **mạng cố định** để tách biến —
trả lời câu hỏi ARProof để ngỏ. Script: `scripts/loto_cross_tool.py` (binary ATTACK vs benign,
RF 200 cây, benign FA đo trên 30% benign giữ lại). Tool↔scenario: arpspoof=S5+S6, bettercap=S3,
scapy_fakeoui=S4, mixed=S9, lowslow=S10.

**[A] LOTO attack recall (train trên các tool KHÁC, all-10 feat), benign FA=0.000 mọi fold:**
scapy=1.000, bettercap=0.982, arpspoof=0.500, **mixed=0.025, lowslow=0.012**.
→ KHÔNG phải thất bại đồng đều; phụ thuộc cơ chế tool.

**[B] Feature inversion — XÁC NHẬN (cơ chế của paper):** f2(unsolicited): arpspoof 0.948 /
scapy 0.949 / lowslow 0.741 **vs** bettercap 0.006 / mixed 0.000. f8(paired): bettercap 0.667 /
mixed 0.699 **vs** arpspoof 0.004 / scapy 0.000. → 2 họ cơ chế: "flood/unsolicited" vs "paired/request".

**[C] Tool-count curve (tách *bản chất* vs *thiếu phủ*) — phát hiện then chốt:**
- TĂNG theo k (thiếu phủ, cứu được bằng train rộng): scapy 0.25→0.50→0.75→**1.00**;
  bettercap 0.49→0.67→0.83→**0.98**; arpspoof 0.13→0.17→0.37→0.50.
- PHẲNG-THẤP (bản chất, thêm tool vô ích): **mixed 0.006→0.025**; **lowslow 0.003→0.012**.

**[D] Rate vs Relational features (C3) — ủng hộ một phần, có twist sạch:**
bettercap RATE 0.219→REL **1.000** (relational cứu conflict-type ✓); scapy RATE **1.000**→REL 0.000
(rate cứu flood; relational mù vì fake-OUI không có claimant cạnh tranh → ĐẢO so với bettercap);
mixed/lowslow cả hai class đều ~0. → KHÔNG class nào generalize phổ quát; chúng **bổ trợ**.

**Hòa giải với eval_v2:** per-MAC RF (mọi feature class) thất bại bản chất ở mixed(S9)/lowslow(S10),
NHƯNG rule conflict **mức network** (≥2 MAC/1 IP, eval_v2) bắt S9=1.00/S10=1.00, FA=0 → đúng chỗ
behavioral chạm sàn. Đây là lập luận hybrid, giờ có cơ chế + thí nghiệm.

**Thesis tinh chỉnh (mọi số đều có bằng chứng):** behavioral ML ARP generalize cross-tool CHỈ
trong cùng họ cơ chế (flood→flood), sụp qua họ khác và trước low-rate/mixed; thêm tool KHÔNG cứu
mixed/lowslow. Relational mức network bổ trợ đúng các case behavioral không với tới. Không cái nào
đơn lẻ đủ — decomposition giải thích vì sao. Định vị: bổ sung ARProof (trả lời trục tool; behavioral
phủ khe dual-forge của họ cho flood-type fake-OUI = scapy 1.00). Đủ cho báo cáo môn học làm research thật.
