# Behavioral ML for ARP-Spoofing Detection

Research code and paper for a study on why machine-learning ARP-spoofing detectors that report near-perfect accuracy fail to generalize across attack tools and network contexts — and how to predict when they will.

**Full title:** *Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation: Cross-Tool and Cross-Context Generalization Is Predictable from Feature Stability*

**Author:** Nguyen Thanh Nguyen, Faculty of Information Technology, FPT University

## Overview

A large body of prior work reports ML-based ARP-spoofing detectors reaching 94–100% accuracy from behavioral traffic features, but every one of these studies trains and evaluates on a single attack-generation source with a random train/test split. This project shows that those figures are largely an artifact of evaluation protocol: behavioral features encode the attack's *manifestation* — a joint product of the attack tool and the deployment context — rather than an invariant of ARP spoofing itself.

Using a controlled VMware testbed where the network is held fixed while the attack tool and deployment context are varied independently, this study finds that:

- A random 80/20 split inflates a Random Forest to ~0.999 accuracy on the collected data, while a leakage-free, structured evaluation (leave-one-tool-out, cross-context) reveals brittle generalization.
- Generalization is not random: it is **predictable from feature stability**. A tool's detectability transfers across a distribution shift exactly when its discriminative feature is intrinsic to the tool rather than reactive to the network (e.g. `bettercap` is context-robust; `arpspoof` is context-fragile because its signal inverts between an isolated and a busy network).
- Even a non-ML, ARP-based relational (binding-conflict) detector stays context-dependent for the same underlying reason. Only an authoritative binding source (DHCP-anchored detection, e.g. ARProof) escapes it.
- Low-rate ("low-and-slow") ARP spoofing defeats every detector tested.

Results are presented as a hypothesis with first supporting evidence, scoped to the four attack tools (`arpspoof`, `bettercap`, a Scapy fake-OUI variant, and a custom low-and-slow attacker) and single testbed studied.

## Repository Structure

```
ARP-SPOOFING/
├── README.md                     ← this file
├── config/
│   └── testbed.json              ← MAC-role labels, VM IPs, window/step config
├── data/                         ← captured pcaps and extracted features (gitignored)
├── exports/                      ← paper source, drafts, compiled outputs
│   ├── paper.tex                 ← IEEEtran LaTeX source (compile on Overleaf)
│   ├── references.bib            ← bibliography for paper.tex
│   ├── paper-draft-v2.md         ← Markdown draft of the paper
│   └── arpspoofing-vietnamese.md ← Vietnamese translation
├── reference_papers/             ← related-work PDFs (gitignored) + related-work notes
├── notes/                        ← project log, outline, presentation Q&A
└── scripts/
    ├── full_study_extract.py     ← feature extraction (pcap → features.csv)
    ├── loto_cross_tool.py        ← main evaluation (LOTO + cross-context study)
    ├── conflict_hybrid_table.py  ← binding-conflict detector + hybrid table
    ├── verify_f4.py              ← sanity-checks the F4 relational feature
    ├── w2_g5_investigate.py      ← label-sensitivity and S9 asymmetry investigation
    ├── full_study_eval.py        ← earlier evaluation pass (E1/E2, superseded by loto_cross_tool.py)
    ├── full_study_eval_v2.py     ← post-remediation evaluation pass (superseded by loto_cross_tool.py)
    ├── gate1_check_iotid20.py    ← pilot: ARP feasibility check on IoTID20
    ├── gate1_fast.py             ← pilot: streaming version of the gate-1 check
    ├── gate2_capture.py          ← pilot: ARP capture on the Windows host
    ├── gate3_ml_check.py         ← pilot: quick ML signal check on pilot captures
    └── capture/
        ├── README_capture_protocol.md   ← full VM testbed + capture protocol (11 scenarios)
        ├── tshark_capture.sh            ← capture driver (runs on VM-Victim)
        ├── vm_attacker_*.sh / *.py      ← per-scenario attack drivers
        ├── vm_guest_lifecycle.sh        ← VM-Guest startup/idle/restart events
        ├── vm_victim_normal_traffic.sh  ← benign traffic generator (VM-Victim)
        ├── vm_host2_traffic.sh          ← benign traffic generator (VM-Host2)
        └── windows_host_traffic.ps1     ← benign traffic generator (Windows gateway)
```

## Environment Setup

Requires Python 3 with:

```bash
pip install scapy pandas numpy scikit-learn imbalanced-learn
```

Reproducing the raw packet captures additionally requires the VM testbed (VMware Workstation Pro with several Linux VMs — victim/observer, legitimate guest, attacker, and additional benign hosts — plus the Windows host) described in [scripts/capture/README_capture_protocol.md](scripts/capture/README_capture_protocol.md). If you only want to re-run feature extraction and evaluation on already-captured pcaps, the VM testbed is not needed.

Compiling the paper from `exports/paper.tex` requires a LaTeX distribution with the `IEEEtran` class (e.g. upload the `exports/` folder to Overleaf).

## Pipeline

1. **Capture** — run the 11-scenario protocol on the VM testbed. See [scripts/capture/README_capture_protocol.md](scripts/capture/README_capture_protocol.md) for the full step-by-step guide. Output: `data/full_study/*.pcap`.

2. **Feature extraction** — parse each scenario's pcap into per-MAC, per-window features (F1–F10), labeled from `config/testbed.json`:

   ```bash
   python scripts/full_study_extract.py [--step N]
   ```

   Output: `data/full_study/features.csv`.

3. **Evaluation** — run the full cross-tool / cross-context study (random-split baseline, leave-one-tool-out, feature-signature analysis, tool-count curve, feature-class split, cross-context transfer):

   ```bash
   python scripts/loto_cross_tool.py [--csv PATH] [--seeds N]
   ```

   Supporting analyses can be run independently: `conflict_hybrid_table.py` (relational binding-conflict detector), `verify_f4.py` (feature sanity check), `w2_g5_investigate.py` (label-sensitivity / asymmetry investigation).

## Paper

- [exports/paper.tex](exports/paper.tex) — IEEEtran LaTeX source
- [exports/references.bib](exports/references.bib) — bibliography
- [exports/paper-draft-v2.md](exports/paper-draft-v2.md) — Markdown draft (English)
- [exports/arpspoofing-vietnamese.md](exports/arpspoofing-vietnamese.md) — Vietnamese translation
- [exports/arpspoofing.pdf](exports/arpspoofing.pdf) — compiled PDF
