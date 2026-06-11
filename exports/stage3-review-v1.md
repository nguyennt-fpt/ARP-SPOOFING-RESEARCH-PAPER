# Stage 3 — Peer Review Package (academic-paper-reviewer, full mode)

Paper: `exports/paper-draft-v1.md` — "Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation, Not Its Invariant."
Venue target: B-tier measurement/reproducibility. Date: 2026-06-11.

## Phase 0 — Reviewer configuration
- **EIC** — editor, applied-security/measurement venue (Computers & Security / IEEE Access tier). Judges fit, originality, significance.
- **R1 (Methodology)** — ML evaluation-methodology specialist (leakage, CV design, sample size, statistical validity, reproducibility).
- **R2 (Domain)** — ARP/LAN security + NIDS researcher (literature, positioning vs ARProof/DAI, feature design).
- **R3 (Perspective)** — ML generalization / distribution-shift researcher (deployment impact, cross-disciplinary links).
- **DA (Devil's Advocate)** — challenges the core thesis.

---

## Phase 1 — Reviews

### EIC
**Summary.** A clean, honest measurement study with a genuinely useful negative/methodological result. Fits a measurement or reproducibility track well; not a flagship contribution, and the authors say so. Originality is *incremental but real*: the leakage critique (Arp, Apruzzese) and binding detection (ARProof) are prior art, but the **isolation of the attack-tool and deployment-context axes on a fixed network**, plus the **feature-level mechanism**, are not in the ARP literature.
**Strengths.** Self-aware positioning; reproducible pipeline; the random-split (0.999) vs structured-collapse contrast on the *same* data (§V-A/B) is a compelling, self-contained leakage demonstration.
**Weaknesses.** (1) Depth/length: ~2,800 words; §II and §V are thin for a full paper. (2) The headline word "unpredictable" sits uneasily with the paper's own mechanism (see DA). (3) External validity: a meta-claim *about generalization* from a single testbed needs explicit hedging.
**Recommendation: Major Revision.**

### R1 — Methodology
**Strengths.** Strong hygiene relative to the subfield: 5 seeds with mean±std, Wilson CIs, a non-overlapping step=30 replication, an explicit effective-sample-size caveat (n_eff≈n/3), and a label-contamination sensitivity check (FA=0.000). The leave-one-tool-out design is the right instrument for the question.
**Weaknesses (what / where / fix).**
- *arpspoof per-tool recall 0.099±0.198* (§V-B) is too unstable to report as a result. **Fix:** either drop it from the headline table or add an ablation showing the instability is driven by benign-set sampling (you already observed 0.198 vs 0.099 across configs) and report it explicitly as a sensitivity finding.
- *Uncertainty is under-specified.* 5-seed CIs quantify **model** variance; the dominant uncertainty here is the **single testbed**, which no CI captures. **Fix:** state this plainly; do not let Wilson intervals imply population-level precision.
- *Small per-cell n.* S11=53 and lowslow=85 attack windows (§V-C/E). **Fix:** report per-cell CIs in the context (§V-C) and feature-class (§V-D) tables, not only in §V-B.
- *Untabulated results.* The VM premise (0/455, 24.8%) and the conflict-detector (per-scenario recall, 0 FA) appear only in prose (§VI / §V-D). **Fix:** add a results table (or appendix) so they are auditable.
**Recommendation: Major Revision.**

### R2 — Domain (ARP / NIDS)
**Strengths.** Positioning vs ARProof, Jeong/ASD, and DAI is accurate and fair; the feature set (F1–F10) is standard and defensible; linking the forged-OUI gap to ARProof's stated Limitation #3 is a nice, precise touch.
**Weaknesses.**
- *The "complementary to relational detection" claim is asserted, not demonstrated.* The binding-conflict detector is a **simplified window-level rule**, not ARProof's DHCP-anchored method (the paper admits this). **Fix:** scope the claim to "a simplified conflict signal," or implement a closer relational baseline before claiming complementarity.
- *The central empirical claim about prior work — that ARP-ML papers all use random/single-source splits — is currently only asserted (§II).* **Fix:** add a compact comparison table (paper × dataset × split type × #attack sources) over the corpus; this is one of the paper's strongest evidence points and should be shown, not stated.
- *Low-rate "open problem" is not situated.* **Fix:** cite adjacent stealthy/low-rate detection work (even non-ARP) so the gap is positioned.
**Recommendation: Major Revision.**

### R3 — Perspective (ML generalization / deployment)
**Strengths.** The "manifestation" framing connects naturally to distribution-shift/domain-generalization thinking; the practitioner takeaway (don't rely on behavioral ML; prefer relational/binding) is clear and actionable for operators/BSPs.
**Weaknesses.**
- *The deployment recommendation would be far stronger if the hybrid (RF ∨ conflict) were actually run and tabulated* — coverage per scenario, with its blind spots. The paper argues complementarity but never shows the combined detector. **Fix:** run and tabulate the hybrid; you have the data.
- *Missing conceptual link.* "Transfer is governed by feature stability" echoes invariant-risk-minimization / causal-feature ideas. **Fix:** one or two sentences would broaden impact.
- *Real-LAN generalizability* (WiFi, many devices, churn) is only a limitation line. **Fix:** acknowledge more concretely as future work.
**Recommendation: Minor-to-Major Revision.**

### Devil's Advocate
**Strongest counter-argument.** The paper's headline — generalization is "brittle and **unpredictable**" — is contradicted by the paper's own mechanism. §V-D shows transfer is governed by whether the tool's discriminative feature is *context-stable*, and that stability is *measurable from the feature distributions the paper already reports*. If you can explain (and the paper does) *why* arpspoof fails and bettercap survives, then transfer is **predictable a priori from feature-stability analysis** — not a coin-flip. The "unpredictable" framing actively *undercuts the paper's best result*. The stronger, more novel, and more defensible claim is: **"behavioral transfer is predictable from feature-stability analysis; the tool label alone is not sufficient."** Reframe accordingly.

**Issue list.**
- **MAJOR** (core claim): "unpredictable" vs. the paper's own predictive mechanism (above). Reframe.
- **MAJOR** (external validity): a meta-claim *about generalization failure* is drawn from a single testbed with 4 tools — the conclusion could itself fail to generalize. The paper is, with some irony, generalizing from a sample it argues is too small to generalize from. Needs explicit, prominent hedging.
- **MAJOR** (alternative explanation): bettercap's context-robustness may be a testbed artifact. Its F4 ≈ 7,200 (in-window binding-change count) is an extreme outlier that likely reflects how bettercap floods in *this* setup; "context-robust" may be a property of this testbed's bettercap, not bettercap in general. Investigate or qualify.
- **MINOR**: "no single feature class is invariant" cannot be established from 4 tools / 2 mechanism families; it is "no invariant class *among the tools studied*."
- **MINOR**: "low-rate defeats all" rests on a single low-rate scenario (S10, n=1).

**Observations (non-defects).** The leakage demonstration and the same-tool cross-context experiment are genuinely strong and clean; the candor about limitations is above the subfield norm.

**CRITICAL findings: NONE.** (No fabrication, no fatal flaw.) Two MAJORs gate against Accept.

---

## Phase 2 — Editorial Decision

**Decision: MAJOR REVISION.**

**Consensus across reviewers:** (a) the controlled design and reporting hygiene are genuine strengths; (b) the core contribution is real but scope-limited; (c) the thesis wording must be reframed to match the paper's own mechanism; (d) the single-testbed meta-claim needs hedging; (e) several existing results must be tabulated; (f) the complementarity claim must be scoped or substantiated.
**Disagreement:** R3 leans Minor; EIC/R1/R2/DA say Major. The DA's thesis-contradiction is pivotal and shared in substance by EIC → **Major**.

### Revision Roadmap (prioritized)

**P0 — must fix (blocks acceptance):**
1. **Reframe the thesis** from "brittle and unpredictable" to "predictable from feature-stability analysis, not from the tool label." Resolve the internal contradiction with §V-D. (DA, EIC, R3)
2. **Hedge the meta-generalization claim**: scope conclusions explicitly to "this testbed, these 4 tools"; soften "no invariant feature class" → "no invariant class among the tools studied." (DA, EIC, R1)
3. **Address the bettercap-robustness alternative explanation** (F4 outlier as possible artifact): investigate briefly or qualify the claim. (DA)

**P1 — should fix:**
4. **Tabulate** the VM-premise numbers (B4 0/455, B2 24.8%) and the conflict-detector results; **run and tabulate the hybrid (RF ∨ conflict)** coverage. (R1, R2, R3)
5. **Add the prior-ARP-ML evaluation-protocol comparison table** (paper × dataset × split × #sources) to substantiate the §II claim. (R2)
6. **Report per-cell CIs** for §V-C/§V-D (small n: S11=53, lowslow=85); clarify 5-seed CIs = model variance, not testbed variance. (R1)
7. **Resolve arpspoof per-tool recall**: drop from headline or add the benign-sampling sensitivity ablation. (R1)

**P2 — nice to have:**
8. Connect "feature stability → transfer" to invariant/causal-feature literature. (R3)
9. Expand §II/§V for depth; fix the 13 [v] citations (deferred to Stage 4.5 final integrity). (EIC)
10. Scope or substantiate "complementary to relational detection" given the conflict detector is simplified, not an ARProof reimplementation. (R2)

**Note for revision:** every P0/P1 item is reframing, hedging, or tabulating *existing* data — except 4 (hybrid run, data already available) and 3 (a short check). No new data collection is required.
