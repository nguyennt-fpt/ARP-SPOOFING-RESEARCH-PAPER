# Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation: Cross-Tool and Cross-Context Generalization Is Predictable from Feature Stability

**NGUYEN Thanh Nguyen**

## Abstract

Address Resolution Protocol (ARP) spoofing remains a foundational layer-2 enabler of man-in-the-middle attacks, and a large literature reports machine-learning (ML) detectors achieving 94–100% accuracy from behavioral traffic features. We show that these figures are an artifact of evaluation protocol, and that the underlying behavioral features encode the attack's *manifestation*—a joint function of the attack tool and the deployment context—rather than an invariant of ARP spoofing. Using a controlled VMware testbed in which the network is held fixed while the attack tool and the deployment context are varied independently, we find that a random train/test split inflates a Random Forest to 0.999 accuracy on our own data, whereas a leakage-free, structured evaluation reveals brittle generalization. Critically, the brittleness is *not* a coin flip: it is **predictable from a feature-stability analysis**. A behavioral detector transfers across a distribution shift exactly when the tool's discriminative feature is stable across that shift—transferring across some tools (scapy 1.00, bettercap 0.99 recall) but not others (low-and-slow 0.01), and, holding the tool fixed, being context-fragile (arpspoof: 1.00 in-sample, 0.025 trained on an isolated network and tested on a busy one) or context-robust (bettercap: 1.00/1.00) according to whether its dominant feature is *reactive* to the network or *intrinsic* to the tool. We further show that an observed-ARP relational (binding-conflict) signal is *also* context-dependent—it requires the legitimate host to emit a competing claim—so neither paradigm is context-invariant; what escapes the dependence is an *authoritative* binding source, which is precisely why DHCP-anchored detection (e.g., ARProof) generalizes. We state these results as a hypothesis with first supporting evidence, scoped to the four tools and single testbed studied, and identify low-rate ARP spoofing as defeating every detector we tested.

**Keywords—** ARP spoofing, intrusion detection, machine learning, generalization, data leakage, evaluation methodology, man-in-the-middle.

---

## I. Introduction

ARP is stateless and unauthenticated, so a host can poison a victim's ARP cache by emitting forged replies that bind the attacker's MAC address to a legitimate IP, enabling man-in-the-middle (MITM) interception [Sumanasekara2025], [ARProof2026]. The threat is well understood, yet detection is worth revisiting because recent ML-based detectors report near-perfect accuracy on behavioral features such as ARP request/reply ratios, unsolicited-reply rates, and MAC–IP binding inconsistencies [Sumanasekara2025], [Majumder2024], [Alsaaidah2024], [Alani2023], [Ali2025].

A long line of work cautions that such numbers can be inflated by evaluation methodology. Sommer and Paxson argued that ML for network intrusion detection is uniquely hard—because of the semantic gap, the base-rate fallacy, and the difficulty of sound evaluation [SommerPaxson2010]. Arp *et al.* catalogue *data snooping* (P3) and *spurious correlations* (P4) as pervasive pitfalls, where a model learns an artifact of the dataset rather than the phenomenon [Arp2022]; this is an instance of the broader leakage-driven reproducibility crisis across ML-based science [Kapoor2023]. Cross-evaluation studies show network-intrusion detectors collapse from ~95% within-dataset to ~30% across datasets [Apruzzese2022], [Cantone2024]. For ARP specifically, ARProof demonstrates that ML detectors trained on one smart-home dataset do not transfer to another, and proposes a cross-protocol (ARP+DHCP) binding check that achieves 100% detection across four datasets and two testbeds [ARProof2026].

These results establish *that* behavioral ML generalizes poorly across **datasets/networks**. They leave two questions open. First, is the failure driven by the *network* (devices, topology, collection setup) or by the *attack tool*? Cross-dataset experiments confound the two, because changing the dataset changes both. Second, *why*—at the feature level—does it fail, is the failure uniform, and is it predictable? This paper isolates the attack tool as the variable by holding the network fixed, and additionally isolates *deployment context* (network busyness) for a fixed tool. Our contributions:

