# Session 02 — Paper Plan (ARS /ars-plan)

**Date:** 2026-05-18
**Status:** Chapter planning in progress — stopped at Related Work Round 2
**Next session:** Resume at Related Work Round 2, then continue Chapter 3 onward

---

## Paper Configuration Record (Plan Mode)

| Parameter | Value |
|-----------|-------|
| **Topic** | VM-aware ARP Spoofing Detection using ML in LAN |
| **Research Question** | Does a 10-feature ARP behavioral feature set reduce FPR on legitimate VM traffic (VMware Host-Only, VMnet1) while maintaining F1 > 0.93 on attack detection? |
| **Paper Type** | IMRaD (conference paper) |
| **Discipline** | Computer Science — Network Security / ML for Security |
| **Target Venue** | IEEE conference (TBD — decide after full study) |
| **Citation Format** | IEEE |
| **Output Format** | Markdown (convert to LaTeX before submission) |
| **Body Language** | English |
| **Word Count Target** | ~4,000 words (6 IEEE pages) |
| **Co-Authors** | 2+ authors |
| **Existing Materials** | Session 01 research direction, Pilot Study (all 3 Gates: GO), F1–F10 feature set, 9-scenario testbed, CICIoT2023 dataset, evaluation protocol (E1/E2/E3) |
| **Operational Mode** | plan |

---

## INSIGHT Collection

### [INSIGHT: thesis_statement]
ARP-level behavioral features can reliably distinguish legitimate VM-bridged traffic
from spoofing attacks without requiring vendor OUI — proving that VM-awareness in
ARP detection is a solvable feature-engineering problem, not a fundamental limitation.
FPR_VM: ~0.4 → ~0.07. F1 attack: > 0.93.

### [INSIGHT: core_novelty]
The contribution is a behavioral feature set (F1–F5, F7–F10) that identifies VM
traffic patterns WITHOUT device identity (OUI). F6-only achieves F1=0.148 (near
random); full feature set achieves F1=1.000 on pilot. Delta = +0.852 — behavioral
features are sufficient without device identity signals.

### [INSIGHT: reviewer_defense_structure]
Three-layer defense against "you just trained on VM data":
  L1 — OUI alone fails: F6-only F1=0.148; all VMs — including the attacker —
       share the same hypervisor OUI (00:0C:29, VMware Workstation Pro 17.0.0).
       OUI-based filtering cannot distinguish attacker VMs from legitimate
       VM-Guest traffic when both run on the same hypervisor.
  L2 — Scenario-based split: test set contains unseen tools (bettercap S3,
       Scapy S4) and unseen VM scenarios (restart S8, mixed S9).
  L3 — E2 on CICIoT2023 (no VM class): validates attack detection generalization
       to a completely different environment.

### [INSIGHT: practitioner_takeaway]
Four concrete recommendations for network engineers:
  (1) Replace CICFlowMeter generic features with ARP behavioral windows.
  (2) In same-hypervisor deployments, OUI filtering cannot distinguish attacker
      VMs from legitimate VMs — behavioral features (F1–F5, F7–F10) are sufficient.
  (3) Expect FPR_VM ≈ 0.4 with existing detectors in mixed VM environments.
  (4) Apply SMOTE on VM class when VM traffic volume is small.

### [INSIGHT: intro_hook]
In enterprise networks where VMs operate alongside physical hosts, routine lifecycle
events — provisioning, live migration, DHCP renewal — trigger gratuitous ARP
announcements that existing ML-based detectors cannot distinguish from spoofing
attacks.

### [INSIGHT: gap_statement]
Existing ML-based ARP detectors achieve high accuracy in controlled testbeds but
generate elevated false positives in VM environments because they are trained on
datasets with no VM-bridged traffic, forcing a closed-world assumption (all benign
ARP = physical hosts) — yet VM startup behavior (gratuitous ARP bursts, rapid
binding announcements) is behaviorally indistinguishable from spoofing using the
feature sets prior work employs. No prior work has directly addressed this.

### [INSIGHT: primary_contribution]
Three-class reframing: NORMAL / NORMAL_VM / ATTACK.
This is the conceptual novelty — prior work implicitly treats all benign ARP as one
class. The 10-feature behavioral set is the implementation of this reframing without
requiring vendor OUI.
Citation peg: "The VM false positive problem in ARP detection was addressed by
Thanh Nguyen et al. 2026, who reframed ARP spoofing detection as a three-class
problem — NORMAL, NORMAL_VM, and ATTACK — and proposed a 10-feature behavioral
set that distinguishes VM-bridged traffic from spoofing without requiring vendor
OUI, reducing FPR_VM by over 80% in controlled cross-scenario evaluation."

