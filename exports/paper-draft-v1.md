# Behavioral Machine Learning for ARP-Spoofing Detection Learns the Attack's Manifestation, Not Its Invariant: A Cross-Tool and Cross-Context Study

*Draft v1 — IEEE conference format (Markdown). Generated 2026-06-11 via the ARS pipeline (Stage 2 WRITE). All numbers trace to `notes/project-log.md`; citations restricted to the verified corpus in `reference_papers/`. Citation venue/page details marked [v] still require final confirmation in Stage 4.5.*

---

## Abstract

Address Resolution Protocol (ARP) spoofing remains a foundational layer-2 enabler of man-in-the-middle attacks, and a large literature reports machine-learning (ML) detectors achieving 94–100% accuracy from behavioral traffic features. We show that these figures are an artifact of evaluation protocol, and—more importantly—that the underlying behavioral features do not encode an *invariant* of the attack. Using a controlled VMware testbed in which the network is held fixed while the attack tool and the deployment context are varied independently, we find that a random train/test split inflates a Random Forest to 0.999 accuracy on our own data, whereas a leakage-free, structured evaluation reveals that generalization is *brittle and unpredictable*. A behavioral detector generalizes across a distribution shift only when the tool's discriminative feature happens to be stable across that shift: it transfers across some attack tools (scapy 1.00, bettercap 0.99 recall) but not others (low-and-slow 0.01), and—holding the tool fixed—it can be **context-fragile** (arpspoof: 1.00 in-sample but 0.025 when trained on an isolated network and tested on a busy one) or **context-robust** (bettercap: 1.00/1.00), depending entirely on whether its dominant feature is volatile under context change. We trace this to a *feature-inversion* mechanism: the same attack command produces opposite feature signatures in different contexts. No single feature class is invariant—rate features catch flooding tools but are blind to relay-style attacks, relational (binding-conflict) features catch relay/conflict attacks but are blind to forged-OUI attacks, and a low-rate attacker defeats both. These findings give a sharper, mechanistic argument for relational/binding-based detection than the prevailing "ML does not generalize across datasets" claim, and identify low-rate ARP spoofing as an open problem for both paradigms.

**Keywords—** ARP spoofing, intrusion detection, machine learning, generalization, data leakage, evaluation methodology, man-in-the-middle.

---

## I. Introduction

ARP is stateless and unauthenticated, so a host can poison a victim's ARP cache by emitting forged replies that bind the attacker's MAC address to a legitimate IP, enabling man-in-the-middle (MITM) interception [Sumanasekara2025], [ARProof2026]. The threat is well known, yet detection remains attractive to revisit because recent ML-based detectors report near-perfect accuracy on behavioral features such as ARP request/reply ratios, unsolicited-reply rates, and MAC–IP binding inconsistencies [Sumanasekara2025], [Majumder2024], [Alsaaidah2024], [Alani2023], [Ali2025].

A growing body of work cautions that such numbers can be inflated by evaluation methodology. This concern is not new: Sommer and Paxson argued that ML for network intrusion detection is uniquely hard—because of the semantic gap, the base-rate fallacy, and the difficulty of sound evaluation [SommerPaxson2010]. More recently, Arp *et al.* catalogue *data snooping* (P3) and *spurious correlations* (P4) as pervasive pitfalls in ML for security, where a model learns an artifact of the dataset rather than the phenomenon [Arp2022]. Cross-evaluation studies show network-intrusion detectors collapse from ~95% within-dataset to ~30% across datasets [Apruzzese2022], [Cantone2024]. For ARP specifically, ARProof demonstrates that ML detectors trained on one smart-home dataset do not transfer to another, and proposes a cross-protocol (ARP+DHCP) binding check that achieves 100% detection across four datasets and two testbeds [ARProof2026].

These results establish *that* behavioral ML generalizes poorly across **datasets/networks**. They leave two questions open. First, is the failure driven by the *network* (devices, topology, collection setup) or by the *attack tool*? Cross-dataset experiments confound the two, because changing the dataset changes both. Second, *why*—at the feature level—does it fail, and is the failure uniform? This paper isolates the attack tool as the variable by holding the network fixed, and additionally isolates *deployment context* (network busyness) for a fixed tool. Our contributions are:

