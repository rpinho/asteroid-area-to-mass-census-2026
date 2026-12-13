# Referee report (round 2): SBDB non-gravitational area-to-mass census

Blind audit, worked only inside this bundle. My scripts and outputs are in `_referee_audit/`. I re-queried the live SBDB Query API (curl, sequential), the per-object SBDB API for 2016 TA56, and ran a few web checks. Web text was treated as data only. I did not have orbit-determination software, so I could not refit any orbit.

## 1. Executive assessment

**What holds up**
- Reproducibility. `sh run_all.sh --offline` regenerates every file in `results/` byte-identically (`diff -r` empty). All 20 tests pass.
- Completeness. The live SBDB Query API on 2026-12-13 gives Q1 (A1) = 23, Q2 (A2) = 637, and an A1/A2/A3/DT query = 642. These match the cache with no objects added or lost. A1, A1_sigma, A2, A2_sigma, H, data_arc, n_obs_used and soln_date show 0 differences across all 660 rows. No DT-only objects exist.
- Physics. My own code (`_referee_audit/own.py`) works from the raw per-object cache with S/c = 4.54e-6 and 1 au/d2 = 20.0400 m/s2. It reproduces every flag: 2020 GE (A/m 7.786e-4, ρ 0.4413), 2016 NJ33 (0.0244), 2016 GW221 (0.4226), 2013 BA74 (0.0883), 'Oumuamua (1.2316 m²/kg), 2008 GO98 (A2 at 16,665× the ceiling), 2012 UR158 (2.93×, 78σ), 2003 RM (2.16×, 59σ) and 2016 TA56 (4.169×, 6.8σ). 2020 WY (0.5053) is correctly unflagged. No missing flags.
- Round-1 fixes are real. The Marsden g(r) default (A5) is in the code, census.csv has a `g_law` column, and the hardware headline in REPORT.md now states the 2020 GE amended match. The hardware sensitivity script exists (51/642 = 8% chance matches), C3 is relabelled a sensitivity table, a dark-comet table with sources is present, and the 2007-tracklet caveat is written out. The freeze hash is given.
- The authors correctly rejected round 1's A/m claim for 2023 NM. 2.70e-9 au/d2 gives 0.0119 m²/kg (my check: 0.01192), so the factor against 2020 GE is 15, not 170.
- Dark-comet membership. The Seligman et al. 2024 tables (arXiv:2412.07603, HTML version) list exactly these 14 objects, with 2012 UR158, 2001 ME1, 2005 UY6 and 1998 FR11 outer, and 2013 BA74, 2016 GW221 and 2013 XY20 inner. 2016 TA56 is not in them. I read this through a fetch tool's summary, not the raw tables, but it agrees with the authors' list and my own knowledge of the 2023 papers.
- Language is restrained. I found no technosignature claims. The ladder tops out at L3.

**What fails or is overstated (all non-fatal)**
1. "No flagged object matches known hardware" is still used as a headline in `.zenodo.json` and in the claim under review. The pipeline output says otherwise: `hw_match_amended = True` for 2020 GE (D_SH 0.047, "2023 NM (debris)"). REPORT.md is honest about it; the release metadata is not.
2. Amendment A1 criterion (iii) calls any hardware within 0.02 au of Earth "Earth-bound". It removes Sun–Earth L1/L2 craft (IMAP at 0.0086 au was rejected for 2020 GE). That is not Earth-bound in the sense that makes elements meaningless (LEO). It removes exactly the kind of Earth-co-orbital hardware a SETI screen should keep. No class changes, but the rule is mislabelled and over-broad.
3. FREEZE.md names the metric "Southworth–Hall"; it is Southworth–Hawkins (the code docstring is right).
4. 2016 TA56: the authors did not notice that the current JPL solution (2026-06-17) was produced by a named analyst ("Davide Farnocchia", `producer` field), not by the automatic pipeline. JPL has therefore hand-fitted an A2 with the Marsden law to a 6.8σ, 4.2× ceiling object, the same treatment as the dark comets. This does not change L3, but it is the strongest piece of evidence for the "dark comet candidate" reading and should be reported. The open check (refit without the 2007 one-night tracklet) is still not done; it is honestly disclosed.
5. "Pre-registered" is overstated. The freeze was written 25 minutes before computation on the same day and is self-timestamped. The authors had already seen the A1 head of the list, 2009 BD's record, the Pluto A/M values and literature densities. Six amendments are all post-outcome. The dark-comet list and the activity-search procedure are not in the freeze.
6. Internal documents are in the release bundle. `LAUNCH_FACTS.md` ("Lane rule", "orchestrator", "Never say") and `STATUS.md` ("B_sbdb_area_mass", "Next: referee r2") are process notes. `.zenodo.json` and CITATION carry the author's name and ORCID; that is deliberate authorship, but confirm it is intended.
7. The C1 pass is weak (consistency inside wide intervals, not reproduction). This is disclosed.

