# Usage Guide — ARP Spoofing Research

For ARS plugin slash commands, see [ARS-GUIDE.md](ARS-GUIDE.md).
This file covers manual prompts for quick everyday tasks.

---

## Quick Tasks (use plain prompts, not slash commands)

### Search for papers online

```
Search for recent papers (2022–2025) on ARP Spoofing detection using machine learning.
For each paper: title, authors, year, venue, method, dataset, key result.
```

```
Find papers that use CICIDS2017 for ARP or MITM attack detection.
List title, authors, year, and main ML method used.
```

```
What are the key differences between CICIDS2017, CICIDS2018, and NSL-KDD
for network intrusion detection research?
```

### Read and summarize a single PDF

Drop the PDF into `papers/detection/` or `papers/datasets/`, then:

```
Read papers/detection/FILENAME.pdf and summarize:
- Problem: what problem does it solve?
- Method: what ML/DL technique is used?
- Dataset: what data, how many samples, train/test split?
- Results: accuracy, precision, recall, F1-score, AUC?
- Limitations: what are the weaknesses?
- Relevance: how does this relate to ARP Spoofing detection?
Save to notes/FILENAME-summary.md
```

### Extract specific information from a paper

```
Read papers/detection/FILENAME.pdf
What network packet features does this paper use?
Does it handle class imbalance? What technique?
What is the false positive rate?
```

### Compare multiple papers

```
Read all PDFs in papers/detection/ and create a comparison table:
| Paper | Year | Method | Dataset | Accuracy | F1 | Key Contribution |
Save to exports/methods-comparison.md
```

```
Read papers/detection/paper1.pdf and papers/detection/paper2.pdf
Compare: which is better for real-time detection and why?
```

### Find research gaps

```
Read all papers in papers/detection/ and identify:
1. Most commonly used ML methods
2. Most commonly used datasets
3. Research gaps my paper could address
```

---

## Writing Paper Sections (manual prompts)

Use these when you want a quick draft without running the full ARS pipeline.
For a complete, reviewed paper use `/ars-full` instead.

### Introduction

```
Write an Introduction (~600 words) for an IEEE paper on ARP Spoofing detection.
Structure:
1. Why network security matters (hook)
2. What ARP Spoofing is and its impact on LAN
3. Why existing rule-based methods are insufficient
4. My proposed approach: [describe your method]
5. Contributions (3–4 bullet points)
6. Paper organization paragraph
```

### Related Work

```
Read all PDFs in papers/detection/ then write a Related Work section (~700 words).
Organize by:
1. Rule-based and signature-based approaches
2. Machine learning approaches
3. Deep learning approaches
4. Anomaly detection approaches
End with how my work differs from existing approaches.
IEEE citation style: [1], [2], etc.
Save to exports/related-work-draft.md
```

### Methodology

```
Write a Methodology section for ARP Spoofing detection using [your method].
Subsections:
1. System Overview (with a brief architecture description)
2. Data Collection and Preprocessing
3. Feature Extraction (ARP packet features)
4. Model Architecture / Algorithm Design
5. Training Configuration (hyperparameters, train/test split)
```

### Evaluation

```
Write an Evaluation section. My experimental results:
- Dataset: [name]
- Accuracy: X%  Precision: X%  Recall: X%  F1-score: X%  AUC: X
- Baseline comparisons: [list methods you compared against]
Interpret the results and explain why my method performs better.
```

### Conclusion

```
Write a Conclusion (~300 words) for an IEEE paper on ARP Spoofing detection.
Key points to cover:
- Summary of the problem
- Summary of my approach: [method]
- Main result: [best metric]
- Limitation: [one honest limitation]
- Future work: [one direction]
```

---

## Improve and Proofread

```
Improve this paragraph for an IEEE paper. Fix grammar, improve academic tone, keep the meaning:

[paste paragraph]
```

```
A reviewer might criticize: "The dataset does not represent real network traffic."
Write a rebuttal paragraph addressing this criticism.
```

```
Check this section for:
1. Grammar errors
2. Passive voice overuse
3. Vague claims without citations
4. Technical inaccuracies about ARP protocol

[paste section]
```

---

## End-of-Session Notes

At the end of each working session, ask Claude to write a summary:

```
Write a session note summarizing:
- Papers reviewed today (title, method, key finding)
- Decisions made about my methodology
- Key insights found
- Open questions to resolve next session
Save to notes/YYYY-MM-DD-session.md
```

Also update the "Research Progress Tracking" section in `CLAUDE.md` manually.

---

## When to Use ARS Commands vs Manual Prompts

| Task | Use |
|---|---|
| Plan paper structure | `/ars-plan` |
| Full literature review | `/ars-lit-review [topic]` |
| Write full paper | `/ars-full` |
| Quick section draft | Manual prompt above |
| Summarize one paper | Manual prompt above |
| Review draft with 5 reviewers | `/ars-full` (Stage 3) |
| Fix reviewer comments | `/ars-revision-coach` then `/ars-revision` |
| Quick grammar fix | Manual prompt above |
| Abstract only | `/ars-abstract` |
| Citation check | `/ars-citation-check` |