1. **A leakage-free cross-tool evaluation of behavioral ARP-spoofing ML on a fixed network.** Random-split accuracy on our own testbed reaches 0.999; under leave-one-tool-out evaluation, recall ranges from 1.00 to 0.01 depending on the held-out tool (Section V-B).
2. **A controlled same-tool cross-context experiment.** Running the *identical* attack command in an isolated versus a busy network, we show detection can be context-fragile (arpspoof) or context-robust (bettercap), and explain the difference mechanistically (Section V-C).
3. **A feature-level mechanism—feature inversion—and a feature-class decomposition.** We show which feature families remain stable under tool/context shift and which invert, and that no single class is invariant (Section V-D).
4. **A sharpened, honest positioning.** Behavioral ML generalization is not uniformly poor but *unpredictable*; this is a stronger motivation for relational detection than "uniform failure," and it leaves low-rate ARP spoofing open for both paradigms (Section VI).

We deliberately scope this as a measurement and methodology study on a single controlled testbed; we do not claim a new detector.

---

## II. Background and Related Work

**Behavioral ML for ARP spoofing.** The dominant approach extracts per-host statistical features from ARP traffic and trains a supervised classifier. Sumanasekara and Abeysinghe report KNN at 0.94 accuracy on the CIC-IoT dataset with an 80/20 random split [Sumanasekara2025]; Majumder *et al.* and Alsaaidah *et al.* report ≥0.97 on single lab/public datasets with stratified random splits [Majumder2024], [Alsaaidah2024]; Alani *et al.*'s ARP-PROBE adds explainability at 0.99 [Alani2023]; Ali *et al.* report 0.97 on CICIDS2017 plus simulation [Ali2025]; Almomani *et al.* and Sun *et al.* explore further ML/autoencoder variants [Almomani2026], [Sun2022]. **None evaluates train-on-tool-A / test-on-tool-B with the network held constant.** All use a single attack source and a random or stratified split.

**Evaluation pitfalls and generalization.** Arp *et al.* identify data snooping and spurious correlations as the two pitfalls most relevant here: a near-duplicate or attacker-identity leak across a random split, and a model latching onto a tool/dataset fingerprint rather than the attack [Arp2022]. Bouke and Abdullah and Apicella *et al.* document how preprocessing/sampling leakage inflates IDS accuracy [Bouke2023], [Apicella2025]—an instance of the broader leakage-driven reproducibility crisis documented across ML-based science [Kapoor2023]. Apruzzese *et al.* and Cantone *et al.* quantify the within- vs. cross-dataset gap for NIDS [Apruzzese2022], [Cantone2024]; Machmeier *et al.* study feature distribution shift mitigation [Machmeier2024]. Our work specializes this literature to ARP and to the *tool* and *context* axes, and supplies a feature-level mechanism rather than only an aggregate accuracy drop.

**Rule-based and relational detection.** A long line of work validates IP–MAC bindings rather than learning behavior: secure-ARP designs that cryptographically authenticate bindings [Bruschi2003], arpwatch/Dynamic ARP Inspection, SDN-based consistency checks [Girdler2021], and OpenWrt-based detectors. Jeong *et al.*'s ASD explicitly notes that legitimate virtual-machine (VM) guest traffic causes false positives for binding-style detectors and resolves it with association/ARP/DHCP tables [Jeong2022]. ARProof correlates ARP with DHCP to maintain an authoritative binding and reports 100% detection, while explicitly listing dual-forge (forging both IP and MAC) as an open limitation [ARProof2026]. Our findings motivate this relational direction, but we do not reimplement ARProof's full DHCP-anchored method; our binding-conflict check is a simplified, window-level variant used only to characterize complementarity.

---

## III. Methodology

**Testbed.** A VMware Workstation Pro 17 Host-Only network (VMnet1, 192.168.3.0/24) isolates the experiment from external traffic. Hosts (roles fixed in `config/testbed.json`): a Windows host acting as gateway (192.168.3.1), an Ubuntu victim/capture host (.100), one additional legitimate host (.103), two legitimate VM guests (.101, .104), and a Kali attacker (.102). Capturing on the victim with tshark records all ARP traffic.

**Features.** For each source MAC in each time window we compute ten features F1–F10 chosen to be rate- or ratio-normalized and binary, avoiding absolute volumetric counts: reply/request ratio (F1), unsolicited-reply rate (F2), gratuitous-ARP rate (F3), in-window MAC–IP binding changes (F4), target-IP diversity (F5), known-VM-OUI flag (F6), sender-IP stability (F7), reply-to-request pairing (F8), ARP burst-at-window-start (F9), and a one-MAC-per-IP (no-conflict) flag (F10). Windows are 30 s with a 10 s step (2/3 overlap), minimum 3 packets.

**Scenarios and the two axes.** Eleven scenarios isolate two independent axes while holding the network fixed:

