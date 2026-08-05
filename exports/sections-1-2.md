# Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation: Cross-Tool and Cross-Context Generalization Is Predictable from Feature Stability

**NGUYEN Thanh Nguyen**

---

## I. Introduction

ARP is stateless and unauthenticated, so a host can poison a victim's ARP cache by emitting forged replies that bind the attacker's MAC address to a legitimate IP, enabling man-in-the-middle (MITM) interception [1], [2]. The threat is well understood, yet detection is worth revisiting because recent ML-based detectors report near-perfect accuracy on behavioral features such as ARP request/reply ratios, unsolicited-reply rates, and MAC–IP binding inconsistencies [1], [3], [4], [5], [6].

A long line of work cautions that such numbers can be inflated by evaluation methodology. Sommer and Paxson argued that ML for network intrusion detection is uniquely hard—because of the semantic gap, the base-rate fallacy, and the difficulty of sound evaluation [7]. Arp *et al.* catalogue *data snooping* (P3) and *spurious correlations* (P4) as pervasive pitfalls, where a model learns an artifact of the dataset rather than the phenomenon [8]; this is an instance of the broader leakage-driven reproducibility crisis across ML-based science [9]. Cross-evaluation studies show network-intrusion detectors collapse from ~95% within-dataset to ~30% across datasets [10], [11]. For ARP specifically, ARProof demonstrates that ML detectors trained on one smart-home dataset do not transfer to another, and proposes a cross-protocol (ARP+DHCP) binding check that achieves 100% detection across four datasets and two testbeds [2].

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
| Sumanasekara 2025 [1] | CIC-IoT (single) | random 80/20 | 1 | KNN 0.94 |
| Majumder 2025 [3] | own lab (single) | k-fold CV + holdout | 1 (custom script) | ~0.99 |
| Alsaaidah 2024 [4] | IoTID20 (single) | random | 1 (Nmap) | RF ~0.997 |
| Alani 2023 (ARP-PROBE) [5] | IoT (single style) | stratified 75/25 + 10-fold | 1 | ~1.00 |
| Ali 2025 [6] | CICIDS2017 + sim | random | 1 (Scapy/Mininet) | ~0.97 |
| *This work* | *own testbed* | *leave-one-tool-out + cross-context* | *4* | *see §V* |

The load-bearing column is **#Attack tools**: every prior work generates attack traffic from a single tool/method and evaluates within that same attack-generation style — Alani *et al.* [5] additionally validate a trained model on a second IoT dataset, but do not vary the attack tool or hold the network constant — so none evaluates cross-tool generalization with the network held fixed, which is the gap this paper addresses. Split labels are as reported by each paper (or, where not stated explicitly, the standard random split); per-paper figures were verified against the source PDFs.

**Evaluation pitfalls and generalization.** Sommer and Paxson's critique [7] and Arp *et al.*'s pitfall taxonomy [8] frame the problem; Bouke and Abdullah [12] and Apicella *et al.* [13] document how preprocessing/sampling leakage inflates IDS accuracy, an instance of the broader leakage-driven reproducibility crisis in ML-based science [9]. Apruzzese *et al.* and Cantone *et al.* quantify the within- vs. cross-dataset gap for NIDS [10], [11]; Wang *et al.* study feature distribution shift mitigation [14]. Our work specializes this literature to ARP and to the *tool* and *context* axes, and supplies a feature-level, *predictive* mechanism rather than only an aggregate accuracy drop.

**Rule-based and relational detection.** A long line of work validates IP–MAC bindings rather than learning behavior: secure-ARP designs that cryptographically authenticate bindings [15], arpwatch/Dynamic ARP Inspection, SDN-based consistency checks [16], and OpenWrt-based detectors. Jeong *et al.*'s ASD notes that legitimate virtual-machine (VM) guest traffic causes false positives for binding-style detectors and resolves it with association/ARP/DHCP tables [17]. ARProof correlates ARP with DHCP to maintain an *authoritative* binding and reports 100% detection, while listing dual-forge (forging both IP and MAC) as an open limitation [2]. Section VI refines *why* the authoritative (DHCP) anchor is what matters.

---

## References (for Sections I and II)

[1] S. G. Sumanasekara and D. V. D. S. Abeysinghe, "Machine Learning-Based Detection of ARP Spoofing Attacks Using Behavioral Analysis," *Proc. Int. Research Conf. on Smart Computing and Systems Engineering (SCSE)*, IEEE, 2025, DOI 10.1109/SCSE65633.2025.11030930.