### [INSIGHT: contribution_bullets_ordered]
C1 (feature):   10-feature ARP behavioral set distinguishing VM-bridged traffic
                from spoofing without device identity signals.
C2 (result):    FPR_VM reduction >80%; F1 > 0.93 on attack detection.
C3 (protocol):  Scenario-based evaluation protocol — first 3-class testbed
                (NORMAL / NORMAL_VM / ATTACK) with split-by-scenario validation.

### [INSIGHT: evaluation_framing]
Testbed positioned as evaluation PROTOCOL (not dataset artifact).
Avoids dataset-release obligation. Emphasizes methodology rigor.
Key claim: "first evaluation environment to explicitly isolate VM-bridged traffic
as a labeled class."

### [INSIGHT: window_design_rationale]
T=30s justified on three grounds:
  (1) ARP cache lifetime anchor — captures ≥1 full poison-maintenance
      cycle even for fastest cache timeout (20–30s embedded OS).
  (2) Transient vs. sustained burst discrimination — VM burst fills
      ≤1/3 of window at T=30s (normalized), avoiding misclassification.
      At T=10s, same burst fills entire window.
  (3) Detection latency — 30s is within actionable MITM credential
      interception window; 60s dilutes short VM bursts → false negatives.

### [INSIGHT: aggregation_unit_rationale]
Per-MAC aggregation justified because:
  (1) ARP attack signature is sender-centric (Reply/Request ratio,
      GARP frequency, binding change count are MAC-level properties).
      IP-level aggregation conflates DHCP-rotated hosts.
  (2) ARP spoofing works at the MAC→IP mapping layer — anomaly lives there.
MAC-spoofing handled by:
  F7 (IP-MAC binding change count) explicitly captures IP→new-MAC events.
  MAC-rotating attackers still exhibit ATTACK behavioral pattern on each
  new MAC identity; classified as ATTACK within 30s of first activity.
  MAC rotation degrades stealth, not detection.

### [INSIGHT: feature_justification_non_obvious]
Three non-obvious features for the paper's feature design argument
(F6 removed from leads — demoted to neutral ablation datapoint):

F1 (Reply/Request ratio):
  Standard dashboards alert on absolute GARP count.
  Insight: request-denominated ratio discriminates VM from attacker.
  VM keeps ratio low (issues requests during neighbor discovery).
  Attacker drives ratio high (replies only, near-zero requests).
  This ratio does not appear on any standard ARP monitoring tool.

F8 (Reply-to-Request pairing rate):
  Standard tools track ARP reply volume, not request-reply protocol integrity.
  Insight: legitimate hosts reply only to specific requests they received —
  pairing rate (n_paired / n_reply) stays near 1.0 for normal and VM traffic.
  Attackers broadcast unsolicited replies with no paired request →
  pairing rate drops toward 0.
  This protocol-integrity signal requires per-MAC session tracking over a
  time window — no standard ARP monitor computes it.

F5 (Target IP diversity per MAC — time-window claim count):
  Standard tools track current IP-MAC binding.
  Insight: count distinct IPs claimed by one MAC within 30s window.
  Normal hosts = 1 IP. VM = 1 IP. Multi-target attacker = 2+ IPs.
  Diversity-over-time is not tracked by any standard ARP table manager.

F6 (OUI vendor flag — neutral ablation entry, NOT a lead feature):
  Included for completeness. In single-hypervisor testbed, all VMs share
  OUI 00:0C:29 → F6=1 for all windows → no discriminative power.
  E3 ablation expected: ΔFPR_VM≈0, ΔMacro-F1≈0 when F6 removed.
  Paper description: "included for completeness; E3 ablation confirms
  negligible discriminative contribution in same-hypervisor environments."
  Do NOT present F6 as a finding or a non-obvious insight in §III-B.