1. **A leakage-free cross-tool evaluation on a fixed network.** Random-split accuracy on our testbed reaches 0.999; under leave-one-tool-out evaluation, recall ranges from 1.00 to 0.01 with the held-out tool (Section V-B).
2. **A controlled same-tool cross-context experiment.** Running the *identical* attack command in an isolated versus a busy network, detection is context-fragile (arpspoof) or context-robust (bettercap) (Section V-C).
3. **A predictive mechanism.** We show transfer is governed by whether a tool's discriminative feature is *reactive* to the network or *intrinsic* to the tool, making cross-context robustness predictable from a feature-stability analysis rather than from the tool label (Section V-D).
4. **A refinement of why relational detection helps.** An observed-ARP conflict signal is itself context-dependent; only an *authoritative* binding source removes the dependence, sharpening the motivation for DHCP-anchored methods (Section V-E, VI).

We deliberately scope this as a measurement and methodology study on a single controlled testbed, and we frame the mechanism as a hypothesis with first supporting evidence, not a general law. We do not propose a new detector.

---

## II. Background and Related Work

**Behavioral ML for ARP spoofing.** The dominant approach extracts per-host statistical features from ARP traffic and trains a supervised classifier. Table I summarizes the evaluation protocol of representative recent works. The pattern is uniform: a single attack source and a random or stratified split, yielding 94–100% accuracy. **None evaluates train-on-tool-A / test-on-tool-B with the network held constant**, which is the gap this paper addresses.

**TABLE I. Evaluation protocol of representative ARP-spoofing ML detectors.**

| Work | Data source(s) | Split | #Attack tools | Reported |
|---|---|---|---|---|
| Sumanasekara 2025 [Sumanasekara2025] | CIC-IoT (single) | random 80/20 | 1 | KNN 0.94 |
| Majumder 2025 [Majumder2024] | own lab (single) | k-fold CV + holdout | 1 (custom script) | ~0.99 |
| Alsaaidah 2024 [Alsaaidah2024] | IoTID20 (single) | random | 1 (Nmap) | RF ~0.997 |
| Alani 2023 (ARP-PROBE) [Alani2023] | IoT (single style) | stratified 75/25 + 10-fold | 1 | ~1.00 |
| Ali 2025 [Ali2025] | CICIDS2017 + sim | random | 1 (Scapy/Mininet) | ~0.97 |
| *This work* | *own testbed* | *leave-one-tool-out + cross-context* | *4* | *see §V* |

The load-bearing column is **#Attack tools**: every prior work generates attack traffic from a single tool/method and evaluates within that same attack-generation style — Alani *et al.* [Alani2023] additionally validate a trained model on a second IoT dataset, but do not vary the attack tool or hold the network constant — so none evaluates cross-tool generalization with the network held fixed, which is the gap this paper addresses. Split labels are as reported by each paper (or, where not stated explicitly, the standard random split); per-paper figures were verified against the source PDFs.

**Evaluation pitfalls and generalization.** Sommer and Paxson's critique [SommerPaxson2010] and Arp *et al.*'s pitfall taxonomy [Arp2022] frame the problem; Bouke and Abdullah [Bouke2023] and Apicella *et al.* [Apicella2025] document how preprocessing/sampling leakage inflates IDS accuracy, an instance of the broader leakage-driven reproducibility crisis in ML-based science [Kapoor2023]. Apruzzese *et al.* and Cantone *et al.* quantify the within- vs. cross-dataset gap for NIDS [Apruzzese2022], [Cantone2024]; Wang *et al.* study feature distribution shift mitigation [Wang2024]. Our work specializes this literature to ARP and to the *tool* and *context* axes, and supplies a feature-level, *predictive* mechanism rather than only an aggregate accuracy drop.

**Rule-based and relational detection.** A long line of work validates IP–MAC bindings rather than learning behavior: secure-ARP designs that cryptographically authenticate bindings [Bruschi2003], arpwatch/Dynamic ARP Inspection, SDN-based consistency checks [Girdler2021], and OpenWrt-based detectors. Jeong *et al.*'s ASD notes that legitimate virtual-machine (VM) guest traffic causes false positives for binding-style detectors and resolves it with association/ARP/DHCP tables [Jeong2022]. ARProof correlates ARP with DHCP to maintain an *authoritative* binding and reports 100% detection, while listing dual-forge (forging both IP and MAC) as an open limitation [ARProof2026]. Section VI refines *why* the authoritative (DHCP) anchor is what matters.