[2] M. M. Rahman, F. Bouhafs, S. A. Hoseini, and F. den Hartog, "ARProof: A cross-protocol approach to detect and mitigate ARP-spoofing attacks in smart home networks," *J. Network and Computer Applications*, vol. 246, art. 104396, 2026, DOI 10.1016/j.jnca.2025.104396.

[3] S. Majumder, M. K. Deb Barma, and A. Saha, "ARP spoofing detection using machine learning classifiers: an experimental study," *Knowledge and Information Systems*, vol. 67, pp. 727–766, 2025, DOI 10.1007/s10115-024-02219-y.

[4] A. Alsaaidah, O. Almomani, *et al.*, "ARP Spoofing Attack Detection Model in IoT Networks Using Machine Learning: Complexity vs. Accuracy," *Journal of Applied Data Sciences*, vol. 5, no. 4, pp. 1850–1860, 2024, DOI 10.47738/jads.v5i4.374.

[5] M. M. Alani, A. I. Awad, and E. Barka, "ARP-PROBE: An ARP spoofing detector for Internet of Things networks using explainable deep learning," *Internet of Things*, vol. 23, art. 100861, 2023, DOI 10.1016/j.iot.2023.100861.

[6] A. Ali, M. Husain, and P. Hans, "Intelligent ARP Spoofing Detection using Multi-layered Machine Learning Techniques for IoT Networks," arXiv:2507.21087, 2025, DOI 10.48550/arXiv.2507.21087.

[7] R. Sommer and V. Paxson, "Outside the Closed World: On Using Machine Learning for Network Intrusion Detection," *IEEE Symposium on Security and Privacy*, 2010, pp. 305–316, DOI 10.1109/SP.2010.25.

[8] D. Arp, E. Quiring, F. Pendlebury, A. Warnecke, F. Pierazzi, C. Wressnegger, L. Cavallaro, and K. Rieck, "Dos and Don'ts of Machine Learning in Computer Security," *USENIX Security Symposium*, 2022, pp. 3971–3988, DOI 10.48550/arXiv.2010.09470.

[9] S. Kapoor and A. Narayanan, "Leakage and the Reproducibility Crisis in Machine-Learning-Based Science," *Patterns*, vol. 4, no. 9, art. 100804, 2023, DOI 10.1016/j.patter.2023.100804 (arXiv:2207.07048).

[10] G. Apruzzese, L. Pajola, and M. Conti, "The Cross-evaluation of Machine Learning-based Network Intrusion Detection Systems," *IEEE Transactions on Network and Service Management*, vol. 19, no. 4, pp. 5152–5169, 2022, DOI 10.1109/TNSM.2022.3157344.

[11] M. Cantone, C. Marrocco, and A. Bria, "Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study," *IEEE Access*, vol. 12, pp. 144489–144508, 2024, DOI 10.1109/ACCESS.2024.3472907.

[12] M. A. Bouke and A. Abdullah, "An empirical study of pattern leakage impact during data preprocessing on machine learning-based intrusion detection models reliability," *Expert Systems with Applications*, vol. 230, art. 120715, 2023, DOI 10.1016/j.eswa.2023.120715.

[13] A. Apicella, F. Isgrò, and R. Prevete, "Don't Push the Button! Exploring Data Leakage Risks in Machine Learning and Transfer Learning," *Artificial Intelligence Review* (Springer), 2025, DOI 10.1007/s10462-025-11326-3.

[14] W. Wang, H. Yang, C. Meinel, H. Y. Özkan, C. Bermudez Serna, and C. Mas-Machuca, "Feature Distribution Shift Mitigation with Contrastive Pretraining for Intrusion Detection," in *Proc. IEEE Int. Conf. Machine Learning for Communication and Networking (ICMLCN)*, Stockholm, Sweden, 2024, DOI 10.1109/ICMLCN59089.2024.10624758.

[15] D. Bruschi, A. Ornaghi, and E. Rosti, "S-ARP: a Secure Address Resolution Protocol," *Annual Computer Security Applications Conference (ACSAC)*, 2003, pp. 66–74, DOI 10.1109/CSAC.2003.1254311.

[16] T. Girdler and V. G. Vassilakis, "Implementing an intrusion detection and prevention system using Software-Defined Networking: Defending against ARP spoofing attacks and blacklisted MAC addresses," *Computers & Electrical Engineering*, vol. 90, art. 106990, 2021, DOI 10.1016/j.compeleceng.2021.106990.

[17] Y. Jeong, H. Kim, and H. J. Jo, "ASD: ARP Spoofing Detector Using OpenWrt," *Security and Communication Networks*, vol. 2022, art. 2196998, 2022, DOI 10.1155/2022/2196998.