### [INSIGHT: f6_framing_commitment]
F6 ablation result (UPDATED FRAMING — Option C+B):
  F6 has no discriminative power in single-hypervisor testbed:
  all VMs including the attacker share OUI 00:0C:29 → F6=1 for all windows.
  F6-only F1=0.148 (near random) — report as ablation result, not structural claim.
  Do NOT frame as "OUI filtering is a structural failure."
  Frame as: "Behavioral features F1–F5, F7–F10 are sufficient for
  VM-vs-attack discrimination without device identity signals."
  E3 must include F6 removal — expected: ΔFPR_VM≈0, ΔMacro-F1≈0.

### [INSIGHT: related_work_bridge_sentence]
"No existing work has trained a machine learning detector that treats
VM-bridged traffic as a labeled traffic class or evaluated false positive
rates under VM lifecycle conditions — we address this gap by constructing
a three-class scenario-based testbed (NORMAL, NORMAL_VM, ATTACK) and
training a 10-feature behavioral classifier that reduces VM false
positives without requiring access-point-level infrastructure."

### [INSIGHT: hindawi_2022_positioning]
Jeong et al. [ASD, 2022] — framed as prior art your paper surpasses.
Key limitation: requires OpenWrt AP infrastructure (AssocList + DHCP
table access) — a deployment constraint that precludes passive monitoring
and fails with static IP assignment.
Your paper's architectural advantage: passive capture only (tshark on
any network participant). No AP access required.
Note: "without requiring access-point-level infrastructure" should appear
in C1 or the bridge sentence — fourth differentiator alongside the
3-class reframing, behavioral features, and OUI-free design.
CONFIRMED (paper read): ASD does NOT use OUI filtering. Their VM detection
uses AssocList vs. DHCP table discrepancy — guest MAC absent from AssocList.
Option A (anchor OUI attack to Hindawi 2022) is NOT available. Use Option C+B.

### [INSIGHT: related_work_structure]
Three threads, woven into 4 paragraphs (~350 words):
  T1 (¶1–2): ML-based ARP detection has achieved high accuracy in controlled
              testbeds [IEEE 2025, Springer 2024, ARP-PROBE 2023, arXiv 2507.21087].
  T3 (¶3):   Bridge — results may be inflated: datasets lack VM traffic; random
              splits cause pattern leakage [ACM 2021, ScienceDirect 2023].
  T2 (¶4):   Hindawi 2022 identifies the VM FP gap but proposes rule-based
              mitigation only.
  Close:     "The VM false positive problem therefore remains open."

---

## Chapter Plan (Work in Progress)

### Chapter 1 — Introduction ✅ COMPLETE

```
Narrative arc:
  Hook     → Enterprise VM lifecycle events trigger gratuitous ARP
             indistinguishable from spoofing by existing detectors.
  Context  → ARP spoofing = Layer-2 MITM; DAI and ML-based detectors
             are the two standard approaches; ML achieves >99% in testbeds.
  Gap      → Closed-world assumption (no VM traffic in training data);
             existing feature sets cannot express VM behavioral semantics.
  Move     → Reframe as 3-class problem; engineer ARP-specific features.
  C1       → 10-feature behavioral set (no device identity required).
  C2       → FPR_VM: ~0.4 → ~0.07; F1 > 0.93.
  C3       → First scenario-based 3-class evaluation protocol.
  Roadmap  → §II Related Work → §III Feature Design →
             §IV Experimental Setup → §V Results →
             §VI Discussion → §VII Conclusion.

Word count target: 500–600 words (~0.75 IEEE pages)
```

---

### Chapter 2 — Related Work 🔄 IN PROGRESS

**Structure confirmed (4 paragraphs, ~350 words, ~0.5 IEEE pages):**

```
¶1–2  T1: ML-based ARP detection approaches and their reported accuracy.
          [IEEE 2025, Springer 2024, ARP-PROBE 2023, arXiv 2507.21087]
¶3    T3: Dataset and evaluation methodology limitations — why T1 results
          may not generalize. [ACM 2021, ScienceDirect 2023]
¶4    T2: Hindawi 2022 identifies VM FP gap; rule-based only.
Close:    "The VM false positive problem therefore remains open."
```

**Round 1:** ✅ Complete
**Round 2:** ✅ Complete

**Bridge sentence (confirmed):**
"No existing work has trained a machine learning detector that treats VM-bridged
traffic as a labeled traffic class or evaluated false positive rates under VM
lifecycle conditions — we address this gap by constructing a three-class
scenario-based testbed (NORMAL, NORMAL_VM, ATTACK) and training a 10-feature
behavioral classifier that reduces VM false positives without requiring
access-point-level infrastructure."