- *Attack tool* (the cross-tool axis): arpspoof/dsniff (S5 one-way, S6 bidirectional), bettercap (S3), Scapy with a forged Dell OUI (S4), and a custom low-and-slow attacker at ~8 pkt/min (S10).
- *Deployment context* (the cross-context axis), same tool, varied network busyness: arpspoof isolated (S5/S6) vs. arpspoof in a busy multi-host network (S9); bettercap busy (S3) vs. bettercap isolated (S11). S11 uses the *identical* bettercap caplet as S3; only the number of other active hosts differs.
- Benign scenarios: normal traffic (S1), VM startup/idle/restart lifecycle (S2, S7, S8).

**Classifier and protocol.** We frame detection as binary ATTACK-vs-benign with a Random Forest (200 trees, balanced class weights). Two evaluation protocols are compared: (i) a *random* 80/20 split (the prevailing protocol), and (ii) *leave-one-tool-out* (LOTO): train on benign plus all attack tools except the held-out tool, test recall on the held-out tool; and a *same-tool cross-context* test: train on one context, test on the other. We additionally report a feature-class decomposition (rate features F1,F2,F3,F5,F8,F9 vs. relational features F4,F10) and a simplified window-level binding-conflict rule for complementarity.

---

## IV. Experimental Setup

Feature extraction is config-driven and reproducible (`full_study_extract.py`); evaluation is in `loto_cross_tool.py`. We report the mean ± standard deviation across five seeds (42–46) and Wilson 95% confidence intervals for proportions. Because windows overlap by 2/3, the 2,578 windows correspond to an *effective* sample size of ≈ n/3 ≈ 859; we therefore also re-extract at a non-overlapping 30 s step (846 windows) and confirm all conclusions hold (Section V-E). Benign false-alarm rate is measured on a held-out 30% of benign windows not used in training.

---

## V. Results and Analysis

### A. The within-distribution illusion

Under the prevailing random 80/20 split on our testbed, the Random Forest reaches **0.999 ± 0.002** accuracy and a 5-NN classifier reaches **0.998**, matching the ≥0.94 figures reported in the literature [Sumanasekara2025]. Because our windows overlap by 2/3, near-duplicate windows from the same attack episode fall on both sides of a random split—a textbook data-snooping leak [Arp2022]. The remaining sections show that this number is an artifact: it does not survive a split that separates *what* the model must generalize to.

### B. Cross-tool generalization is uneven (leave-one-tool-out)

| Held-out tool | Recall (mean ± std) | Benign FA |
|---|---|---|
| scapy (forged-OUI) | **1.000 ± 0.000** | 0.000 |
| bettercap | **0.993 ± 0.014** | 0.000 |
| arpspoof | 0.099 ± 0.198 *(config-unstable)* | 0.000 |
| low-and-slow | **0.012 ± 0.000** | 0.000 |

Generalization is not uniformly poor, nor uniformly good. scapy transfers perfectly (it shares the flooding signature of arpspoof, which remains in training); bettercap is reliably caught; the low-and-slow attacker is essentially never caught; and arpspoof's recall is unstable across configurations (0.099 ± 0.198, and 0.198 under a different benign sampling), so we treat per-tool arpspoof recall as a *supporting* observation, not a headline constant. Benign false alarms are zero throughout, so the variation is in attack recall, not over-alerting.

### C. Same tool, different context: fragile vs. robust

Holding the tool fixed and varying only network busyness:

| Tool | train isolated → test busy | train busy → test isolated | in-sample |
|---|---|---|---|
| arpspoof | **0.025** | **0.004** | 1.000 |
| bettercap | **1.000** | **1.000** | 1.000 |

The identical arpspoof command, learned in an isolated network, is almost undetectable in a busy one (and vice versa), whereas bettercap is fully context-robust. This is the paper's sharpest controlled result: *the same attack can defeat a model trained on its own command, purely because the surrounding network changed.* But it is not universal—context-dependence is itself tool-specific.

### D. Mechanism: feature inversion and feature-class (non-)invariance

The asymmetry in Section V-C is explained by *which* feature carries each tool's signal and whether that feature is stable under the shift. Attack-window feature means:

| Group | F2 (unsolicited) | F8 (paired) | F10 (no-conflict) |
|---|---|---|---|
| arpspoof isolated (S5/S6) | 0.95 | 0.00 | 0.99 |
| arpspoof busy (S9) | 0.00 | 0.70 | 0.00 |
| bettercap busy (S3) | 0.01 | 0.67 | 0.00 |
| bettercap isolated (S11) | 0.01 | 0.87 | 0.98 |
| scapy (S4) | 0.95 | 0.00 | 1.00 |

