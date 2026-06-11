# Paper Outline v3 — Pivoted Thesis + Evidence Map (2026-06-11)

Thay thế kế hoạch 3-class cũ trong `session-02-paper-plan.md` (thesis đó đã chết, xem
project-log 2026-06-11). Đây là sườn theo thesis tinh chỉnh, mỗi claim neo vào MỘT con số
đo được (nguồn: `eval_v2` = full_study_eval_v2.py, `LOTO` = loto_cross_tool.py) và MỘT vị trí
citation. Quy tắc khung: **không claim "ML không generalize" chung chung** (Apruzzese/Cantone/
ARProof đã chiếm) — chỉ claim **trục TOOL + cơ chế feature + lấp Limitation #3 của ARProof**.

## FRAMING A — ĐÃ CHỐT (2026-06-11)
Headline = CƠ CHẾ, dựa trên thí nghiệm ROBUST; per-tool recall chỉ ở vai phụ (arpspoof bất ổn theo
cấu hình: 0.000 với split 70/30, 0.198 với full-benign → không làm hằng số headline).

## Thesis một câu (tinh chỉnh post-S11 — trung thực hơn)
> Behavioral ARP-spoofing ML generalization **brittle và KHÔNG đoán trước được** qua CẢ tool LẪN
> deployment context — vì behavioral features mã hóa MANIFESTATION, không phải bất biến. Generalize
> chỉ khi feature phân biệt của tool *tình cờ ổn định* qua shift; không approach nào bất biến hoàn
> toàn, và low-rate phá tất cả. → KHÔNG dựa được vào behavioral ML (không đoán trước khi nào fail);
> relational bổ trợ nhưng vẫn hở low-rate. Argument mạnh hơn cho relational so với "uniform failure".

**Trụ trình bày §V (mọi số ổn định trừ arpspoof per-tool = vai phụ):**
1. **Leakage:** random-split 0.999 → structured collapse. [G3]
2. **Feature inversion across tools [B]:** f2 arpspoof 0.95 vs bettercap 0.01; f8 ngược lại.
3. **Generalization KHÔNG đồng đều & không đoán trước:** scapy transfer 1.0 (rate), bettercap robust
   0.99 cross-tool + 1.0/1.0 cross-context (relational), arpspoof fragile cross-context 0.025
   (f2 volatile), lowslow floor 0.012. Cùng cơ chế: feature phân biệt ổn định hay không.
4. **Feature-class [D] + conflict bổ trợ:** rate↔flood, relational↔conflict; không cái nào phủ hết
   (relational mù scapy fake-OUI; rate mù bettercap). Hybrid phủ rộng hơn, low-rate vẫn open.

## §V — BẢNG KẾT QUẢ THỐNG NHẤT (canonical post-S11, 5 seeds)

| Tool | Cross-tool recall [A] | Cross-context [E] | Bắt qua feature-class [D] | Ghi chú |
|---|---|---|---|---|
| scapy (fake-OUI) | **1.000** | (1 context) | RATE 0.98 | flood; relational mù (REL 0) |
| bettercap | **0.993** | **robust 1.0/1.0** | REL 1.00 | relational; rate mù (RATE 0) |
| arpspoof | 0.099±0.198 *(unstable)* | **fragile 0.025/0.004** | REL 0.51 | f2 volatile theo context |
| lowslow (low-rate) | 0.012 | (1 context) | ~0 cả hai | FLOOR — phá tất cả |

Phụ trợ: G3 random-split RF 0.999/KNN 0.998 (leakage). Benign FA = 0.000 mọi fold. W2 không
contamination. Premise (§VI remark): VM→ATTACK 0/455 ML vs 24.8% rule-based.
[B] context morph: arpspoof f2 0.95→0.00; bettercap f10 0.00→0.98 (đổi feature khác → detection robust).

## Đóng góp (claims) ↔ bằng chứng
- **C1** — Đánh giá cross-TOOL leakage-free đầu tiên cho behavioral ARP-ML (mạng cố định).
  *Số:* LOTO [A] recall held-out: scapy 1.00 / bettercap 0.98 / arpspoof 0.50 / mixed 0.025 /
  lowslow 0.012; benign FA 0.000. *Đối lập:* ARProof/Apruzzese đổi *dataset*; ta đổi *tool*.
- **C2** — Cơ chế: feature inversion across tools (giải thích "tại sao", thứ ARProof không có).
  *Số:* LOTO [B] f2(unsolicited) arpspoof 0.948 / scapy 0.949 vs bettercap 0.006 / mixed 0.000;
  f8(paired) bettercap 0.667 / mixed 0.699 vs arpspoof 0.004 / scapy 0.000.
