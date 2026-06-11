# Research Project: AI-based ARP Spoofing Detection in LAN

## Project Overview

This is a scientific research project investigating the use of AI/ML techniques to detect ARP Spoofing attacks in Local Area Networks (LAN). The goal is to produce an academic paper suitable for IEEE/ACM publication.

## Research Topic

**Title (draft):** AI-Based Detection of ARP Spoofing Attacks in LAN Environments Using Machine Learning

**Core problem:** ARP Spoofing (ARP Cache Poisoning) is a Layer-2 attack that enables Man-in-the-Middle (MITM) attacks. Existing rule-based detection methods are limited. This research explores AI/ML approaches for more robust detection.

## Session Start Protocol

At the start of every session, do the following automatically:
1. Check `notes/` for any existing session notes or paper summaries
2. Check `exports/` for any existing drafts or comparison tables
3. Check `reference_papers/` for any PDF/TXT reference papers (this is the primary paper storage directory)
4. Report what you find: "I found X notes, Y papers, Z exports" so the user knows the current state

## Available Tools (Academic Research Skills Plugin)

The `academic-research-skills` plugin is installed in this project (see `.claude/settings.json`).
Use these slash commands — they are more powerful than manual prompts for structured tasks:

| Command | When to use |
|---|---|
| `/ars-plan` | Start of project — plan paper structure via Socratic dialogue |
| `/ars-outline` | After planning — generate detailed outline + evidence map |
| `/ars-lit-review [topic]` | Find and synthesize literature on a specific topic |
| `/ars-full` | Run the full pipeline: research → write → review → revise → finalize |
| `/ars-revision-coach` | Analyze reviewer comments → Revision Roadmap |
| `/ars-revision` | Revise draft based on reviewer comments |
| `/ars-abstract` | Write bilingual abstract (English + Vietnamese) + keywords |
| `/ars-citation-check` | Check all citations for errors and hallucinations |
| `/ars-format-convert` | Convert paper to LaTeX / DOCX / Markdown |
| `/ars-disclosure IEEE` | Generate AI-usage disclosure statement for IEEE |

**When NOT to use slash commands:** for quick questions, single-paper summaries, short text improvements — use plain prompts instead.

## Your Role as Research Assistant

When working in this project, you are a scientific research assistant. You help with:
- Searching for and summarizing academic papers on ARP Spoofing detection
- Extracting key information from papers (method, dataset, results, contributions, limitations)
- Writing paper sections in academic English (IEEE style)
- Comparing detection methods and datasets
- Identifying research gaps
- Running ARS pipeline tasks when appropriate (see Available Tools above)

## Key Research Areas to Focus On

- ARP Spoofing / ARP Cache Poisoning detection methods
- Network Intrusion Detection Systems (NIDS)
- ML methods: Random Forest, SVM, LSTM, CNN, Autoencoder, Isolation Forest, GNN
- Relevant datasets: CICIDS2017, CICIDS2018, NSL-KDD, KDD Cup 99, NF-UQ-NIDS
- Packet features: ARP request/reply ratio, MAC-IP binding consistency, broadcast rate

## Directory Structure

```
reference_papers/   ← PRIMARY: all reference PDFs and extracted TXTs (ARP spoofing, ML, NIDS)
notes/              ← Research notes and session summaries
exports/            ← Paper comparisons, draft sections, final outputs
ARS-GUIDE.md        ← Full guide for using the ARS plugin (read this for command details)
USAGE.md            ← Manual prompt examples for common tasks
```

## Research Progress Tracking

Update this section manually after each work session.

**Current status (2026-06-11):** PIVOTED. Original 3-class "VM-aware RF reduces VM false positives" thesis is DEAD (B4=0/455 VM→ATTACK refuted the premise; behavioral RF fails cross-tool). Validity experiments done; ready to write under **Framing A**.
**Thesis (Framing A — chosen):** behavioral ARP-spoofing features encode the attack's MANIFESTATION (tool × deployment context), not an invariant → leakage-free evaluation reveals poor generalization. Headline rests on robust experiments; per-tool recall is supporting-only (unstable). Plan + evidence map: `notes/paper-outline-v3-pivot.md`.
**Method:** binary ATTACK-vs-benign RF; leave-one-tool-out (4 true tools) + same-tool cross-context + network binding-conflict detector as complement. Positioned vs ARProof (JNCA 2026) which did cross-DATASET, not cross-TOOL/context.
**Dataset:** VMware testbed, 2578 windows (S1–S11, step=10) + features_step30.csv (non-overlap robustness). S11 (bettercap isolated) captured 2026-06-11.
**Papers collected:** 26 (in `reference_papers/`; pivot-related list in `reference_papers/_pivot_related_work.md`).
**Paper status:** DRAFTED + reviewed. Full ARS pipeline run (write→integrity→5-reviewer review→revise→re-review→final integrity→process summary). Final content = `exports/paper-draft-v2.md` (+ paper-final.docx). All 17 citations verified vs source PDFs. Remaining: PDF via IEEEtran on Overleaf (no local LaTeX engine). Review trail + process record in `exports/`.

**Key measured results (Framing A, refined post-S11):** generalization is brittle & UNPREDICTABLE across tool AND context (behavioral features ≠ invariant). Generalizes only when a tool's discriminative feature is stable across the shift.
- Leakage: random-split RF 0.999 / KNN 0.998 vs structured collapse → self-contained "reproduce-then-break".
- Cross-context (same tool): arpspoof FRAGILE (isolated→busy 0.025, reverse 0.004) because its signal f2 is context-volatile; bettercap ROBUST (1.000/1.000) because its signal is context-stable. in-sample 1.000.
- Cross-tool [A]: scapy 1.00 (rate), bettercap 0.99 (relational), arpspoof 0.099±0.198 (unstable), lowslow 0.012 (low-rate floor).
- Feature class [D]: rate↔flood (scapy), relational↔conflict (bettercap); neither universal (relational blind to fake-OUI; rate blind to bettercap). lowslow defeats both.
- Premise (§VI remark): VM→ATTACK = 0/455 ML (B4) vs 24.8% rule-based (B2).
- Full history: notes/project-log.md. Scripts: loto_cross_tool.py, w2_g5_investigate.py, full_study_eval_v2.py.

<!-- Update the above after each session -->

## Output Guidelines

- Always respond in English
- Use academic writing style (IEEE conference paper standard)
- When summarizing papers: include Problem, Method, Dataset, Results, Limitations
- When comparing papers: use markdown tables
- When writing paper sections: match IEEE formatting conventions
- Save summaries to notes/ directory when asked
- Never fabricate citations — only reference papers you have actually read
- When a task is complex (full pipeline, lit review, outline), suggest the appropriate ARS command