None of these overturn the nine flags or the classes.

## 2. Detailed audit

### (a) Pre-registration
- The frozen method is specific: queries, field list, radiation-pressure model, albedos, ceiling formula, thresholds, controls, ladder. I could implement it from FREEZE.md alone, and the code follows it.
- Gaps: the activity check has no source list or procedure, and the dark-comet list is not enumerated. Both were filled in later. The disclosure of what was seen first is candid.
- Amendments A1–A6 are labelled post-outcome, and both frozen and amended classes are published. A1 only removes hardware matches. That favours "no hardware", which is conservative with respect to any artificial reading; its one effect is moving 2016 NJ33 from L2a to L2b, and that move is justified (Hope launched after first observation). A2 and A3 add controls and substitute Bennu. A5 (g(r)) changes no 1 au number. No amendment changes a conclusion in the authors' favour.
- A1 (iii) is the one amendment that is not physically precise (see §1 item 2).

### (b) Physics
- Conversion, S/c, units, sphere density and H→D agree with my code to all printed digits (values above). The reflectivity convention (ρ_refl = 0) gives the lowest density, with a Lambertian sensitivity: 2020 GE becomes 0.48.
- A sphere is the right direction for the screen. A non-spherical body of the same A/m has higher density, so the screen is biased toward flagging.
- The Yarkovsky ceiling a_t ≤ (A/m) S/c with ρ = 1 g/cm3 and p = 0.5 is a defensible hard upper bound: the transverse thermal acceleration cannot exceed the absorbed momentum flux. It is deliberately generous (real ξ ≈ 0.01–0.5; Apophis and Bennu sit at about 2%). g(1 au) = 1 for all 642 records, so comparing at 1 au is correct. For the 8 Marsden-law records and 'Oumuamua the ceiling (∝ r⁻²) and the fitted law differ away from 1 au; the report now says so.
- 'Oumuamua's A1 is an outgassing-type term in JPL's fit, so its density is a formal number. The report says this.
- For 'Oumuamua the A2 nominal ratio is 3059×, but A2/σ gives only 0.6σ excess, so it is correctly a nominal A2 flag and a robust A1 flag.

### (c) Controls
- C1 values are as given in `controls.md`. Offsets from published central values are 12–26%. The 2009 BD low-Gamma pass relies on the Lambertian factor and lands about 1 kg/m3 inside. The Micheli 2012 2009 BD solution is a disclosed failure, as is the Micheli 2014 arithmetic (0.49 vs 0.64). I could not re-verify the cited Mommert/Micheli numbers from open sources here. They match my recollection (2009 BD high-Γ D 4 m, ρ 1.7; 2011 MD D = 6 m, ρ 1.1). The acceptance criterion is met in letter; "reproduced" should read "consistent within wide uncertainties", which REPORT.md already states.
- C2: I checked the Pluto pages. 2020 SO shows `A1: 2.87e-9 +/- 9.29e-12` and H 28.5; 2018 AV2 shows AMR 0.014483 ± 0.000901 and H 28.9; Tesla AMR 0.01287 ± 0.000429 and H 25.4; Hope booster AMR 0.044919 and H 26.2; 2010 KQ AMR 0.0076973 and H 29.1; 6R10DB9 AMR 0.0010917 and H 29.6; J002E3 AMR 0.0084247 at epoch 2003 Mar 2. All match the code. J002E3's page also gives "about 0.00902" and 0.0092281 at other epochs, and a geocentric H near 26.0; the authors chose 0.0084247 and H 26.4. The effect is small and in the flagging direction. J002E3 H = 26.4 and the 2018 AV2/2020 SO H lines were not all findable by my grep and remain partly unverified.
- C2b Horizons records: 2023 NM debris A1 = 2.6965e-9 with H 30.012; 2020 SO (1966-084B) is fitted with A1 plus gas jets and H 28.444. Values match the code. Note the Pluto objects were identified as artificial largely from high A/M, so the control is partly circular (the report says so).
- C3 sensitivity table is arithmetic on the flag definition and is labelled so. It shows nothing about the fits themselves.

