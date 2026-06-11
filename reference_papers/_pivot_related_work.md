# Pivot Related-Work & Gap-Verification Notes

**Date:** 2026-06-11
**Purpose:** Go/no-go verification for a course research project on ML-based ARP-spoofing
detection in a self-built VMware testbed (varying the ATTACK TOOL while holding the NETWORK
constant). Five remaining-novelty gaps were each stress-tested against the literature
(emphasis 2023–2026). Dominant prior work is **ARProof** (Rahman et al., JNCA 2026,
DOI 10.1016/j.jnca.2025.104396), already in this folder.

---

## OVERALL VERDICT: GO (conditional / qualified)

The project's framing axis — **vary the attack TOOL, hold the network constant** — is
genuinely under-served. Every ARP-specific paper found either (a) builds a binding-conflict
/ cross-protocol detector that the project's own results already show is defeated by
dual-forge and low-rate attacks, or (b) reports ML accuracy on a single tool/dataset with no
cross-tool transfer test. The strong *cross-DATASET* generalization literature (Apruzzese
2022, Cantone 2024) is mature, so the project must NOT claim "generalization collapse" as
novel in the abstract sense — it must claim the **ARP + cross-TOOL + feature-fingerprint**
specialization, which remains open.

**Biggest single threat paper: ARProof (Rahman et al., 2026).** It already published both
(a) ARP ML generalization collapse and (b) a binding-conflict detector with 100% detection.
The project survives ONLY because ARProof varied the dataset/network, NOT the tool, and
explicitly lists dual-forge (its Limitation #3) and low-rate/threshold-sensitivity as open.
If a reviewer reads the project as "ARProof again," it is dead — so every contribution must
be phrased against ARProof's blind spot (the tool axis) and its stated limitations.

**Second-order threat: the cross-DATASET NIDS-generalization corpus** (Apruzzese 2022 IEEE
TNSM; Cantone 2024 IEEE Access; "Dos and Don'ts" Arp et al. 2022). These make the *general*
"ML doesn't transfer" claim un-novel. Mitigation: scope tightly to ARP + per-MAC behavioral
features + tool axis + the *feature-inversion mechanism* (gap 4), which none of them did.

### Per-gap one-line verdict

| # | Gap | Verdict |
|---|-----|---------|
| 1 | Dual-forge / fake-OUI ARP detection | **STILL OPEN** |
| 2 | Low-rate / stealthy "low-and-slow" ARP detection | **STILL OPEN** (adjacent timing-evasion work exists, not ARP-specific) |
| 3 | Cross-TOOL generalization for ARP ML (network constant) | **PARTIALLY ADDRESSED** — solved for cross-DATASET & cross-DoS-variant; NOT for ARP cross-tool |
| 4 | Feature-level MECHANISM of non-generalization (tool fingerprint, sign inversion) for ARP | **STILL OPEN** |
| 5 | Mixed-mode ARP attack detection vs single-feature-class detectors | **PARTIALLY ADDRESSED** — multi-vector frameworks exist; the specific "mixed defeats single-feature-class behavioral ML" claim is open |

---

## (A) Directly on the 5 gaps

### Gap 1 — Dual-forge / fake-OUI (forge BOTH IP and MAC) — STILL OPEN
- **ARProof** — Rahman, Bouhafs, Hoseini, den Hartog (2026). "ARProof: A cross-protocol
  approach to detect and mitigate ARP-spoofing attacks in smart home networks." *Journal of
  Network and Computer Applications* 246, 104396. DOI 10.1016/j.jnca.2025.104396.
  → **OPENS** gap 1: its own Section 4.3 Limitation #3 states the method "will not be
  effective against attacks where an adversary forges BOTH the IP and MAC addresses."
  Status: ✅ Already present (1-s2.0-S1084804525002930-main.pdf).
  Note: the authoritative source that the dual-forge case is unsolved by the dominant detector.
- Multiple 2024–2026 survey/practitioner sources independently restate the same limitation
  ("Detection algorithms relying on IP–MAC binding records will not be effective against
  attacks where an adversary forges both the IP and MAC addresses"). No academic paper found
  that *solves* it. → Gap 1 remains genuinely open. No new paper to download (web articles only).

### Gap 2 — Low-rate / stealthy "low-and-slow" ARP — STILL OPEN
- No ARP-specific paper found that targets attacks *quieter than legitimate hosts* and that
  defeat BOTH rate-based behavioral ML AND conflict detection. Existing "dynamic"/"DAI"/voting
  schemes (D-ARP, VB-ARP — see B) are conflict/rate based and would be defeated by the same
  stealthy case.
- **NOS-Gate: Queue-Aware Streaming IDS for Consumer Gateways under Timing-Controlled Evasion**
  — arXiv 2601.00389 (2026). ⚠ Found but UNVERIFIED (arXiv id not confirmed to resolve; treat
  as a lead only). → Adjacent: addresses *timing-controlled* evasion at a gateway IDS but is
  NOT ARP-specific and not about per-MAC ARP behavior. Do not cite until verified.
  Status: ⚠ Unverified — DO NOT download/cite until the arXiv id is confirmed.
- Closest *general* timing-evasion framing otherwise lives in adversarial-ML NIDS work
  (see C, arXiv 2306.05494). Conclusion: stealthy/low-rate **ARP** detection is open.

### Gap 3 — Cross-TOOL generalization for ARP ML (network held constant) — PARTIALLY ADDRESSED
The *evaluation axis* (train tool A → test held-out tool B, same network) has NOT been
published for ARP. The closest analogues are cross-DATASET and cross-DoS-VARIANT:
- **Apruzzese, Pajola, Conti (2022). "The Cross-evaluation of Machine Learning-based Network
  Intrusion Detection Systems."** *IEEE Transactions on Network and Service Management*,
  DOI 10.1109/TNSM.2022.3157344. arXiv:2203.04686.
  → **PARTIALLY CLOSES** the *general* idea of cross-evaluation of NIDS, but cross-DATASET,
  not cross-tool, and not ARP. Status: ✅ Downloaded
  (`Cross-evaluation of ML-based NIDS - Apruzzese et al. (2022).pdf`).
- **Cantone, Marrocco, Bria (2024). "On the Cross-Dataset Generalization of Machine Learning
  for Network Intrusion Detection."** *IEEE Access* 12:144489–144508. arXiv:2402.10974.
  → Cross-DATASET collapse to near-random; data heterogeneity blamed. Not ARP, not tool axis.
  Status: ✅ Downloaded (`Cross-Dataset Generalization of ML for NIDS - Cantone et al. (2024).pdf`).
- **"Evaluating the Generalization Gaps of Intrusion Detection Systems Across DoS Attack
  Variants"** (2025). *Journal of Cybersecurity and Privacy* (MDPI) 5(4):85.
  DOI/URL: https://www.mdpi.com/2624-800X/5/4/85.
  → Trains on DoS Hulk, tests on Goldeneye/Slowloris/Slowhttptest — i.e. cross-VARIANT within
  one network. This is the CLOSEST published work to the project's axis, but it is DoS, not
  ARP, and does NOT do the feature-inversion mechanism. Strong "related work" anchor; also a
  partial threat to the framing's novelty if reviewer generalizes it.
  Status: ❌ Could NOT download — MDPI (Akamai) blocked curl (HTTP "Access Denied") despite
  CC-BY. Get manually via the URL above or DOI 10.3390/jcp5040085 (verify volume/issue).
- **KnowML: Improving Generalization of ML-NIDS with Attack Knowledge Graphs** (2025).
  arXiv:2506.19802. → Generalization-improvement angle (knowledge graphs), not ARP, not tool
  axis; useful to show the field is actively chasing generalization.
  Status: ✅ Downloaded (`KnowML Improving Generalization of ML-NIDS with Attack Knowledge Graphs - (2025).pdf`).
- **(Already present) Booij et al. / ToN_IoT cross-dataset, "Dos and Don'ts" (Arp et al. 2022)**
  — covered in (C). Verdict: cross-DATASET generalization = SOLVED/known; ARP cross-TOOL = OPEN.

### Gap 4 — Feature-level MECHANISM of non-generalization for ARP (tool fingerprint / sign inversion) — STILL OPEN
No ARP paper found that demonstrates *specific behavioral features inverting in sign/magnitude
across attack tools* to explain WHY transfer fails (vs merely reporting an accuracy drop). This
is the project's strongest defensible novelty.
- **Machmeier, Steininger, et al. (2024). "Feature Distribution Shift Mitigation with
  Contrastive Pretraining for Intrusion Detection."** arXiv:2404.15382.
  → Adjacent: studies feature-distribution SHIFT in IDS, but at concept-drift/cross-dataset
  granularity and proposes a *mitigation*, not an ARP per-feature tool-fingerprint *diagnosis*.
  OPENS (does not close) gap 4 for ARP. Status: ✅ Downloaded
  (`Feature Distribution Shift Mitigation Contrastive Pretraining for IDS - Machmeier et al. (2024).pdf`).
  (Author order/surname spelling unconfirmed beyond first author — verify before citing.)
- General leakage/methodology papers (Arp 2022; Bouke 2023 — present) explain *that* features
  can be spurious, not the ARP tool-fingerprint mechanism. Gap 4 = open.

### Gap 5 — Mixed-mode ARP attack detection — PARTIALLY ADDRESSED
- **SFARP: a multi-layered real-time security framework for hybrid ARP and DDoS attack defense
  in SD-IoT networks** (2025), PMC12695997. ⚠ Found but UNVERIFIED full citation (authors/venue
  not confirmed). → Targets HYBRID (ARP + DDoS) multi-vector attacks with an ensemble — relevant
  but SDN-specific and not the "mixed ARP behaviors defeat single-feature-class behavioral ML"
  claim. Status: ⚠ Unverified — confirm authors/venue via PMC before citing or downloading.
- The specific claim — a *mixed* ARP scenario defeating single-feature-class detectors and the
  conflict rule simultaneously — was not found published for per-MAC behavioral ML. Treat as
  PARTIALLY ADDRESSED: multi-vector frameworks exist, the precise project claim does not.

---

## (B) ARProof-adjacent / binding-conflict & rule-based ARP detectors
All conflict/rate/voting based — i.e. exactly the class the project's stealthy & dual-forge
cases defeat. They reinforce, not threaten, the project (they are the "what fails" baselines).
- **Girdler & Vassilakis (2021). "Implementing an intrusion detection and prevention system
  using Software-Defined Networking: Defending against ARP spoofing attacks and Blacklisted
  MAC Addresses."** *Computers & Electrical Engineering* 90, 106990.
  → SDN/POX consistency check, 100% detection / 0 FP but conflict-based; defeated by dual-forge.
  Status: ✅ Downloaded
  (`SDN IDPS Defending ARP Spoofing and Blacklisted MAC - Girdler and Vassilakis (2021).pdf`,
  from White Rose eprints, open access).
- **Morsy & Nashat (2022). "D-ARP: An Efficient Scheme to Detect and Prevent ARP Spoofing."**
  *IEEE Access* (≈vol.10). → RSA-keyed ARP; protocol-modifying, not behavioral ML.
  Status: ❌ Paywalled/not fetched — get via IEEE Xplore (DOI not confirmed). ⚠ verify year.
- **Morsy & Nashat (2025). "VB-ARP: Boyer–Moore Majority Voting Algorithm Based Defense for ARP
  Spoofing."** *J. of Electronics and Computer (IECScience)*, iecscience.org/jpapers/192.
  → Voting-based conflict detection, 100% claimed; defeated by dual-forge / low-rate.
  Status: ⚠ Found (open page exists at the URL) but PDF not downloaded — verify and fetch from
  iecscience.org/jpapers/192 if needed.
- **(Already present)** ASD/Jeong 2022, ARP-PROBE/Alani 2023, Sun et al. 2022 (autoencoder),
  Majumder 2024, Alsaaidah 2024, Ali et al. 2025 (multi-layered, = arXiv 2507.21087),
  Almomani 2026, Sumanasekara 2025 — all single-tool/single-dataset ARP ML; none do cross-tool
  or the feature-fingerprint mechanism. They are the project's "prior ARP ML" baseline set.

## (C) General NIDS generalization, leakage & methodology
- **Apruzzese et al. (2022)** — see Gap 3. ✅ Downloaded.
- **Cantone et al. (2024)** — see Gap 3. ✅ Downloaded.
- **MDPI DoS-variant generalization (2025)** — see Gap 3. ❌ MDPI-blocked; URL above.
- **KnowML (2025), arXiv:2506.19802** — see Gap 3. ✅ Downloaded.
- **Machmeier et al. (2024), arXiv:2404.15382** — see Gap 4. ✅ Downloaded.
- **Arp, Quiring, Pendlebury et al. (2022). "Dos and Don'ts of Machine Learning in Computer
  Security."** *USENIX Security 2022.* → Methodology bible; spurious-feature & sampling pitfalls.
  Status: ⚠ NOT downloaded here — open access at USENIX; fetch from
  usenix.org/conference/usenixsecurity22 if a copy is wanted. (Conceptually already covered by
  the present Bouke 2023 & Apicella 2025 leakage papers.)
- **(Already present)** Bouke & Abdullah 2023 (pattern leakage), Apicella 2025 (data leakage /
  transfer learning), Abdelaziz 2024 (RF NIDS + permutation feature importance — supports the
  feature-fingerprint method), Almuhanna & Dardouri 2025, Mustafa 2025, Cordero 2021 (synthetic
  attack dataset generation — supports the testbed methodology).

---

## Download summary
**Downloaded (this session, all verified `%PDF-`, > 30 KB):**
1. Cross-Dataset Generalization of ML for NIDS - Cantone et al. (2024).pdf  (1.78 MB)
2. Cross-evaluation of ML-based NIDS - Apruzzese et al. (2022).pdf  (1.80 MB)
3. KnowML Improving Generalization of ML-NIDS with Attack Knowledge Graphs - (2025).pdf  (0.87 MB)
4. SDN IDPS Defending ARP Spoofing and Blacklisted MAC - Girdler and Vassilakis (2021).pdf  (0.74 MB)
5. Feature Distribution Shift Mitigation Contrastive Pretraining for IDS - Machmeier et al. (2024).pdf  (0.52 MB)

**Could NOT download (get manually):**
- MDPI DoS-variant generalization (2025), https://www.mdpi.com/2624-800X/5/4/85 — Akamai bot-block on curl (CC-BY, fetch in browser).
- D-ARP (Morsy & Nashat 2022) — IEEE paywall.
- VB-ARP (Morsy & Nashat 2025) — iecscience.org/jpapers/192 (open page; not fetched).
- Arp et al. 2022 "Dos and Don'ts" — USENIX open access (not fetched; conceptually redundant with present leakage papers).

**Unverified leads (DO NOT cite until confirmed):**
- NOS-Gate, arXiv 2601.00389 — timing-evasion gateway IDS (id unconfirmed).
- SFARP, PMC12695997 — hybrid ARP+DDoS SD-IoT framework (authors/venue unconfirmed).

---

## Citation-completeness audit (2026-06-11)

**Scope:** Audit of whether `reference_papers/` is citation-complete for `exports/paper-draft-v1.md`
(thesis: behavioral ML for ARP spoofing learns the attack's *manifestation* — tool × context —
not an invariant; leakage-free eval reveals brittle generalization; feature-inversion mechanism;
relational vs rate decomposition; low-rate attack open). Audited against an 8-area reviewer checklist.

**Note on corpus state:** the folder now physically contains 31 reference PDFs (all verified `%PDF-`,
> 30 KB), i.e. MORE than the 26 in the audit baseline. The 4 previously "could-not-download" items
AND the 2 previously "unverified leads" are now real PDFs in the folder:
`MDPI DoS-variant generalization (2025).pdf`, `D_ARP_An_Efficient_Scheme_to_Detect_and.pdf`,
`VB-ARP (Morsy & Nashat 2025).pdf`, `Arp et al. 2022 Dos and Don'ts.pdf`,
`NOS-Gate ...Timing-Controlled Evasion.pdf`, `SFARP, PMC12695997 — hybrid ARP+DDoS SD-IoT framework.pdf`.
(NOS-Gate and SFARP citation metadata still unverified — do not cite until authors/venue/id confirmed,
even though the files are present.)

### VERDICT: NO — minor gaps. Three foundational must-haves were missing and have now been downloaded.
The applied-ARP-ML and NIDS-generalization coverage is strong/complete. The gaps were canonical
*foundational anchors* (ML-NIDS skepticism, the general leakage-reproducibility reference, and a
foundational ARP secure-protocol defense) that a methodology/measurement reviewer expects to see.

### Per-area assessment

| # | Area | Status | Paper |
|---|------|--------|-------|
| 1 | Foundational ML-NIDS critique | **GAP → FIXED** | Sommer & Paxson 2010 "Outside the Closed World" (IEEE S&P) — the canonical ML-NIDS skepticism, older than Arp 2022; ✅ downloaded |
| 2 | Leakage as general ML-science reproducibility problem | **GAP → FIXED** | Kapoor & Narayanan 2023 "Leakage and the Reproducibility Crisis in ML-based Science" (Patterns; arXiv 2207.07048) — leakage-centric thesis demands the canonical cross-field reference; ✅ downloaded |
| 3 | Cross-dataset / domain-shift NIDS | **COVERED** | Apruzzese 2022 + Cantone 2024 (present). Booij 2022 (ToN_IoT) = OPTIONAL only (cited *inside* ARProof; not independently load-bearing here) |
| 4 | Foundational ARP attack + classic defenses | **GAP → FIXED (defense)** | S-ARP / Bruschi, Ornaghi, Rosti 2003 (ACSAC) — foundational secure-ARP defense; ✅ downloaded. arpwatch/DAI are products w/o canonical papers (S-ARP covers the academic foundation). Conti MITM survey 2016 = OPTIONAL (paywalled IEEE) |
| 5 | Dataset papers (CIC-IoT / CICIDS2017) | **OPTIONAL** | Paper uses its OWN VMware testbed; CIC-IoT/CICIDS2017 appear only when describing *prior work's* data. Not a blocking gap. If named in final text, cite Neto 2023 (CICIoT2023, Sensors, OA) and Sharafaldin 2018 (CICIDS2017, ICISSP, OA) |
| 6 | Feature-importance instability / permutation FI | **COVERED** | Abdelaziz 2024 (present). Original Breiman 2001 permutation-importance = OPTIONAL, not expected at this venue tier |
| 7 | Low-rate / stealthy attack detection | **GAP (residual)** | No ARP-specific low-rate reference exists (confirmed open). NOS-Gate present but UNVERIFIED — do not cite. Paper correctly frames low-rate as its own open problem; acceptable to leave uncited |
| 8 | Other glaring omissions | **none material** | Coverage of applied ARP-ML baselines, NIDS generalization, IDS leakage, and rule/relational ARP detection is thorough |

### MISSING MUST-HAVE list (downloaded this session)
1. **Sommer, R., & Paxson, V. (2010). "Outside the Closed World: On Using Machine Learning for
   Network Intrusion Detection." Proc. IEEE Symposium on Security and Privacy (S&P/Oakland),
   pp. 305–316.** Why: the canonical statement that ML-for-NIDS is fundamentally harder than other
   ML tasks (semantic gap, base-rate fallacy, lack of training data, evaluation difficulty). A
   methodology paper arguing "near-perfect ARP accuracy is an artifact" should anchor on this, not
   only Arp 2022. Status: ✅ `Outside the Closed World - On Using ML for Network Intrusion Detection - Sommer and Paxson (2010).pdf` (158 KB, icir.org author copy).
2. **Kapoor, S., & Narayanan, A. (2023). "Leakage and the Reproducibility Crisis in
   Machine-Learning-based Science." Patterns 4(9):100804. (preprint arXiv:2207.07048; DOI
   10.1016/j.patter.2023.100804).** Why: the thesis is leakage-centric; Bouke 2023 / Apicella 2025
   are IDS-specific, but the general, most-cited leakage-taxonomy / reproducibility reference (294–329
   papers across 17 fields) is the one a reviewer expects for the leakage framing. Status: ✅
   `Leakage and the Reproducibility Crisis in ML-based Science - Kapoor and Narayanan (2023).pdf` (637 KB, arXiv).
3. **Bruschi, D., Ornaghi, A., & Rosti, E. (2003). "S-ARP: a Secure Address Resolution Protocol."
   Proc. 19th Annual Computer Security Applications Conf. (ACSAC), pp. 66–74.** Why: the §II
   sentence on rule-based/relational ARP defense and the §VI "DAI-style binding rule" need a
   foundational academic ARP-defense citation; S-ARP is the canonical one (DAI/arpwatch are
   products without papers). Status: ✅ `S-ARP A Secure Address Resolution Protocol - Bruschi et al. (2003).pdf` (167 KB, acsac.org).

### Optional / nice-to-have (verified to exist; NOT blocking)
- **Conti, Dragoni, Lesyk (2016). "A Survey of Man In The Middle Attacks." IEEE Commun. Surveys &
  Tutorials 18(3):2027–2051. DOI 10.1109/COMST.2016.2548426.** Foundational MITM-context survey for
  the Introduction's "layer-2 enabler of MITM" claim. ❌ Paywalled (IEEE) — get via DOI if wanted.
- **Neto et al. (2023). "CICIoT2023: A Real-Time Dataset and Benchmark..." Sensors 23(13):5941.
  DOI 10.3390/s23135941.** OA (CC-BY). Cite only if CIC-IoT is named in final text.
- **Sharafaldin, Lashkari, Ghorbani (2018). "Toward Generating a New Intrusion Detection Dataset
  and Intrusion Traffic Characterization." ICISSP, pp. 108–116** (CICIDS2017). OA (SciTePress). Cite
  only if CICIDS2017 is named in final text.
- **Booij et al. (2022). ToN_IoT cross-dataset evaluation** — redundant with Apruzzese/Cantone here.
- **Breiman (2001) Random Forests / permutation importance** — below this venue's expected anchoring depth.