**Hindawi 2022 positioning (confirmed):**
Jeong et al. [ASD, 2022] — prior art surpassed. Limitation: requires OpenWrt AP
infrastructure (AssocList + DHCP table access) → precludes passive monitoring,
fails with static IP. Your advantage: passive tshark capture, no AP access required.

**ACTION REQUIRED before writing Related Work:**
- [x] Read IEEE 2025 (doc: 11030930) — "ML-Based Detection of ARP Spoofing
      Using Behavioral Analysis" — Sumanasekara & Abeysinghe, SCSE 2025,
      KDU Sri Lanka. Dataset: CICIoT2023. Best: KNN accuracy=0.94.
      2-class only, random 80/20 split, no VM class, no FPR_VM, no testbed.
- [x] Differentiation sentence (CONFIRMED, load-bearing):
      "IEEE 2025 demonstrates that behavioral ARP features — request
       frequency, rolling MAC changes, and IP-MAC inconsistencies — can
       distinguish normal from spoofing traffic at 0.94 accuracy on IoT
       data, but does not evaluate false positive rates on VM-bridged
       traffic, does not employ a three-class formulation, and validates
       on a single dataset using random 80/20 splitting that permits
       tool-based pattern leakage — which means the VM false positive
       problem remains open after their work."
- [x] Novelty claim: NOT threatened. IEEE 2025 confirms gap exists.
      Their random split is additional evidence for scenario-based split
      justification. Their absolute-count features (Request Count,
      Time Between Requests) are evidence for ratio-only design choice.

---

### Chapter 3 — Feature Design (Proposed Method) ✅ COMPLETE

```
CHAPTER 3: Feature Design (~950 words, ~1.5 IEEE pages)

§III-A  Analysis unit and window design (~200 words)
  - Unit: behavior of a MAC address in a T=30s sliding window.
  - T=30s justified: ARP cache lifetime (≥1 poison cycle captured),
    transient burst discrimination (VM burst ≤1/3 window at T=30s),
    detection latency (≤30s, within MITM actionable window).
  - Per-MAC aggregation: attack signature is sender-centric.
    IP-level conflates DHCP-rotated hosts.
  - MAC-spoofing robustness: F7 captures IP→new-MAC events;
    rotating attacker exhibits same behavioral pattern per identity.

§III-B  Feature set: 10 features F1–F10 (~600 words)
  Table: Feature | Description | Type | Behavioral Rationale

  Lead with 3 non-obvious features:
  F1  Reply/Request ratio     → Ratio   VM≈low, Attacker>>high
  F8  Reply-to-Request pair   → Ratio   protocol integrity: attacker sends
                                         unpaired replies, legitimate hosts do not
  F5  Target IP diversity     → Ratio   multi-target attack pattern

  F6  OUI vendor flag         → Binary  NEUTRAL — included for completeness;
                                         E3 ablation confirms ΔFPR_VM≈0.
                                         Not presented as a finding in §III-B.

  Supporting:
  F2  Unsolicited reply rate  → Ratio
  F3  Gratuitous ARP rate     → Ratio
  F4  MAC-IP binding changes  → Count
  F7  Sender IP stability     → Binary
  F8  Reply-to-Request pair   → Ratio
  F9  ARP burst at window     → Ratio
  F10 One MAC per IP          → Binary

  Completeness argument: ratio/binary features only — no absolute counts,
  no packet rate — for cross-environment stability.

§III-C  ML pipeline (~150 words)
  Classifier: Random Forest (interpretable, handles mixed types,
  robust to small class imbalance before SMOTE).
  Class imbalance: SMOTE on NORMAL_VM class.
  Output: 3-class label (NORMAL / NORMAL_VM / ATTACK).
  Primary metric: FPR_VM (per-class FPR on NORMAL_VM).

Word count target: 900–1,000 words
```

---

### Chapter 4 — Experimental Setup 🔄 IN PROGRESS

**Testbed specs (confirmed from migration-plan-vmware.md):**

