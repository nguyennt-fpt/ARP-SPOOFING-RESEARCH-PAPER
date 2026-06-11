# Response to Reviewers (Stage 4 → handed to Stage 3' re-review)

Manuscript: "Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation…" — v1 → v2.
Format: R (reviewer concern) → A (author response) → C (change + location). Every Stage 3 roadmap item is accounted for; none silently dropped.

## P0 — must fix

**P0-1 (DA, EIC, R3) — "brittle and unpredictable" contradicts the paper's own mechanism.**
- A: Agreed; this is the most valuable comment. Our §V-D mechanism *explains* the variation, so it is predictable, not a coin flip. We reframed the thesis to "predictable from feature-stability analysis, not from the tool label," scoped to the studied tools.
- C: Title, Abstract, §I contributions (now C3 "a predictive mechanism"), §V-D, §VI, §VII.

**P0-2 (DA, EIC, R1) — meta-claim about generalization drawn from a single testbed / 4 tools.**
- A: Accepted. We absorbed the external-validity boundary into the claim itself: the mechanism is stated as a hypothesis with first supporting evidence, scoped to this testbed and four tools.
- C: Abstract; §I closing; §IV ("seed intervals quantify model variance only…"); §VI Limitations (1); §VII. "No invariant feature class" → "none among the tools studied" (§V-D).

**P0-3 (DA) — bettercap robustness may be an F4 extraction artifact (F4 ≈ 7,200).**
- A: We verified F4 against the raw capture (`verify_f4.py`). It is genuine, not a bug: the attacker emits ~333 ARP/s claiming all 255 IPs of the /24, so F4 (consecutive psrc changes) ≈ 0.72 × packet count. We disclose that F4 behaves as a volume×coverage proxy here, and use this to *strengthen* the mechanism: bettercap's signature is intrinsic (blind full-subnet flooding, network-independent), which is why it is context-stable.
- C: §V-D new paragraph "Why bettercap is context-robust — and an honest reading of F4"; intrinsic-vs-reactive framing throughout §V-D/§VI.

## P1 — should fix

**P1-4 (R1, R2, R3) — tabulate VM premise + conflict detector; run and tabulate the hybrid.**
- A: Done. Tabulating the hybrid (as requested) surfaced a new, honest finding: the observed-ARP conflict signal is *also* context-dependent (catches busy, misses isolated), so neither paradigm is context-invariant. We report this rather than hide it.
- C: §V-E (conflict + hybrid table, FA, two caveats); §V-F (VM table: B2 24.8%, B4 0/455). New scripts `conflict_hybrid_table.py`.

**P1-5 (R2) — back the "prior work all uses random/single-source splits" claim with a table.**
- A: Added.
- C: §II Table I (work × source × split × #tools × reported).

**P1-6 (R1) — per-cell CIs; clarify 5-seed CIs are model variance, not testbed variance.**
- A: Clarified explicitly; noted small per-cell counts.
- C: §IV ("dominant uncertainty is the single testbed… no such interval captures"); §V-C precision caveat.

**P1-7 (R1) — arpspoof per-tool recall 0.099±0.198 too unstable to headline.**
- A: Agreed; demoted to a sensitivity observation with the cross-configuration values shown.
- C: §V-B "Note on arpspoof" (0.099 / 0.198 / 0.00 across configs); §VI Limitations (2).

## P2 — nice to have

**P2-8 (R3) — connect feature-stability→transfer to invariant/causal-feature literature.** C: §VI closing paragraph.
**P2-9 (EIC) — expand §II/§V depth; fix [v] citations.** C: §II (Table I + protocol discussion) and §V (now 7 subsections) expanded; the 16-entry reference list stands, [v] venue/page confirmation scheduled for Stage 4.5.
**P2-10 (R2) — scope "complementary to relational detection."** C: Resolved by P1-4's finding — reframed in §VI as the authoritative-(DHCP)-binding argument; the conflict rule is explicitly labeled simplified, not an ARProof reimplementation.

## Devil's Advocate — explicit status
- Thesis contradiction → reframed (P0-1). External validity → scoped (P0-2). Bettercap artifact → verified + reframed (P0-3). "No invariant class" → softened (§V-D). Low-rate n=1 → stated limitation (§VI-5). No CRITICAL findings were raised; the two MAJORs are addressed above.

## Unresolved / acknowledged limitations (carried forward, not hidden)
- Single testbed / 4 tools — scoped into the claim, not eliminated (needs more testbeds; future work).
- Low-rate ARP spoofing defeats all detectors — stated as an open problem, not solved.
- arpspoof-isolated falls in both detectors' blind spot — reported honestly in §V-E.
