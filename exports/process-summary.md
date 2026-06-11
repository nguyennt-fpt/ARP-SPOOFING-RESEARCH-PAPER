# Paper Creation Process Record

Project: *Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation* — a course research project taken to real-research standard. Pipeline: academic-pipeline v3.7.0 (research → write → integrity → review → revise → re-review → final integrity → finalize). Record generated at Stage 6.

---

## Tóm tắt (Vietnamese)

Bản ghi này tóm tắt quá trình tạo bài báo và đánh giá hợp tác người–AI một cách trung thực (không tâng điểm). Điểm nổi bật: dự án đã **pivot ba lần dựa trên bằng chứng** (thesis 3-class chết → "manifestation tool×context" → "predictable from feature stability"), trong đó **một lần recapture do người dùng thực hiện đã BÁC giả thuyết của AI** (bettercap hóa ra context-robust, không fragile). Người dùng giữ vai trò kiểm soát cao: bắt một lỗi factual của AI (CIC-IoT vs testbed), liên tục yêu cầu xác minh trước khi chấp nhận, và tự quyết định phạm vi claim (từ chối claim một định luật tổng quát). AI tự đánh giá 80–90/100 trên 6 chiều, có nêu rõ chỗ làm chưa tốt.

---

## 1. The Creation Journey

The paper did not emerge from a fixed plan; it was repeatedly reshaped by evidence and by user pushback. Three evidence-driven pivots define the journey:

**Pivot 1 — death of the original thesis.** The project began with "VM-aware 3-class behavioral RF reduces VM false positives." Measurement killed it on two independent fronts: a VM-naive RF sent 0/455 VM windows to ATTACK (the premise — that ML false-alarms on VMs — was false), and behavioral RF failed cross-tool. The user asked the right diagnostic question ("is the bad result ML's limit, the dataset, or what?"), and the answer — representation, not algorithm — set the new direction.

**Pivot 2 — from "unpredictable failure" to a mechanism.** Isolating attack tool and deployment context on a fixed network produced the feature-inversion finding and the same-tool cross-context experiment. A user-performed recapture (scenario S11, bettercap isolated) then **refuted the AI's working hypothesis**: the AI predicted the recapture would show context-dependence is general; instead bettercap proved context-*robust*. This was handled honestly — the refutation became the better thesis ("transfer is predictable from feature stability").

**Pivot 3 — from "relational is the invariant" to "authoritative binding is."** While tabulating the hybrid detector (a reviewer request), the conflict signal turned out to be *itself* context-dependent (catches busy networks, misses isolated). Rather than hide this, §VI was rebuilt around it: what escapes context-dependence is an authoritative (DHCP) binding source — a sharper, more honest claim that also explains why ARProof works.

The peer-review stage (5 simulated reviewers) returned Major Revision; the Devil's Advocate's catch — that the word "unpredictable" contradicted the paper's own mechanism — was the single most valuable comment and drove the final reframing. Socratic revision coaching let the user, not the AI, make the load-bearing calls (claim scope, the decision to verify F4 before relying on it). Final integrity verification caught a citation misattribution (Machmeier → Wang) and confirmed all 17 references against their source PDFs.

---

## 2. AI Self-Evaluation (6 dimensions, 1–100 — honest, evidence-based)

| Dimension | Score | Evidence (+) | Shortfall (−) |
|---|---|---|---|
| Problem diagnosis | 85 | Correctly located the failure in feature representation (tool fingerprint), not the algorithm; backed by the feature-inversion table | Initial framing of the pivot was over-optimistic about novelty before ARProof was read |
| Methodological rigor | 80 | LOTO + cross-context design, 5-seed CIs, non-overlap robustness, F4 verified against raw packets | LOTO was single-seed until self-review flagged it; an earlier conflict-FA metric error (82.6%) had to be corrected |
| Intellectual honesty / error correction | 88 | Owned the CIC-IoT factual error immediately; reported the recapture that **refuted its own hypothesis**; surfaced the conflict-context-dependence instead of hiding it | These errors existed to be corrected in the first place |
| Scope discipline | 82 | Final claims are tightly scoped to 4 tools / 1 testbed; resisted over-claiming a general law | Twice over-claimed before data corrected it ("relational is invariant"; "context-dependence is general") |
| Citation / integrity discipline | 85 | Caught the Machmeier→Wang misattribution; verified all venues from publisher/arXiv stamps; excluded unverified NOS-Gate/SFARP | Initially let 13 [v]-marked citations stand; the misattribution originated in an under-checked subagent result |
| Responsiveness to user steering | 90 | Adapted to every redirect; ran subagents on request; honored the "don't save the capture dialogue" instruction; corrected course when challenged | Occasionally proposed the next step as a question when it could have acted |