### (d) Completeness
Confirmed (see §1). The per-object sample matches (soln_date identical). The problem's 12-06 counts equal the 12-13 counts. AMRAT-fitted objects cannot be listed via the API; the report states this.

### (e) Flagged objects
- 2008 GO98 = 362P: active comet. Correct.
- 2003 RM, 2012 UR158, 2016 NJ33, 2013 BA74, 2016 GW221: published dark comets, as above. 2013 BA74 (A1/σ 0.13) and 2016 GW221 (0.53) are rightly L1.
- 'Oumuamua: L3 is consistent with the frozen ladder. It is an interstellar object whose acceleration is fitted as outgassing; "not explained by the stated checks" is a ladder artifact and the text explains it.
- 2016 TA56: record checked. It is an Apollo, kind "an", with no comet designation. A2 = −3.1858e-12 ± 3.58e-13, 94 observations over 6844 days (2007-09-14 to 2026-06-10), condition code 0, rms 0.43, producer a named JPL analyst. A web search found no activity report or dark-comet listing, and the 2024 tables do not include it. H = 18.13 puts it in the outer-dark-comet H range (about 16–21). The authors' checks are adequate; what they missed is the hand-fit producer (item 4). The 0.9 mag and single-night-tracklet caveats are properly reported.
- 2020 GE: A1/σ 14, ρ 0.441. Joint A1+A2 fit (A2 = −1.94e-12, far below the ceiling). The automatic-pipeline solution date is stated. The a = 0.987 au, e = 0.05, i = 1.7° orbit is Earth-like; the hand rejection of the 2023 NM debris (15× A/m) is valid. L1 is reasonable. Note that no activity or identification search beyond a web search was possible.
- No missing flags found; near-threshold objects are 2020 WY and the unflagged outer dark comets (0.65–0.75 of ceiling).

### (f) Hardware check
- D_SH is correct. The code matches the Southworth–Hawkins formula (I21 via chord, Π21 via the cos((i1+i2)/2) term); the tests check identity, node wrap and symmetry, and the e-term. It is correctly named in the code but misnamed in FREEZE.md.
- Threshold 0.10 is a convention from meteoroid-stream work. The authors measured its weakness: same-object Horizons-vs-Pluto D_SH of 0.065 for 2020 SO, and 8% chance matches. A real match would be caught only if the hardware is in the 263 Horizons or 38 Pluto element sets and has not changed orbit. That is stated.
- The A1 rejections are correct for launch-after-first-observation and simulations. Mir/LEO rejection is correct. The 0.02 au rule also removes L1/L2 craft (item 2), which is wrong in principle.

### (g) 2005 VL1 / Venera 2
Numbers verified: A1 = −8.30e-10 ± 7.59e-10, so A/m = 0.005 gives 1.13e-9 (2.6σ) and 0.01 gives 2.27e-9 (4.1σ). |A2| is 0.024 of the ceiling. The papers are described neutrally and correctly (Loeb & Cloete for; McDowell and Spada against). The assumed Venera 2 A/m range is flagged as an assumption. Fair. A1 and A2 are correlated in the fit, which the text does not mention.