- **C3** — Tách *bản chất* vs *thiếu phủ* bằng tool-count curve; decomposition rate vs relational.
  *Số:* LOTO [C] tăng: scapy 0.25→1.00, bettercap 0.49→0.98; phẳng: mixed 0.006→0.025,
  lowslow 0.003→0.012. LOTO [D] bettercap RATE 0.22/REL 1.00; scapy RATE 1.00/REL 0.00.
  Conflict mức network (eval_v2): S3 0.97 / S9 1.00 / S10 1.00, FA 0.000 trên benign → bổ trợ.
- **C4 (phụ)** — Sửa tiền đề phổ biến: VM là nguồn false-alarm của *rule-based*, KHÔNG của ML.
  *Số:* eval_v2 B4 (RF 2-class không có VM) = 0/455 VM→ATTACK; B2 (DAI-style) = 24.8% VM→ATTACK.
- **Positioning** — Lấp Limitation #3 của ARProof (dual-forge/fake-OUI): LOTO scapy held-out = 1.00
  qua RATE features, đúng case binding-check của ARProof mù (REL 0.00 trên scapy).

---

## §I Introduction
- Vấn đề: ARP spoofing → MITM; ML được quảng bá nhưng đánh giá ra sao?
- Khoảng trống (neo literature): cross-dataset generalization đã có [Apruzzese 2022, Cantone 2024];
  cross-*tool* cho ARP thì chưa. ARProof tự nhận dual-forge + low-rate là open.
- Đóng góp C1–C4 (liệt kê). Tránh từ "generalization collapse" trần trụi.

## §II Background & Related Work
- ARP spoofing cơ chế; tools (arpspoof/bettercap/scapy/low-slow) = 2 họ: flood vs paired.
- ML cho ARP: Sumanasekara 2025 (0.94, random split — *ví dụ thổi phồng*), Majumder 2024,
  Alsaaidah 2024, ARP-PROBE 2023, Ali 2025 — **đều single-source / random split, 0 cross-tool**.
- Rule/binding detectors: ARProof 2026 (ARP+DHCP, foil chính), ASD/Jeong 2022 (VM-FP — neo C4),
  Girdler&Vassilakis 2021, D-ARP/VB-ARP (Morsy&Nashat).
- Leakage & generalization chung: Arp et al. 2022 "Dos & Don'ts" (P3 data snooping = random split;
  P4 spurious correlation = tool fingerprint — *neo C2 trực tiếp*); Apruzzese 2022; Cantone 2024;
  Bouke 2023; Apicella 2025; Machmeier 2024; KnowML 2025.
- ⚠ Chưa cite tới khi xác minh: SFARP, (NOS-Gate nếu dùng). Kiểm năm D-ARP, DOI MDPI.

## §III Methodology
- Testbed VMware (config/testbed.json): 7 MAC roles, subnet 192.168.3.0/24, gateway thật.
  *Số:* 2515 windows; test NORMAL = 3 MAC (gateway 449 / victim 192 / host2 55); VM-Guest2
  test-only 164 windows (unseen VM instance).
- Features F1–F10 per-MAC, window 30s/step 10s; F3 đã sửa (GARP op=1+2, validate ≠0: 56/2515).
- **Cross-tool protocol (đóng góp phương pháp):** tool↔scenario (arpspoof=S5+S6, bettercap=S3,
  scapy=S4, mixed=S9, lowslow=S10); LOTO leave-one-tool-out, mạng cố định.
- Baselines: B2 (DAI/arpwatch binding rule), B4 (VM-naive 2-class RF), conflict detector mức network.

## §IV Experimental Setup
- RF 200 cây, class_weight balanced, seed 42 (+5 seeds cho metrics eval_v2); SMOTE chỉ ở 3-class.
- Metrics: per-tool/per-scenario attack recall, benign FA, VM miss vs VM→ATTACK (tách bạch),
  Wilson 95% CI. Reproducible: pipeline config-driven.

## §V Results & Analysis  (phần lõi)
1. **Within-distribution ảo tưởng:** RF chuẩn trông tốt → nhưng đó là leakage. (đối chiếu Sumanasekara)
2. **Cross-tool [A]:** bảng recall held-out (số ở C1). Không đồng đều → dẫn vào cơ chế.
3. **Cơ chế [B]:** bảng/hình feature inversion (số ở C2) — figure chủ lực của paper.
4. **Bản chất vs thiếu phủ [C]:** tool-count curve (hình) — mixed/lowslow phẳng-thấp = sàn cứng.
5. **Decomposition [D] + conflict:** rate vs relational bổ trợ; conflict mức network phủ S9/S10
   (số ở C3). Hybrid RF∨conflict.
6. **Tiền đề VM [C4]:** B4 0/455 vs B2 24.8%.