arpspoof's discriminative feature is F2 (unsolicited-reply rate), which **inverts** with context (0.95 → 0.00) because a busy victim issues real requests that "solicit" the attacker's replies—so a model trained on isolated arpspoof fails on busy arpspoof. bettercap's signal lives in F8/relational features, which stay stable across context (its signature *does* change—F10 flips 0.00 ↔ 0.98—but not in the feature the classifier relies on), so detection is robust. The feature-class decomposition confirms no class is invariant:

| Held-out tool | RATE only | RELATIONAL only | ALL |
|---|---|---|---|
| scapy | **0.984** | 0.000 | 1.000 |
| bettercap | 0.000 | **1.000** | 0.993 |
| arpspoof | 0.099 | 0.509 | 0.099 |
| low-and-slow | 0.000 | 0.012 | 0.012 |

Rate features catch flooding tools (scapy) but are blind to relay-style bettercap; relational features catch bettercap but are blind to forged-OUI scapy (which raises no binding conflict); the low-and-slow attacker defeats both. A simplified window-level binding-conflict rule (≥2 MACs claiming one IP) catches conflict-based attacks with zero false alarms on benign windows but, by construction, misses forged-OUI and low-rate cases—mirroring the relational column above and ARProof's stated dual-forge limitation [ARProof2026].

### E. Robustness

Re-extracting at a non-overlapping 30 s step (846 windows, effective n ≈ 282) reproduces every conclusion: random-split accuracy stays ~0.996 (slightly lower, consistent with less overlap-leakage), the low-and-slow floor and arpspoof context-fragility persist, and the feature inversion is unchanged. This confirms the cross-tool/-context collapse is not an artifact of window overlap.

---

## VI. Discussion and Limitations

**Interpretation.** The common thread across Sections V-B–D is that behavioral per-MAC features encode the attack's *manifestation*—a joint function of tool and deployment context—rather than an invariant of ARP spoofing. A model generalizes across a shift only when the tool's dominant feature happens to be stable across it, and one cannot know in advance which case applies. This is a more precise statement than "ML does not generalize" [Apruzzese2022], [ARProof2026]: it explains *when* and *why* generalization holds or fails, and it implies that adding more training tools is not a reliable fix (the low-and-slow floor does not lift with tool diversity, and context-fragility is orthogonal to tool coverage). It also gives a stronger, mechanistic motivation for relational/binding-based detection than uniform-failure arguments: the binding relation is the one signal that is invariant to behavioral manifestation—though it too is blind to forged-OUI dual-forge attacks.

**A note on virtual machines.** A common assumption is that VM traffic causes false positives for ARP detectors. In our testbed this holds for *rule-based* detection (a DAI-style binding rule misclassifies 24.8% of VM windows as attack) but not for ML: a VM-naive two-class Random Forest routes 0/455 VM windows to ATTACK. We report this only as a corrective remark, consistent with Jeong *et al.* [Jeong2022]; it is not a contribution of this paper.

**Limitations.** (1) Single testbed, single hypervisor, four attack tools; external validity is limited and the cross-context axis rests on two tools (one fragile, one robust). (2) Per-tool arpspoof recall is configuration-unstable and is reported as supporting evidence only. (3) The effective sample size (≈ n/3) is modest; we report Wilson intervals and a non-overlapping replication rather than over-precise point estimates. (4) Our binding-conflict check is a simplified window-level rule, not a reimplementation of ARProof's DHCP-anchored method; we use it only to characterize feature-class complementarity. (5) Low-rate ARP spoofing defeats every detector we tested and remains an open problem. (6) Labeling is by MAC role; a sensitivity check found no benign-label contamination (false-alarm rate 0.000 on both clean and during-attack benign windows).

---

## VII. Conclusion

Behavioral ML for ARP-spoofing detection does not learn an invariant of the attack; it learns the attack's manifestation, a joint product of the attack tool and the deployment context. Consequently its generalization is brittle and unpredictable: high within-distribution and on some shifts, near-zero on others, with no single feature class invariant and low-rate attacks defeating all. A leakage-free protocol that varies tool and context independently—rather than a random split—is necessary to see this, and it argues, mechanistically, for relational/binding-based detection while leaving low-rate ARP spoofing as an open problem for future work, including richer testbeds, more attack tools, and hybrid relational-plus-behavioral detection with explicit handling of forged-OUI and low-rate adversaries.

---

## References

*[v] = venue/page details to confirm in Stage 4.5 (final integrity). All entries correspond to PDFs present in `reference_papers/`.*