### (h) What the test could and could not see
Mostly honest: AMRAT blind spot, catalogue cleaning, hardware sensitivity and "formal sigma only" are all stated. Mild overstatements remain in the "Could see" list ("a wide margin" applies only to the 23 A1 objects) and in the heading claim that no hardware is matched.

### (i) REPORT.md vs results
I found no numerical mismatch in the counts (23/637/642, 20 positive and 3 negative A1, 619 A2-only, F_A1 6 with 3 at 3σ, F_A2 4, 9 flagged), the ladder counts (L0 633/633, L1 3/3, L2a 1/0, L2b 3/4, L3 2/2), the A1 table, the 2016 TA56 numbers, or the controls. Text mismatches: `.zenodo.json` says "No flagged object matches known human hardware" while REPORT.md and `census.csv` say 2020 GE keeps an amended match; FREEZE says "Southworth–Hall"; REPORT §10 says the pipeline needs only the standard library, but the pipeline uses nothing outside it (OK) while tests and notebook need pytest/pandas (stated).

### (j) Acceptance criteria
- Exact queries/date/fields, every object with value, sigma, arc, n_obs: met.
- A/m and density at three albedos for all A1 objects, stated model: met.
- Reproduce two small NEOs within published uncertainties: met in letter, weakly (see (c)).
- Documented checks for every flagged object: met; the hardware check is weak and stated as such.
- At least three artificial objects flagged: met (6/6, plus 4/4 post hoc).
- Deliverables (CSV, notebook, note): met; the notebook wraps `run_all.sh`.

### (k) Release hygiene
- No local paths, secrets or tokens found in the text files, results or logs (grep for `/Users`, `/Volumes`). The author's name and ORCID appear in LICENSE, CITATION.cff and `.zenodo.json` (deliberate authorship).
- `LAUNCH_FACTS.md` and `STATUS.md` are internal process notes and should not ship. `src/__pycache__` is present though ignored by `.gitignore`.
- No "alien", "debunked" or technosignature claim. "Confirmed" appears only in the problem text for the 2020 SO identification. Keywords include "technosignatures", which fits the problem's framing.
- Data credits and licence statements for JPL, MPC, Project Pluto and SETI Commons are present. Redistribution of cached Project Pluto pages and MPC data should be checked against their terms.

## 3. Required fixes

**FATAL**
- None. The census, flags, classes and physics are reproducible and correct as computed.

**NON-FATAL**
1. Make the release metadata (`.zenodo.json`, any abstract) match REPORT.md: say that 2020 GE keeps an orbit match to a debris record that is rejected by hand, rather than "no flagged object matches known hardware".
2. Rename or redefine amendment A1 (iii). Either restrict it to genuinely Earth-bound (LEO/GEO/lunar) hardware, or report separately the L1/L2 craft it removes. Add a one-line statement that L1/L2 halo hardware is not excluded by physics.
3. Correct "Southworth–Hall" to "Southworth–Hawkins" in FREEZE.md (as an erratum in AMENDMENTS.md; FREEZE itself is frozen).
4. Report that the 2016 TA56 solution is hand-produced by a named JPL analyst with the Marsden law, and keep the 2007-tracklet refit as an explicit open item. Say that the dark-comet reading is supported but unconfirmed.
5. Describe the study as "self-registered on the same day, with post-outcome amendments" rather than plainly "pre-registered"; add the dark-comet list and activity-search procedure to the amendments as post-hoc.
6. Remove `LAUNCH_FACTS.md`, `STATUS.md` and `src/__pycache__` from the released bundle.
7. Note that J002E3's page offers several AMR values (0.00842–0.00923) and that the scored one was chosen from the page; confirm H for J002E3, 2018 AV2 and 2020 SO against the pages.
8. Keep "consistent within wide published uncertainties" wording everywhere for C1.

## 4. Verdict
The data, arithmetic, flags and classification are correct and reproducible, and the authors are candid about failures. What remains is wording and hygiene: a metadata headline that contradicts the pipeline output, one over-broad amendment, a missed provenance detail for 2016 TA56, a mislabelled freeze, and internal files in the bundle. No result changes.

VERDICT: REVISE