## §VI Discussion / Limitations
- Định vị vs ARProof: trả lời trục tool; lấp Limitation #3 (flood-type fake-OUI).
- Honest scope: 1 hypervisor, 4 tool (curve còn mỏng — recapture future work); conflict alarm là
  window-level (không quy kết MAC); low-rate/mixed vẫn là *open problem* (gap 2 còn mở — ta xác nhận
  chứ chưa giải hoàn toàn).
- ⚠ **TODO trước khi viết §V (W2):** label theo MAC-role (gateway-during-attack = NORMAL) — chạy
  sensitivity 2 sơ đồ nhãn, xác nhận FA không đổi kết luận. (Hiện LOTO binary FA=0.000 đã khá sạch.)

## §VII Conclusion
- Behavioral ML không sai, nhưng đánh giá đúng giao thức làm lộ trần cross-tool; relational bổ trợ;
  hướng đi là hybrid + đánh giá cross-tool chuẩn. Mở: low-rate/mixed, attribution.

---

## ⚠ Lỗ hổng phát hiện khi review kế hoạch (2026-06-11) — ĐÓNG TRƯỚC KHI VIẾT §V

**Cảnh báo: kế hoạch cũ phóng đại mức hoàn chỉnh bằng chứng. 3 số lõi của §V còn thiếu/yếu.**

### Tầng 1 — thí nghiệm còn phải chạy (validity) ✅ XONG 2026-06-11
- [x] **G1 — LOTO multi-seed + CI.** Đã chạy 5 seed, std ≤0.009 (cực ổn định) + Wilson CI.
      mixed 0.025 CI[0.01,0.07], lowslow 0.012 CI[0.00,0.06] → thất bại bản chất chắc chắn.
- [x] **G2 — Effective sample size + non-overlap.** n_eff≈838 (báo trong §IV/§VI). step=30 (846 windows
      độc lập): kết luận y nguyên (mixed 0.025, lowslow 0.034). Data: features_step30.csv.
- [x] **G3 — Random-split baseline trên testbed.** RF 0.999 / KNN 0.998 vs LOTO sụp 0.012 →
      "reproduce-then-break" tự thân cho §V.1.

### Tầng 2 — framing / mạch lạc
- [ ] **G4 — Định nghĩa họ cơ chế TIÊN NGHIỆM** theo kỹ thuật tấn công (unsolicited flooding vs
      request/relay), KHÔNG suy từ feature (tránh vòng tròn). Sửa §II.
- [x] **G5 — XONG (phát hiện mạnh):** S9 = arpspoof (`vm_attacker_s5.sh`), KHÔNG phải tool riêng.
      Cùng tool, ngữ cảnh khác → signature khác: S9 (arpspoof-busy) giống bettercap (f2=0,f8=0.7)
      hơn giống S5/S6 (f2=0.95). ⇒ vân tay TOOL×CONTEXT. Bất đối xứng: bettercap f4=7206 cực đại
      làm RF học luật không transferable. → đổi nhãn "mixed"→arpspoof-busy; thêm same-tool-cross-context
      làm sub-finding. (W2 cũng XONG: FA=0.000 cả clean lẫn during-attack → không contamination.)
- [x] **G6 — QUYẾT C4 (VM): HẠ xuống 1 đoạn nhận xét §VI** (nối Jeong ASD + baseline B2), KHÔNG làm
      contribution. Dữ liệu B4 0/455 vs B2 24.8% vẫn dùng, chỉ đổi vai trò. (Quyết 2026-06-11.)

### Tầng 3 — checklist hoàn chỉnh
- [ ] **G7 — Liệt kê hình/bảng:** Fig feature-inversion (chủ lực), Fig tool-count curve,
      Table LOTO recall, Table feature-class [D], Table so sánh định vị vs ARProof.
- [ ] **G8 —** threats-to-validity; reproducibility/data-availability; AI-disclosure (`/ars-disclosure`);
      ghi rõ conflict detector = bản **giản lược kiểu-ARProof** (KHÔNG tái hiện đầy đủ DHCP-anchored).

## Việc còn lại trước khi viết prose (theo ưu tiên — đã tích hợp G1–G8)
1. [x] **G1+G2+G3** — XONG, khóa số validity cho §V.
2. [x] **W2 + G5** — XONG (W2 không contamination; G5 = phát hiện tool×context).
3. [x] **G6 (C4)** — quyết: hạ xuống nhận xét §VI.
4. [ ] (Sạch hóa) Gộp eval_v2 + LOTO + G1–G3 + G5 thành 1 bảng kết quả thống nhất cho §V;
       đổi nhãn "mixed"→arpspoof-busy; thêm same-tool-cross-context (S5/S6 vs S9) làm sub-finding.
5. [ ] (Tùy chọn, củng cố) Recapture +1 flood +1 conflict tool → dày curve [C]. Testbed còn sống.
6. [ ] Viết: §III → §IV → §V → §II → §I → §VI/§VII; áp **G4/G7/G8** khi viết.