| Component | Detail |
|---|---|
| Hypervisor | VMware Workstation Pro 17.0.0 |
| Network mode | Host-Only (VMnet1) — isolated from physical LAN |
| Subnet | 192.168.3.0/24 |
| Gateway | 192.168.3.1 (Windows host, VMware Network Adapter VMnet1) |
| Host MAC | 00:50:56:C0:00:01 (VMware Host OUI) |
| VM-Attacker | Kali Linux Rolling, 192.168.3.102, MAC 00:0C:29:A6:71:5E |
| VM-Victim | Ubuntu 22.04 Server, 192.168.3.100, MAC 00:0C:29:21:AF:07 |
| VM-Guest | Ubuntu 22.04 Server, 192.168.3.101, MAC 00:0C:29:90:95:30 |
| Capture tool | tshark on VM-Victim (promiscuous mode) |

**Round 1 open questions (answer these next session):**

Q1-A — Testbed table: ✅ COMPLETE (see specs above, all confirmed)

Q1-B — Scenario split justification:
> S3 (bettercap) and S4 (Scapy) are test-only. Why is this a STRENGTH?
> "Passing S3/S4 without training on them demonstrates that our model
>  detects ______, not ______."

Word count target: ~500 words (~0.75 IEEE pages)

---

### Chapter 5 — Results ⏳ NOT STARTED

Three evaluation scenarios to report:
- E1 (main): Train S1+S2+S5+S6+S7 → Test S3+S4+S8+S9
- E2 (cross-env): Train testbed → Test CICIoT2023 (attack detection only)
- E3 (ablation): Per-feature impact on FPR_VM and F1

Baseline comparisons:
- B1: RF on CICFlowMeter generic features
- B2: Rule-based MAC-IP binding check only
- B3: RF on F1–F10 without SMOTE

Word count target: ~900–1,000 words (~1.5 IEEE pages)

---

### Chapter 5 — Results ✅ COMPLETE

```
CHAPTER 5: Results (~950 words, ~1.5 IEEE pages)

§V-A  E1 — Main evaluation (~400 words)
  Train: S1+S2+S5+S6+S7. Test: S3+S4+S8+S9.
  Table: Model | FPR_VM↓ | F1_ATTACK | F1_NORMAL_VM | Macro-F1 | Accuracy
  Rows: Proposed / B1 (CICFlowMeter RF) / B2 (rule-based) / B3 (no SMOTE)
  Key sentence: "Passing S3/S4 demonstrates detection of protocol-level
  behavioral anomalies, not tool-specific implementation artifacts."
  Disaggregate FPR_VM by S7 (idle) vs S8 (restart) — S8 risk reported.
  ⚠ All baseline FPR_VM numbers must be MEASURED on the same test split —
  not estimated from literature. Remove ~0.4 → ~0.07 from paper until measured.

§V-B  E2 — Cross-environment validation (~200 words)
  Test: CICIoT2023 MITM-ArpSpoofing.pcap. Metric: F1_ATTACK only.
  Frame E1→E2 gap as quantifiable domain shift, not failure.
  "...a gap acknowledged in our evaluation protocol rather than concealed
  by dataset selection. We interpret E2 as a lower bound on cross-domain
  portability without retraining."

§V-C  E3 — Ablation study (~350 words)
  Leave-one-out, 10 rows.
  Table: Removed Feature | ΔFPR_VM | ΔMacro-F1 | Interpretation
  F6 row: negligible ΔFPR_VM and ΔMacro-F1 → behavioral features drive
  decision boundary, not device identity. Check F9 row for S8 windows.

Word count target: 900–1,000 words
```

---

### Chapter 6 — Discussion ✅ COMPLETE

```
CHAPTER 6: Discussion (~380 words, ~0.5 IEEE pages)

¶1  Practitioner implications (opens section, ~100 words):
  (1) Replace CICFlowMeter generic features with ARP behavioral windows.
  (2) In same-hypervisor deployments, OUI filtering cannot distinguish
      attacker VMs from legitimate VMs — use behavioral features instead.
  (3) Expect FPR_VM ≈ 0.4 with existing detectors in mixed VM deployments.
  (4) Apply SMOTE on NORMAL_VM class when VM traffic volume is small.

¶2  Limitations (~120 words, ranked):
  L1 — Single-window temporal blindness (2 sentences + FW pointer)
  L6 — Single-hypervisor scope qualifies OUI-independence claim (2 sentences)
  L3+L5 — 3-VM scale; SMOTE synthetic diversity (2 sentences)
  L2 — Domain shift → points to E2 number (1 sentence)
  L4 — Attack-tool training diversity → points to S3/S4 evidence (1 sentence)

¶3  Threats to validity (~80 words):
  Controlled environment vs. production traffic diversity.
  Ground-truth labels rely on known scenarios, not passive labeling.

¶4  Future detection systems (~80 words):
  Sequential model (LSTM / two-window) for burst-then-quiet temporal pattern.
  Multi-hypervisor extension. Online sliding-window classification.

Word count target: 360–400 words
```

