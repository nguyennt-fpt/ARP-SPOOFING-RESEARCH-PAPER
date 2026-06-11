# Stage 3' — Verification Re-Review (academic-paper-reviewer, re-review mode)

Verifies v2 against the Stage 3 Revision Roadmap. Agents: field_analyst + EIC + editorial_synthesizer. Each concern independently checked against the revised manuscript (not rubber-stamped).

## R&R Traceability Matrix

| # | Concern | Author claim | Verified in v2? | Verdict |
|---|---|---|---|---|
| P0-1 | "unpredictable" contradicts mechanism | Reframed to "predictable from feature stability" | Title, Abstract, §I-C3, §V-D, §VI, §VII all consistently reframed | ✅ Resolved |
| P0-2 | meta-claim from single testbed | Scoped into the claim | §IV variance caveat, §VI-L1, §VII; "among tools studied" in §V-D | ✅ Resolved |
| P0-3 | bettercap = F4 artifact? | Verified F4 genuine; volumetric disclosed; intrinsic-vs-reactive | §V-D with 333/s, 255-IP, F4≈0.72×pkts figures | ✅ Resolved (and strengthened) |
| P1-4 | tabulate VM/conflict/hybrid | All three tabulated | §V-E (hybrid), §V-F (VM); surfaced new honest finding | ✅ Resolved + exceeded |
| P1-5 | prior-work protocol table | Added | §II Table I | ✅ Resolved |
| P1-6 | per-cell CIs / variance type | Clarified model vs testbed variance | §IV, §V-C | ✅ Resolved |
| P1-7 | arpspoof instability | Demoted to sensitivity note | §V-B note, §VI-L2 | ✅ Resolved |
| P2-8 | causal/invariant link | Added | §VI | ✅ Resolved |
| P2-9 | depth + [v] citations | §II/§V expanded; [v] → 4.5 | Throughout | ◐ Partial (citations deferred to 4.5) |
| P2-10 | scope "complementary" | Became authoritative-binding argument | §V-E, §VI | ✅ Resolved + strengthened |

## Notable: revision surfaced a new finding rather than hiding it
Tabulating the hybrid (P1-4) revealed the observed-ARP conflict signal is *also* context-dependent. The authors reported this and rebuilt §VI around it (authoritative DHCP binding is what escapes context-dependence). This is the opposite of Anti-Pattern #5 (silently dropping inconvenient results) and raises confidence in the revision's integrity.

## Residual issues (all MINOR)
1. **Table I entries** (prior-work accuracies/splits) are partly from abstracts/the citation audit; verify each against the source at Stage 4.5. (MINOR)
2. **13 references carry [v] markers** — venue/page confirmation outstanding; mandatory at Stage 4.5. (MINOR, gating for 4.5 not for decision)
3. **ARProof's robustness to context is cited, not demonstrated** (we do not reimplement DHCP anchoring). Honestly stated as such; acceptable, but a reviewer may want one sentence noting we infer this from ARProof's design. (MINOR)
4. Generality remains future work — acknowledged, not a defect.

## Decision: MINOR REVISION (→ proceed to Stage 4.5 Final Integrity)
The two Stage-3 MAJORs (thesis contradiction; external validity) and all P1 items are resolved; the bettercap concern was resolved by verification rather than assertion; no new MAJOR issues introduced. Per pipeline state machine, Minor → Stage 4.5 (no second revision round required). Remaining items are citation/source verification, which is exactly Stage 4.5's job.