- [Sumanasekara2025] S. G. Sumanasekara and D. V. D. S. Abeysinghe, "Machine Learning-Based Detection of ARP Spoofing Attacks Using Behavioral Analysis," *Proc. IRC on Smart Computing and Systems Engineering (SCSE)*, IEEE, 2025, DOI 10.1109/SCSE65633.2025.11030930.
- [ARProof2026] M. M. Rahman, F. Bouhafs, S. A. Hoseini, and F. den Hartog, "ARProof: A cross-protocol approach to detect and mitigate ARP-spoofing attacks in smart home networks," *J. Network and Computer Applications*, vol. 246, art. 104396, 2026, DOI 10.1016/j.jnca.2025.104396.
- [Arp2022] D. Arp *et al.*, "Dos and Don'ts of Machine Learning in Computer Security," *USENIX Security Symposium*, 2022.
- [SommerPaxson2010] R. Sommer and V. Paxson, "Outside the Closed World: On Using Machine Learning for Network Intrusion Detection," *IEEE Symposium on Security and Privacy*, 2010, pp. 305–316.
- [Kapoor2023] S. Kapoor and A. Narayanan, "Leakage and the Reproducibility Crisis in Machine-Learning-Based Science," *Patterns*, vol. 4, no. 9, art. 100804, 2023 (arXiv:2207.07048).
- [Apruzzese2022] G. Apruzzese *et al.*, "The Cross-evaluation of Machine Learning-based Network Intrusion Detection Systems," 2022. [v]
- [Cantone2024] M. Cantone *et al.*, "On the Cross-Dataset Generalization of Machine Learning for Network Intrusion Detection," 2024. [v]
- [Jeong2022] S. Jeong, H. Kim, and others, "ASD: ARP Spoofing Detector Using OpenWrt," *Security and Communication Networks*, 2022.
- [Bouke2023] M. A. Bouke and A. Abdullah, "An Empirical Study of Pattern Leakage Impact on Machine Learning-Based IDS Reliability," 2023. [v]
- [Apicella2025] A. Apicella *et al.*, "Don't Push the Button: Exploring Data Leakage Risks in Machine Learning and Transfer Learning," 2025. [v]
- [Machmeier2024] S. Machmeier *et al.*, "Feature Distribution Shift Mitigation via Contrastive Pretraining for Intrusion Detection," 2024. [v]
- [Majumder2024] Majumder *et al.*, "ARP Spoofing Detection Using Machine Learning Classifiers: An Experimental Study," 2024. [v]
- [Alsaaidah2024] Alsaaidah *et al.*, "ARP Spoofing Attack Detection Model in IoT Networks: Complexity vs. Accuracy," *J. Applied Data Science*, 2024. [v]
- [Alani2023] M. M. Alani *et al.*, "ARP-PROBE: An ARP Spoofing Detector for IoT Networks Using Explainable Deep Learning," *Internet of Things*, 2023. [v]
- [Ali2025] Ali *et al.*, "Intelligent ARP Spoofing Detection Using Multi-layered Machine Learning for IoT Networks," 2025. [v]
- [Almomani2026] Almomani *et al.*, "ML-Based Detection of ARP Spoofing Attacks in IoT Environments," 2026. [v]
- [Sun2022] X. Sun, Y. Ochiai, and H. Esaki, "Suspicious ARP Activity Detection and Clustering Based on Autoencoder Neural Networks," 2022. [v]
- [Girdler2021] T. Girdler and V. G. Vassilakis, "SDN-based Intrusion Detection and Prevention against ARP Spoofing and Blacklisted MAC Addresses," 2021. [v]
- [Bruschi2003] D. Bruschi, A. Ornaghi, and E. Rosti, "S-ARP: a Secure Address Resolution Protocol," *Annual Computer Security Applications Conference (ACSAC)*, 2003, pp. 66–74.

---

## Appendix: AI-Usage Disclosure (IEEE)

In preparing this manuscript, the authors used an AI assistant (Anthropic Claude, via the Claude Code "academic-research-skills" pipeline) for the following tasks: (i) drafting and copy-editing prose from author-provided experimental results and an author-approved outline; (ii) literature organization and citation list assembly from a fixed corpus of papers selected and downloaded by the authors; and (iii) code assistance for the feature-extraction and evaluation scripts. All experimental design, testbed construction, data capture, the choice of evaluation protocol, the thesis, and the interpretation of results were directed and verified by the authors. No text, citation, or numerical result was accepted without author verification against the underlying logs (`notes/project-log.md`) and code. The AI did not generate or alter any experimental measurement. The authors take full responsibility for the content.