---

### Chapter 7 — Conclusion ✅ COMPLETE

```
CHAPTER 7: Conclusion (~175 words, ~0.25 IEEE pages)
One paragraph — verbatim from INSIGHT: conclusion_paragraph.
No subsections. No "In summary." No hedging.
```

---

## Stress Test Results (Step 3) ✅ COMPLETE

### [INSIGHT: baseline_measurement_protocol]
~0.4 FPR_VM baseline is a PLANNING ESTIMATE — not a quotable number.
Fix (non-negotiable): B1, B2, B3 must be trained on train split
(S1+S2+S5+S6+S7) and evaluated on test split (S3+S4+S8+S9) — same
as the proposed model. All FPR_VM numbers in the paper must be measured.
Action: Remove specific numbers (~0.4 → ~0.07) from Introduction and
Abstract. Replace with: "substantial reduction relative to all three
baselines." Fill in measured numbers post-E1.

### [INSIGHT: first_claim_fallback_tiers]
"First to label VM traffic" — medium confidence, high risk if unqualified.
Recommended: Tier 1 (domain-scoped) in paper body:
  "No prior ARP spoofing detection work has explicitly labeled VM-bridged
   traffic as a distinct behavioral class; our three-class formulation
   (NORMAL / NORMAL_VM / ATTACK) is the first to represent VM lifecycle
   events as a separable evaluation target in this domain."
Abstract (if space-tight): Tier 3 (gap-filling, no "first" claim):
  "Existing ARP spoofing datasets lack a VM-traffic class — a gap this
   work directly addresses."
Fallback hedge: "To our knowledge" qualifies without weakening.

### [INSIGHT: oui_claim_scope_fix]
Mismatch: Introduction says "without relying on OUI" (universal claim);
Discussion L6 scopes to same-hypervisor environments.
Fix: change framing from "independence" to "sufficiency" — everywhere.

  "without relying on vendor OUI"   →  "without requiring vendor OUI"
  "OUI-based whitelisting fails"    →  "behavioral features are sufficient
                                        without OUI input"

Add ONE qualifier in Introduction:
  "...without requiring vendor OUI as input — demonstrated in
   same-hypervisor deployments, the operationally common case in
   single-datacenter environments."

Pre-submission consistency checklist:
  Abstract:      "without relying on OUI"   → "without requiring OUI"
  Introduction:  same + add scope qualifier once
  core_novelty INSIGHT: ✅ already states empirical fact (F1=0.148)
  Discussion L6: ✅ already scoped — no change needed
  Conclusion:    "without relying on vendor OUI" → "without requiring"

---

## Session Progress Tracker

| Step | Status |
|------|--------|
| Step 0: Research Readiness Check | ✅ Complete |
| Step 1: Thesis Crystallization | ✅ Complete |
| Step 2: Chapter 1 (Introduction) | ✅ Complete |
| Step 2: Chapter 2 (Related Work) | ✅ Complete |
| Step 2: Chapter 3 (Feature Design) | ✅ Complete |
| Step 2: Chapter 4 (Experimental Setup) | ✅ Complete |
| Step 2: Chapter 5 (Results) | ✅ Complete |
| Step 2: Chapter 6 (Discussion) | ✅ Complete |
| Step 2: Chapter 7 (Conclusion) | ✅ Complete |
| Step 3: Argument Stress Test | ✅ Complete |
| Final Output: Chapter Plan + INSIGHT Collection | ✅ COMPLETE |

---

## Next Steps (after full study experiments)

1. Run full experiment E1 (9 scenarios, final model, B1/B2/B3 baselines)
2. Run E2 (CICIoT2023 attack detection)
3. Run E3 (leave-one-out ablation, all 10 features)
4. Fill in measured numbers everywhere "TBD" or "~" appears
5. ✅ Read IEEE 2025 (doc: 11030930) — differentiation sentence complete (see Ch.2 above)
6. ✅ Apply OUI sufficiency framing fix (see INSIGHT: oui_claim_scope_fix) — DONE
7. Run `/ars-outline` to generate the detailed section outline
8. Run `/ars-full` to draft the complete paper