---

## III. Methodology

**Testbed.** A VMware Workstation Pro 17 Host-Only network (VMnet1, 192.168.3.0/24) isolates the experiment from external traffic. Hosts (roles fixed in `config/testbed.json`): a Windows host acting as gateway (192.168.3.1), an Ubuntu victim/capture host (.100), one additional legitimate host (.103), two legitimate VM guests (.101, .104), and a Kali attacker (.102). Capture is on the victim with tshark.

**Features.** For each source MAC in each window we compute ten rate-/ratio-normalized or binary features F1–F10, avoiding absolute volumetric counts: reply/request ratio (F1), unsolicited-reply rate (F2), gratuitous-ARP rate (F3), in-window MAC–IP binding changes (F4), target-IP diversity (F5), known-VM-OUI flag (F6), sender-IP stability (F7), reply-to-request pairing (F8), ARP burst-at-window-start (F9), one-MAC-per-IP/no-conflict flag (F10). Windows are 30 s with a 10 s step (2/3 overlap), minimum 3 packets. (We revisit F4's behavior for high-rate multi-target spoofers in Section V-D.)

**Two axes (network held fixed).** Eleven scenarios isolate two independent axes:
- *Attack tool*: arpspoof/dsniff (S5 one-way, S6 bidirectional), bettercap (S3), Scapy with a forged Dell OUI (S4), and a custom low-and-slow attacker at ~8 pkt/min (S10).
- *Deployment context* (same tool, varied busyness): arpspoof isolated (S5/S6) vs. busy (S9); bettercap busy (S3) vs. isolated (S11). S11 uses the *identical* bettercap caplet as S3; only the number of other active hosts differs.
- *Benign*: normal traffic (S1), VM startup/idle/restart lifecycle (S2, S7, S8).

**Classifier and protocols.** Binary ATTACK-vs-benign Random Forest (200 trees, balanced class weights). We compare (i) a *random* 80/20 split (the prevailing protocol) against (ii) *leave-one-tool-out* (LOTO) and a *same-tool cross-context* test. We additionally report a feature-class decomposition (rate F1,F2,F3,F5,F8,F9 vs. relational F4,F10) and a simplified window-level binding-conflict rule (a window is flagged if any MAC in it has F10=0).

---

## IV. Experimental Setup

Feature extraction is config-driven (`full_study_extract.py`); evaluation is in `loto_cross_tool.py`. We report mean ± standard deviation across five seeds (42–46). **These seed-based intervals quantify *model* variance only; the dominant uncertainty here is the single testbed and four tools, which no such interval captures**—we therefore treat all conclusions as hypotheses scoped to the studied configuration. Because windows overlap by 2/3, the 2,578 windows correspond to an effective sample size n_eff ≈ n/3 ≈ 859; we re-extract at a non-overlapping 30 s step (869 windows, including S11) and confirm all conclusions hold (Section V-G). Benign false-alarm rate is measured on held-out benign windows.

---

## V. Results and Analysis

### A. The within-distribution illusion

Under a random 80/20 split on our testbed, the Random Forest reaches **0.999 ± 0.002** accuracy and a 5-NN classifier reaches **0.998**, matching the ≥0.94 figures in the literature [Sumanasekara2025]. Because windows overlap by 2/3, near-duplicate windows from the same attack episode fall on both sides of the split—a data-snooping leak [Arp2022]. The following sections show this number does not survive a split that separates *what* the model must generalize to.

### B. Cross-tool generalization is uneven (leave-one-tool-out)

| Held-out tool | Recall (mean ± std) | Benign FA |
|---|---|---|
| scapy (forged-OUI) | **1.000 ± 0.000** | 0.000 |
| bettercap | **0.993 ± 0.014** | 0.000 |
| arpspoof | 0.099 ± 0.198 *(unstable — see note)* | 0.000 |
| low-and-slow | **0.012 ± 0.000** | 0.000 |

Generalization is neither uniformly poor nor uniformly good. **Note on arpspoof:** its held-out recall is not merely noisy but bimodal across seeds — under a 70/30 benign split, 4 of 5 seeds give recall ≈ 0 (seed 42: 0.00) and one seed (44) gives recall ≈ 0.50, yielding the reported 0.099 ± 0.198; training on the full benign set instead of a 70/30 split shifts this to 0.297 ± 0.243 (3 of 5 seeds ≈ 0.50). We therefore do not treat it as a headline result and report it only as a sensitivity observation: recall switches between two attractors (near-0 and near-0.5) rather than varying smoothly. Benign false alarms are zero throughout, so the variation is in attack recall, not over-alerting. Sections C–D explain the structure behind this table.

### C. Same tool, different context: fragile vs. robust

| Tool | train isolated → test busy | train busy → test isolated | in-sample |
|---|---|---|---|
| arpspoof | **0.025** [0.009,0.072] | **0.004** [0.001,0.024] | 1.000 |
| bettercap | **1.000** [0.967,1.000] | **1.000** [0.932,1.000] | 1.000 |

*(Bracketed values are Wilson 95% CI, seed 42, on the held-out detection count.)*

The identical arpspoof command, learned in an isolated network, is almost undetectable in a busy one (and vice versa), whereas bettercap is fully context-robust. Seed variance is ≈ 0 in every cell; the small per-cell counts (S11 = 53, S9 = 118 attack windows) are reflected directly in the Wilson intervals above — even at the S11-limited n=53 cell, the lower bound stays at 0.932, so the small sample does not itself explain the robustness result. This is the paper's sharpest controlled result: *the same attack defeats a model trained on its own command, purely because the surrounding network changed*—but the effect is tool-specific, which Section V-D explains and renders predictable.

### D. Mechanism: feature stability predicts transfer

Attack-window feature means expose *which* feature carries each tool's signal and whether it is stable under the shift:

| Group | F2 (unsolicited) | F8 (paired) | F10 (no-conflict) |
|---|---|---|---|
| arpspoof isolated (S5/S6) | 0.95 | 0.00 | 0.99 |
| arpspoof busy (S9) | 0.00 | 0.70 | 0.00 |
| bettercap busy (S3) | 0.01 | 0.67 | 0.00 |
| bettercap isolated (S11) | 0.01 | 0.87 | 0.98 |
| scapy (S4) | 0.95 | 0.00 | 1.00 |

arpspoof's discriminative feature is F2 (unsolicited-reply rate), which **inverts** with context (0.95 → 0.00): a busy victim issues real requests that "solicit" the attacker's replies, so a model trained on isolated arpspoof fails on busy arpspoof. bettercap is caught by relational features (below) whose discriminative content is stable across context.

The feature-class decomposition confirms no single class is invariant *among the tools studied*:

| Held-out tool | RATE only | RELATIONAL only | ALL |
|---|---|---|---|
| scapy | **0.984** | 0.000 | 1.000 |
| bettercap | 0.000 | **1.000** | 0.993 |
| arpspoof | 0.099 | 0.509 | 0.099 |
| low-and-slow | 0.000 | 0.012 | 0.012 |

**Why bettercap is context-robust — and an honest reading of F4.** bettercap is caught via relational features, of which F10 actually flips between contexts (0.00 → 0.98); the stable carrier is F4. Inspecting the raw capture, the bettercap attacker emits **378,059 ARP packets over 1,136 s (~333/s), claiming 255 distinct source IPs—the entire /24** (`arp.spoof.internal`, full-subnet impersonation). F4, defined as consecutive source-IP changes, comes out to ≈ 0.72 × the packet count (≈ 7,200 per window). Thus F4 here behaves partly as a *volume × coverage* proxy, not a pure binding-instability measure. We disclose this openly: the value is genuine (not an extraction error), but its magnitude reflects high-rate full-subnet flooding. This yields the predictive mechanism: bettercap's signature is **intrinsic to the tool**—it floods blindly regardless of the network's response, so the feature is context-stable—whereas arpspoof's signature is **reactive** to the victim's solicitation, so it is context-volatile. *Cross-context robustness is therefore predictable a priori from whether a tool's discriminative feature is reactive or intrinsic*, not from the tool label.

### E. A relational conflict signal is also context-dependent

A simplified window-level binding-conflict rule (flag if ≥2 MACs claim one IP) gives:

| Scenario | Context | Behavioral RF | Conflict | Hybrid (∨) |
|---|---|---|---|---|
| S3 bettercap | busy | 1.00 | **1.00** | 1.00 |
| S4 scapy fake-OUI | isolated | **1.00** | 0.00 | 1.00 |
| S9 arpspoof | busy | 0.03 | **1.00** | 1.00 |
| S10 low-and-slow | busy | 0.01 | **1.00** | 1.00 |
| S11 bettercap | isolated | **1.00** | 0.02 | 1.00 |
| S5/S6 arpspoof | isolated | 0.00 | 0.01 | **0.01** |

*(RF recall per scenario is drawn from the protocol that holds that scenario out: leave-one-tool-out for S4 and S10 — Table in §V-B; same-tool cross-context for S3, S9, S11, and S5/S6 — Table in §V-C.)*

Conflict false-alarm is **0.000 on all attack-free scenarios** (S1/S2/S7/S8), including VM lifecycle. But the conflict rule catches every **busy** scenario and misses every **isolated** one, because it requires the legitimate owner to emit a competing claim in the same window—absent when the victim is quiet. So the relational signal is *also* context-dependent, on a different mechanism than behavioral ML. The hybrid (behavioral ∨ conflict) covers five of seven scenarios but **both components fail on arpspoof-isolated** (S5/S6), and low-rate is caught only because S10 happened to be busy. Two caveats: (1) the conflict rule is window-level—it flags *that* a conflict exists, not *which* MAC is the attacker, so during an active attack it flags the whole window; (2) it is a simplified rule, not ARProof's DHCP-anchored method.

### F. VM traffic is a false-alarm source for rules, not for ML

A common assumption is that VM traffic causes false positives for ARP detectors. In our testbed this holds for *rule-based* detection but not for ML:

| Detector | VM windows → ATTACK |
|---|---|
| Rule-based / DAI-style binding rule (B2) | 113/455 = **24.8%** |
| VM-naive two-class Random Forest (B4) | 0/455 = **0.0%** |

We report this as a corrective remark consistent with Jeong *et al.* [Jeong2022], not as a contribution.

### G. Robustness

Re-extracting at a non-overlapping 30 s step (869 windows, including S11) reproduces every conclusion, this time including the S11-dependent cross-context results: with no overlap, n_eff = n = 869 (the n_eff ≈ n/3 correction applies only to the 2/3-overlapping step-10 extraction, not here). Random-split accuracy stays at 0.997 ± 0.003, the low-and-slow floor persists (LOTO recall 0.034), the feature inversion is unchanged (F2: 0.939 isolated → 0.000 busy), arpspoof context-fragility persists (0.025 / 0.000), and bettercap context-robustness also persists (1.000 / 1.000, Wilson CI down to [0.832,1.000] at the smaller step-30 S11 test sample, n=19).

We additionally test robustness to the window length itself, re-extracting at WINDOW ∈ {15, 60} s with STEP scaled to preserve the 2/3 overlap (5 s and 20 s, respectively). arpspoof's F2 context-inversion persists at both settings (WINDOW=15 s: 0.905 → 0.127; WINDOW=60 s: 0.967 → 0.000; cf. 0.95 → 0.00 at WINDOW=30 s), confirming the central mechanism of Section V-D is not an artifact of the specific window length chosen. The low-and-slow floor is likewise confirmed at WINDOW=60 s (LOTO recall 0.009 ± 0.005, n=87, close to the WINDOW=30 s value of 0.012). At WINDOW=15 s, however, the ~8 pkt/min attacker rarely clears MIN_PKTS=3 within a 15 s span, leaving only n=2 surviving attack windows—too few for any conclusion, and direct evidence for why WINDOW=30 s was chosen: it is close to the minimum window length at which the slowest adversary studied remains observable at all.

---

## VI. Discussion and Limitations

**Interpretation.** Behavioral per-MAC features encode the attack's *manifestation*—a joint function of tool and deployment context—rather than an invariant. Crucially, the resulting generalization is *predictable*: transfer across a shift holds when the tool's discriminative feature is stable across it, and stability is itself explained by whether the feature is intrinsic to the tool (bettercap's blind flooding) or reactive to the network (arpspoof's solicitation-dependent rate). This is a more precise statement than "ML does not generalize" [Apruzzese2022], [ARProof2026], and it implies that adding training tools is not a reliable fix—the low-rate floor does not lift with tool diversity, and context-fragility is orthogonal to tool coverage.

**Why authoritative bindings, not "relational features," are the answer.** Section V-E shows that an *observed-ARP* conflict signal is itself context-dependent: it needs the victim to emit a competing claim. Both paradigms thus fail in different regions of the tool×context space, and combining them still leaves a gap (arpspoof-isolated). What removes the context-dependence is not "relational vs. rate" but an *authoritative* binding source: ARProof's DHCP anchor works precisely because it does not need the victim to emit ARP [ARProof2026]. Our contribution refines the motivation for DHCP-anchored detection by identifying the failure both behavioral ML and observed-ARP conflict share. This connects to causal/invariant-feature learning, where robustness comes from features whose relationship to the label is stable across environments rather than from in-distribution predictive power.

**Limitations.** (1) Single testbed, single hypervisor, four tools; the cross-context axis rests on two tools (one fragile, one robust). We therefore present the feature-stability mechanism as a hypothesis with first evidence, scoped to the studied configuration, not a general law. (2) Per-tool arpspoof recall is configuration-unstable and is reported as supporting evidence only. (3) Seed intervals capture model variance, not testbed variance; per-cell counts are small (S11 = 53, low-rate = 85). (4) The conflict detector is a simplified window-level rule, not a reimplementation of ARProof; we use it to characterize complementarity and the shared context-dependence, not to claim a detector. (5) Low-rate ARP spoofing defeats every detector we tested and remains open. (6) Labeling is by MAC role; a sensitivity check found no benign-label contamination on attack-free traffic (FA 0.000). (7) A window-size robustness check confirms the central mechanism (F2 context-inversion, Section V-D) and the low-rate floor persist at WINDOW ∈ {15, 60} s, but the detailed sensitivity of feature-class dominance (RATE vs. RELATIONAL) to window length is not fully characterized and is left to future work.

---

## VII. Conclusion

Behavioral ML for ARP-spoofing detection does not learn an invariant of the attack; it learns the attack's manifestation, a joint product of attack tool and deployment context. Its generalization is brittle but **predictable**: it holds exactly when the tool's discriminative feature is stable across the shift, which is in turn governed by whether that feature is intrinsic to the tool or reactive to the network. A relational conflict signal computed from observed ARP shares the context-dependence; only an authoritative (DHCP) binding escapes it, which explains why cross-protocol detection generalizes where behavioral ML does not. A leakage-free protocol that varies tool and context independently is necessary to see any of this. We state the mechanism as a hypothesis with first supporting evidence on a single testbed and four tools; establishing its generality—across more tools, attack families, hypervisors, and real LANs—and handling low-rate adversaries are the principal directions for future work.

---

## References

*All entries correspond to PDFs in `reference_papers/`, with bibliographic data verified against each PDF at Stage 4.5 (publisher/arXiv stamps and DOIs read from the source files).*

- [Sumanasekara2025] S. G. Sumanasekara and D. V. D. S. Abeysinghe, "Machine Learning-Based Detection of ARP Spoofing Attacks Using Behavioral Analysis," *Proc. Int. Research Conf. on Smart Computing and Systems Engineering (SCSE)*, IEEE, 2025, DOI 10.1109/SCSE65633.2025.11030930.
- [ARProof2026] M. M. Rahman, F. Bouhafs, S. A. Hoseini, and F. den Hartog, "ARProof: A cross-protocol approach to detect and mitigate ARP-spoofing attacks in smart home networks," *J. Network and Computer Applications*, vol. 246, art. 104396, 2026, DOI 10.1016/j.jnca.2025.104396.
- [Majumder2024] S. Majumder, M. K. Deb Barma, and A. Saha, "ARP spoofing detection using machine learning classifiers: an experimental study," *Knowledge and Information Systems*, vol. 67, pp. 727–766, 2025, DOI 10.1007/s10115-024-02219-y.
- [Alsaaidah2024] A. Alsaaidah, O. Almomani, *et al.*, "ARP Spoofing Attack Detection Model in IoT Networks Using Machine Learning: Complexity vs. Accuracy," *Journal of Applied Data Sciences*, vol. 5, no. 4, pp. 1850–1860, 2024, DOI 10.47738/jads.v5i4.374.
- [Alani2023] M. M. Alani, A. I. Awad, and E. Barka, "ARP-PROBE: An ARP spoofing detector for Internet of Things networks using explainable deep learning," *Internet of Things*, vol. 23, art. 100861, 2023, DOI 10.1016/j.iot.2023.100861.
- [Ali2025] A. Ali, M. Husain, and P. Hans, "Intelligent ARP Spoofing Detection using Multi-layered Machine Learning Techniques for IoT Networks," arXiv:2507.21087, 2025, DOI 10.48550/arXiv.2507.21087.
- [SommerPaxson2010] R. Sommer and V. Paxson, "Outside the Closed World: On Using Machine Learning for Network Intrusion Detection," *IEEE Symposium on Security and Privacy*, 2010, pp. 305–316, DOI 10.1109/SP.2010.25.
- [Arp2022] D. Arp, E. Quiring, F. Pendlebury, A. Warnecke, F. Pierazzi, C. Wressnegger, L. Cavallaro, and K. Rieck, "Dos and Don'ts of Machine Learning in Computer Security," *USENIX Security Symposium*, 2022, pp. 3971–3988, DOI 10.48550/arXiv.2010.09470.
- [Kapoor2023] S. Kapoor and A. Narayanan, "Leakage and the Reproducibility Crisis in Machine-Learning-Based Science," *Patterns*, vol. 4, no. 9, art. 100804, 2023, DOI 10.1016/j.patter.2023.100804 (arXiv:2207.07048).
- [Apruzzese2022] G. Apruzzese, L. Pajola, and M. Conti, "The Cross-evaluation of Machine Learning-based Network Intrusion Detection Systems," *IEEE Transactions on Network and Service Management*, vol. 19, no. 4, pp. 5152–5169, 2022, DOI 10.1109/TNSM.2022.3157344.
- [Cantone2024] M. Cantone, C. Marrocco, and A. Bria, "Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study," *IEEE Access*, vol. 12, pp. 144489–144508, 2024, DOI 10.1109/ACCESS.2024.3472907.
- [Bouke2023] M. A. Bouke and A. Abdullah, "An empirical study of pattern leakage impact during data preprocessing on machine learning-based intrusion detection models reliability," *Expert Systems with Applications*, vol. 230, art. 120715, 2023, DOI 10.1016/j.eswa.2023.120715.
- [Apicella2025] A. Apicella, F. Isgrò, and R. Prevete, "Don't Push the Button! Exploring Data Leakage Risks in Machine Learning and Transfer Learning," *Artificial Intelligence Review* (Springer), 2025, DOI 10.1007/s10462-025-11326-3.
- [Wang2024] W. Wang, H. Yang, C. Meinel, H. Y. Özkan, C. Bermudez Serna, and C. Mas-Machuca, "Feature Distribution Shift Mitigation with Contrastive Pretraining for Intrusion Detection," in *Proc. IEEE Int. Conf. Machine Learning for Communication and Networking (ICMLCN)*, Stockholm, Sweden, 2024, DOI 10.1109/ICMLCN59089.2024.10624758.
- [Bruschi2003] D. Bruschi, A. Ornaghi, and E. Rosti, "S-ARP: a Secure Address Resolution Protocol," *Annual Computer Security Applications Conference (ACSAC)*, 2003, pp. 66–74, DOI 10.1109/CSAC.2003.1254311.
- [Girdler2021] T. Girdler and V. G. Vassilakis, "Implementing an intrusion detection and prevention system using Software-Defined Networking: Defending against ARP spoofing attacks and blacklisted MAC addresses," *Computers & Electrical Engineering*, vol. 90, art. 106990, 2021, DOI 10.1016/j.compeleceng.2021.106990.
- [Jeong2022] Y. Jeong, H. Kim, and H. J. Jo, "ASD: ARP Spoofing Detector Using OpenWrt," *Security and Communication Networks*, vol. 2022, art. 2196998, 2022, DOI 10.1155/2022/2196998.