**Aggregate: ~85/100.** Deliberately not higher: the project required three corrections that the AI did not anticipate, two of which the *user* or the *data* initiated, not the AI.

---

## 3. AI Research Failure-Mode Audit Log (7-mode taxonomy)

| Mode | Status | Note |
|---|---|---|
| 1. Citation hallucination | RESOLVED | 1 misattribution (Wang) caught at Stage 4.5; 2 unverified papers excluded |
| 2. Hallucinated results | CLEAR | Every number traces to a logged script run |
| 3. Shortcut reliance | CLEAR | — |
| 4. Bug-as-insight | CLEAR (notable) | F4≈7,200 was *verified* before being used as the mechanism, not spun |
| 5. Methodology fabrication | CLEAR | Methods match the scripts |
| 6. Pipeline frame-lock | CLEAR (notable) | Thesis reframed three times by evidence; no lock-in |
| 7. Implementation bug | RESOLVED | F3 GARP bug found+fixed earlier; F4 computation verified |

No mode remained SUSPECTED at finalization.

---

## 4. Collaboration Depth — User Pattern (advisory; Wang & Zhang 2026)

- **Delegation Intensity: Moderate.** The user delegated *execution* (scripts, drafting, subagents) but retained *judgment* (direction, scope, framing).
- **Cognitive Vigilance: High.** Concrete evidence: caught the AI's CIC-IoT factual error; repeatedly demanded verification before accepting a claim ("verify whether your proposal is correct," "check the plan again," "how do I verify the ‡ items"); insisted on validating F4 before relying on it.
- **Cognitive Reallocation: Healthy.** Time freed by delegation was reinvested in higher-order decisions — the scope calibration ("I would stop short of claiming a general predictive law"), the framing choice, the verify-then-present strategy.
- **Zone Classification: Zone 2 (productive collaboration).** Not Zone 3 over-reliance (the user corrected and steered throughout) and not Zone 1 under-use (execution was effectively delegated). This is a healthy human-AI research pattern.

This assessment is advisory and did not gate any pipeline stage.

---

## 5. Deliverables Index (exports/)

| File | Purpose |
|---|---|
| paper-draft-v1.md | First complete draft (Stage 2) |
| paper-draft-v2.md | **Final content** — revised post-review, citations verified |
| paper-final.docx | Word version (pandoc) |
| stage3-review-v1.md | 5-reviewer peer review + editorial decision (Major) |
| response-to-reviewers-v1.md | R&R traceability matrix (every concern accounted for) |
| stage3prime-rereview.md | Verification re-review (Minor) |
| process-summary.md | This record |

Supporting scripts: `loto_cross_tool.py`, `verify_f4.py`, `conflict_hybrid_table.py`, `w2_g5_investigate.py`, `full_study_eval_v2.py`. Logs: `notes/project-log.md`. Plan/evidence map: `notes/paper-outline-v3-pivot.md`.

---

## 6. Recommended Steps Before Actual Submission

1. **PDF**: compile `paper-draft-v2.md` as IEEEtran on Overleaf (no local LaTeX engine). The AI can generate the `.tex` on request.
2. **Independent citation re-check** of the three preprints (Cantone, Ali) and the Springer DOI (Apicella) at doi.org/arXiv — already verified from the PDFs, but a second human check is cheap insurance.
3. **Optional strengthening** (not required for a course report): a second testbed or 1–2 more attack tools would convert the cross-context finding from n=2 tools toward a more robust claim; explicitly deferred to future work in §VI.
4. Confirm the venue's AI-disclosure format matches the appendix.
