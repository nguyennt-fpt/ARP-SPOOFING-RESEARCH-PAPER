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
3. Check `papers/detection/` and `papers/datasets/` for any PDF files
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
papers/detection/   ← PDF papers about detection methods
papers/datasets/    ← PDF papers about network datasets
notes/              ← Research notes and session summaries
exports/            ← Paper comparisons, draft sections, final outputs
ARS-GUIDE.md        ← Full guide for using the ARS plugin (read this for command details)
USAGE.md            ← Manual prompt examples for common tasks
```

## Research Progress Tracking

Update this section manually after each work session.

**Current status:** Not started
**Method decided:** (not yet)
**Dataset decided:** (not yet)
**Papers collected:** 0
**Sections drafted:** none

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
