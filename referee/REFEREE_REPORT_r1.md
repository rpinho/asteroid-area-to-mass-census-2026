# Referee report: SBDB non-gravitational area-to-mass census

Blind audit. I worked only inside the bundle directory. My scripts and downloads are in `_referee_audit/`. I ran the public JPL SBDB Query, SBDB per-object and Horizons APIs sequentially, plus a few web searches.

## 1. Executive assessment

**What holds up**
- `sh run_all.sh --offline` regenerates all 9 results files byte-identically from the cache, and the 19 tests pass.
- Completeness is confirmed. I re-queried the live SBDB Query API on the audit day. Q1 (A1) gives 23 rows and Q2 (A2) gives 637 rows, with identical spkids and identical A1, A2, sigma, arc, n_obs and soln_date values to the cache. The union is 642 and nothing was added or lost since the cached query. Ten randomly chosen per-object records match the CSV for A2, sigma, arc, n_obs, H and soln_date.
- The physics is correct. My own code reproduces the A/m, density and A2-over-ceiling values to all printed digits for 2020 GE, 2016 NJ33, 2009 BD, 2011 MD, 'Oumuamua, 2016 GW221, 2020 WY and 2016 TA56 (details in section 2b).
- The Southworth–Hawkins D_SH implementation is symmetric to 1e-15 and agrees with an independent vector-based construction to 1e-13 on 5000 random orbit pairs.
- The nine flags re-derive exactly. A1 flags: 2008 GO98, 'Oumuamua, 2016 NJ33, 2013 BA74, 2016 GW221 and 2020 GE. A2 flags: 2008 GO98, 2003 RM, 2012 UR158 and 2016 TA56.
- The amendments are honestly labelled post-outcome, both frozen and amended classes are published, and the authors disclose several failures: the 2009 BD Micheli 2012 control, the Bennu substitution and the parser bugs.
- The language is restrained. Nothing reads as a technosignature claim, and the highest class the ladder can assign is L3.

**What fails or is overstated**
1. **g(r) assumption.** For 8 objects the SBDB record carries no g(r) constants: 1989 AC, 2001 ME1, 1998 FR11, 2005 UY6, 2008 GO98, 2003 RM, 2016 TA56 and 2012 UR158. The code writes `absent->r^-2 assumed` into the `g_source` column of `census.csv`. Horizons shows the JPL fit for 2016 TA56 uses the Marsden comet law (ALN 0.1113, R0 2.808, NM 2.15, NN 5.093, NK 4.6142), flagged "Non-standard or simulated/proxy model". The 1 au normalisation is unaffected (g(1 au) = 1.0000000), so the flags stand. But `census.csv` is wrong for these objects. FREEZE's statement that "Phi scales as r^-2, so for d = 2 the ratio is orbit-independent" does not hold for them, and `non_r2_g` in `summary.json` is empty only because of this assumption. The authors also miss that JPL's choice of the comet law for 2016 TA56, 2003 RM, 2012 UR158, 2001 ME1, 1998 FR11 and 2005 UY6 is itself evidence that JPL treated them as dark-comet-type fits.
2. **Hardware headline.** The Executive Summary says "No flagged object matches known human hardware once impossible matches are removed." But `census.csv` has `hw_match_amended = True` for 2020 GE (D_SH 0.047 to the Horizons record "2023 NM (debris)", launch year unknown). The body admits this and dismisses it by hand. The headline sentence is therefore not what the pipeline output says.
3. **Hardware test sensitivity.** The D_SH test is weak in the Earth-like orbit region, and no positive control for it was run. The same object, 2020 SO, gives D_SH = 0.065 between its Horizons end-of-ephemeris elements and its Project Pluto elements. That is already two thirds of the 0.10 threshold for one body seen at two epochs. A real match to an Earth-like hardware orbit could be missed, and unrelated pairs fall under the threshold (2020 GE at 0.047 to a debris record with A/m about 170 times larger). §8 says only that the test "is weak"; it should say how weak.
4. **Injection test (C3).** The "injection" is arithmetic. It tests whether (k·A2_max − A2_max)/sigma > 3, which is only the definition of the flag, and no signal is injected into astrometry. "Recovery rising with k" is guaranteed by construction. It is a useful sensitivity table (the median object is flaggable at 1.01 times the ceiling) but is not a test of the fitting pipeline. §8 "Could see: for A2, excesses a few percent above the ceiling" conflates formal sigma with the real ability of a fit to separate Yarkovsky from other forces.
5. **C1 control strength.** The "pass" is weak.
   - The published intervals are wide (about ±30–50%).
   - Offsets are 12–26%: 2009 BD high-Gamma 1516 vs 1700, 2011 MD 475 vs 640, 2011 MD Mommert 762 vs 1100.
   - The 2009 BD low-Gamma pass relies on switching to the Lambertian convention and gives 2401 vs a lower bound of 2400, which is a pass by 1 kg/m3.
   - The pass criterion (any of 2–3 solutions, either reflectivity convention) has a look-elsewhere advantage.
   - The 2009 BD Micheli 2012 control fails (767 vs 569–711), and the Micheli 2014 arithmetic is not reproduced (486 vs 640). Both are disclosed.
   - The criterion technically passes, but "reproduces published densities" should read "is consistent within wide published uncertainties".
6. **Dark-comet membership is hard-coded post hoc.** The list of 14 names in `census.py` is not in FREEZE.md, which cites only the three papers. I could confirm from search results only that the 2023 papers list 2003 RM, 1998 KY26, 2005 VL1, 2016 NJ33, 2010 VL65, 2006 RH120 and 2010 RF12, and that the 2024 paper names 1998 FR11, 2001 ME1 and 2003 RM. I could not confirm 2012 UR158, 2013 BA74, 2016 GW221, 2013 XY20 or 2005 UY6 with open access. These supply the L2b status of 2012 UR158 and the L1 labels of 2013 BA74 and 2016 GW221. The authors should add a table with paper, table number and population for each.
7. **Timestamp unverifiable.** FREEZE says it was committed (1d0a34b) before the sample was computed. This copy has no git history, so I cannot check that. Everything (freeze, run, amendments) is dated 2026-12-13.

None of these overturn the nine flags or the classification. They make the write-up somewhat stronger than the evidence.

## 2. Detailed audit

### (a) Pre-registration
The frozen method is mostly specific.
- The queries, field list, radiation-pressure model, albedo set, ceiling formula, thresholds, controls and ladder are explicit and I could implement them directly.
- Gaps: the activity check ("a literature or web report, searched by designation") has no pre-specified procedure or source list, and the dark-comet list is not enumerated.
- The disclosure section is candid: the authors had seen the first rows of the A1 list, the 2009 BD record, the Pluto A/M values and the literature densities. The controls were therefore not blind.
- FREEZE says Pluto A/M and H were read for C2, but the 2020 SO "A/M" actually comes from the page's printed A1 (2.87e-9) and then converted. That is acceptable and the numbers match the page.
- Amendments A1–A4 are all labelled POST-OUTCOME and the frozen classes are retained. A1 (hardware filters) moves one object, 2016 NJ33, from L2a to L2b. It can only remove matches. Each rejection is physically valid: Hope (2020), BepiColombo (2018) and Cert-2 (2024) launched after the first observation, and Mir is in low Earth orbit. This favours the "no hardware" conclusion but I find no unjustified step.
- A2 (post-hoc controls) and A3 (Bennu) are additions or substitutions disclosed as such. A2 helps the "controls pass" narrative, but the frozen C2 result already stands at 6 of 6.
- Missing amendment: the g(r) assumption (point 1 above) is not an amendment because it is not recognised as an issue.

### (b) Physics
I recomputed with my own code:
- Conversion: 1 au/d2 = 149597870700/86400² = 20.0399 m/s2. A/m = A1 × 20.0399 / 4.54e-6. Density = 3/(4R·A/m), with D = 1329 km/√p × 10^(−H/5).
- Sphere assumption: ρ = 3/(4R(A/m)) is exact for a sphere and A/m = πR²/m.
- Results agree to printed precision:

| object | A/m (m2/kg) | ρ(p=0.5) (g/cm3) |
|---|---|---|
| 2020 GE | 7.786e-4 | 0.4413 |
| 2016 NJ33 | 4.183e-3 | 0.02436 |
| 2009 BD | 2.474e-4 | 1.3448 |
| 2011 MD | 3.279e-4 | 0.9600 |
| 'Oumuamua | 1.2316 | 1.69e-5 |
| 2016 GW221 | | 0.4226 |
| 2020 WY | | 0.5053 |

- Reflectivity convention: the absorber (ρ_refl = 0) is the Find_Orb and spec convention and gives the lowest density. The Lambertian factor is reported as a sensitivity and is correct (0.441 × 1.087 = 0.480 for 2020 GE).
- The Find_Orb constant 2.2654e-7 au/d2 per m2/kg equals 4.54e-6/20.0399, so the AMR-to-A1 conversion is consistent.
- Yarkovsky ceiling: a_t ≤ Φ = (A/m)S/c is a defensible hard upper bound, since thermal re-emission cannot carry more than the incident momentum flux and this ignores the (1−Bond albedo) factor. Using ρ = 1 g/cm3 and p = 0.5 (the smallest D) makes it generous. At 1 au the normalisation is correct.
- Independent check for 2016 TA56: D = 444.7 m, A2_max = 7.64e-13 au/d2, ratio 4.169 and 6.76σ. This agrees.
- Weaknesses: A2 is treated as an r^-2 law and as orbit independent. For the 8 Marsden-law records the force falls steeply beyond about 2 au (g·r² is 0.43 at 2 au and 0.015 at 3 au) and rises to 1.107 times the r^-2 value at q = 0.59 au. This is a ceiling-direction effect of at most about 10% near perihelion and is much larger at aphelion. It does not remove the flags but it makes "orbit independent" false for them.
- The ceiling at xi = 1 has little power for km-size bodies at realistic xi (0.01–0.5). The report says this in §3 and §8, which is fair.
- H-to-D: standard, but it assumes H is accurate to 0.3 mag, which the report acknowledges.

### (c) Controls
- **C1.** I accept the numbers in `controls.md`. Published values for 2011 MD (Micheli 2014 ρ = 640 ± 330 kg/m3; Mommert D = 6 +4/−2 m, albedo 0.3) were confirmed by a web search. I could not verify the 2009 BD Micheli 2012 and Mommert 2014 numbers with open sources in this session, so I cannot confirm the quoted values (for example "p = 0.85" for the low-Gamma solution). See point 5 above for the strength of the pass.
- **C2.** Project Pluto pages in `data/raw/pluto/` give: 2020 SO A1 = 2.87e-9 and H 28.5; J002E3 AMR 0.0084247 and H 26.4; 2018 AV2 AMR 0.014483 ± 0.000901 and H 28.9; 2010 KQ AMR 0.0076973 and H 29.1; Tesla AMR 0.01287 and H 25.4; Hope booster AMR 0.044919 and H 26.2; 6R10DB9 AMR 0.0010917 and H 29.6. All match the code. The page for 6R10DB9 says the A/M is "way too low to be a rocket booster" and "looks a lot like a natural object", which supports the unscored label.
  - C2b: Horizons records give A1 3.557e-9, 2.696e-9, 2.970e-9 and 1.633e-9 with the quoted H values. These match.
  - Caveat: the Pluto objects were identified as artificial largely because of their A/M, so falling in the flagged region is close to tautological for the objects selected on high A/M. It tests the arithmetic, not discriminating power.
- **C3.** Apophis (0.0244 of ceiling) and Bennu (substituted published A2, 0.0228) are far below. The injection is arithmetic (point 4). The four objects unflaggable at 1.5 times match my calculation (1998 FR11 at 1.50, 2016 TA56 at 2.41, 2008 GO98 and 'Oumuamua at thousands).

### (d) Completeness
Confirmed (see section 1). I also re-ran a Q3 variant with `DT|DF` added: 642, with no extra objects. Eleven objects have A3. All H values are present. The Query API 2-significant-figure values agree with the per-object values (empty mismatch list). The problem's counts for 12-06 (23/637) equal the 12-13 counts.

AMRAT-fitted objects such as Bennu cannot be listed, and the report says so.

### (e) Flagged objects
- **2008 GO98 = 362P.** The comet alternate designation is correct and the L2b label is sound.
- **'Oumuamua.**
  - The A1 numbers match, and the JPL g(r) record is non-r^-2 (ALN 0.0408, R0 5, NM 2, NN 3, NK 2.6), with g(1 au) ≈ 1 as the code finds.
  - It is an interstellar object whose JPL A1/A2/A3 are outgassing-type terms, so treating A1 as radiation pressure is formal only. The report says so.
  - The decision to give it L3 ("not explained by the stated checks") is consistent with the frozen ladder.
  - Placing it in a "stated checks" list next to asteroids is a category oddity, but the labelling is honest.
- **2016 TA56.**
  - My SBDB query confirms the record: A2-only, −3.186e-12 ± 3.58e-13, 94 observations over 2007-09-14 to 2026-06-10, condition code 0, rms 0.43, soln date 2026-06-17. Kind is an asteroid with no comet alternate designation, and I found nothing on the web, so I cannot name a missed activity report or published listing.
  - The MPC cache has 125 observations (12 in 2007, 50 in 2016, 52 in 2017, 2 in 2020, 4 in 2022, 3 in 2025, 2 in 2026). This matches the authors' counts.
  - **A feature the authors miss:** JPL's model for 2016 TA56 carries the Marsden comet g(r). So JPL itself fitted it as a cometary-type non-gravitational force, like 2003 RM, 2012 UR158, 2001 ME1, 1998 FR11 and 2005 UY6, which support its being dark-comet-like.
  - The 12 observations of 2007 are a single night (about 1 h) at 568 and T14, nine years before the discovery. I queried Horizons for the JPL solution at the first of them: Horizons gives RA 02 25 23.74 and Dec −04 30 04.2, against the observed 02 25 23.74 and −04 30 04.4. So the 2007 data are in the fit and consistent with it. Horizons predicts V = 23.08 against the reported 22.2, a 0.9 mag difference that the authors do not discuss.
  - Not done and required: a refit without the 2007 tracklet, or at least a statement of how the A2 changes. Only the JPL fitting software could do this, so the authors should state it as an open check rather than the leading explanation being "weak outgassing".
  - The comet-like Tisserand parameter (T_J = 2.69 using the object's own elements) is checked and correct.
- **2020 GE.**
  - The A1 and A2 values and the 0.441 g/cm3 density agree with my own code. A1/sigma is 14.
  - The solution is dated 2024-11-26 with last observation 2024-11-22, produced by an automatic pipeline ("Otto Matic"), so it is not a hand-reviewed fit. The report does not state this. A refit with newer data would help.
  - The authors' argument against the 2023 NM debris match (semi-major axes differ) is valid but weaker than the available one: the debris record has A/m 0.134 m2/kg, about 170 times larger than 2020 GE's 7.8e-4, so the two cannot be the same body.
  - Nominal L1 is a reasonable classification.
- **2016 NJ33, 2013 BA74, 2016 GW221, 2003 RM, 2012 UR158.** The labels follow the published-list assumption; see point 6 above. 2013 BA74 and 2016 GW221 have A1/sigma of 0.13 and 0.53 and carry no weight. The `rejected` reasons in `census.csv` are as the amendment states.
- **Missing flags.** None found. Objects close to the line: 2020 WY (0.505 g/cm3), the outer dark comets 2001 ME1, 1998 FR11 and 2005 UY6 (0.65–0.75 of the ceiling), and 2006 VC and 2010 LU108 (0.31–0.34). The report discusses the dark comets. A negative A1 (Toutatis, 2005 VL1, 2013 XY20) is not flagged, which is correct.

### (f) Hardware check
- D_SH is implemented correctly (section 1).
- The threshold of 0.10 is conventional for meteoroid streams. For hardware in Earth-like orbits, nodes and perihelia precess quickly, so a single epoch per craft makes matches unreliable in both directions (section 1, point 3).
- The A1 rejections are correct on their stated grounds (launch after first observation, Mir in LEO, simulation entries). Unknown launch years are not filtered, which is conservative. The 0.02 au Earth-bound test uses one epoch per craft.
- A real match would be caught only if the hardware is in Horizons or the 38 Pluto element sets, its elements at the sampled epoch are close, and it is not in LEO or in an Earth-bound orbit. This is not shown by any positive control for the matching step.

### (g) 2005 VL1 and Venera 2
- The numbers check out. In the current solution A1 = −8.30e-10 ± 7.59e-10 and |A2| = 8.3e-13 ± 5.6e-13, 0.0236 of the ceiling. An A/m of 0.005 gives A1 = 1.13e-9, which is 2.6σ above the fit, and 0.01 gives 2.27e-9 (4.1σ).
- The citations are plausible and are described neutrally: Loeb and Cloete (arXiv:2503.03552) proposing the match, McDowell (2503.07972) and Spada (2503.09137) arguing against. The report is fair.
- Weakness: the argument rests on an assumed A/m range for Venera 2 that was not computed from its mass and area, and A1 is correlated with A2 in the fit. The report says the A/m range is assumed, which is honest.

### (h) What the test could and could not see
- The section is mostly honest. It states the AMRAT blind spot, the selection effect (2020 SO and 2023 NM were removed from the catalogue) and the single-epoch D_SH weakness.
- Overstated:
  - "Could see: excesses a few percent above the ceiling for almost all objects" depends on formal sigma and the injection test, which is arithmetic.
  - "Human-hardware-like A/m ... with a wide margin" is fair for A1 objects but applies only to the 23 objects that have an A1 fit; a spacecraft in the asteroid catalogue would more likely carry A2 or no fit.
  - "No SBDB asteroid ... needs ρ < 0.5 except ..." is accurate as written.

### (i) REPORT.md numbers against results
I found no numerical mismatch. I checked the counts (23/637/642, 20 positive and 3 negative A1, 619 A2-only, F_A1 6, 3σ 3, F_A2 4, nominal A2 5, flagged 9), the ladder counts frozen and amended, the A1 table, the C2 and C2b densities and the 7–160 factor (0.0031–0.069 against 0.5), the 2016 TA56 numbers (4.2, 7.6, 6.8σ, 0.24 g/cm3, D 0.44–1.8 km, 125 vs 94 observations), the 2003 RM and 2012 UR158 densities (0.46, 0.34), the Lambertian 0.48, the 16,700 ceiling ratio, and the C3 numbers (633/637 and 635 at higher k, median 1.01).

Textual issues:
- The text says "five are published dark comets" while the summary has them as 2003 RM, 2012 UR158, 2016 NJ33, 2013 BA74 and 2016 GW221, which is consistent.
- FREEZE says "Records with another g(r) are listed", but the list is empty because of the g(r) assumption.
- `census.csv` `g_source` is wrong for 8 objects (point 1 above).
- §10 says the pipeline "needs only the Python 3 standard library", but `census.ipynb` and the tests need pandas and pytest (the notebook case is stated).

### (j) Acceptance criteria
- Exact queries, date and field list recorded: **met**. Every A1 or A2 asteroid is tabulated with value, sigma, arc and n_obs: **met**.
- A/m and density at three albedos for every A1 object: **met**.
- Two small NEOs reproduced within published uncertainties: **met in the letter**, with the caveats in point 5. 2009 BD and 2011 MD pass only through the broad published intervals, and the failure of Micheli 2012 is reported.
- Every flagged object with documented checks (activity, short arc, hardware): **met**, with the hardware check weaker than presented.
- At least three artificial objects pass through the same conversion and are flagged: **met** (6 of 6, plus 4 post hoc).
- Deliverables: CSV, notebook and note: **met**. The notebook only wraps `run_all.sh` and reads the CSV, which is acceptable.

### (k) Release hygiene
- I found no local paths, usernames or secrets in the report, source, results or logs. Searching the cache for `/Users`, `/Volumes` and `ricardo` found nothing.
- No technosignature language. Words such as "confirmed" appear only for the cited identification of 2020 SO in the problem text, and "artificial" appears only in control descriptions.
- Minor:
  - `tests/test_regressions.py` docstring says "SWARM_IT_RULES 4", which is an internal process reference and should be removed.
  - The REPORT heading "Grief: attacks on this result" is unusual.
  - There is no explicit data credit or licence statement for JPL (SBDB, Horizons), the MPC and Project Pluto. The repository redistributes cached Project Pluto HTML pages and an MPC observation file, so permissions or credit lines should be stated.
  - Two references (`parts2025seti`, `wright2024searching`) are unmatched, and the report says so.

## 3. Required fixes

**FATAL**
- None. The nine flags, the counts and the classification are reproducible and correct as computed.

**NON-FATAL, required before release**
1. Correct the g(r) handling. For the 8 records without constants use the Marsden law (Horizons confirms it), fix the `g_source` column and `non_r2_g`, and rewrite the FREEZE sentence about orbit independence. State that JPL's use of the comet law for 2016 TA56 and the outer dark comets is itself evidence of a cometary-type fit.
2. Rewrite the executive-summary hardware sentence to say what the pipeline gives: one flagged object, 2020 GE, still has an amended D_SH of 0.047 below the threshold, and was dismissed by manual argument. Add the A/m argument against the 2023 NM debris record (0.134 against 7.8e-4 m2/kg).
3. Quantify the hardware test's sensitivity. Report the D_SH of 2020 SO between its Horizons and Pluto elements (0.065), and add a positive control or state that matches in the Earth-like orbit region are unreliable.
4. Relabel C3 as a sensitivity table, not a recovery test, and remove the claim that it shows the pipeline recovers injected signals. Alternatively, inject into astrometry.
5. For 2016 TA56, report whether the A2 changes without the 2007 tracklet (or say it is not done), and mention the 0.9 mag brightness mismatch, the Marsden-law model and the single-night 2007 tracklet.
6. Add a table of dark-comet membership, with paper, table and population, and mark as unverified any entries you cannot source.
7. Describe the C1 pass as consistency within wide published uncertainties. State the offsets, and state that the 2009 BD low-Gamma pass relies on the Lambertian convention and lands 1 kg/m3 inside.
8. Note that the 2020 GE solution comes from an automatic pipeline and has not been updated since 2024-11.
9. Release hygiene: remove the "SWARM_IT_RULES" reference, add data credits and licence notes for JPL, MPC and Project Pluto, and make the dependency statement consistent.
10. Provide a verifiable freeze timestamp (a git tag or hash for FREEZE.md), since this copy has no history.

## 4. Verdict
The data, arithmetic and flags are sound and reproducible, and the authors are unusually candid about failures. The remaining problems are the wrong g(r) assumption for 8 records, a headline hardware statement the output does not support, an unvalidated hardware-matching step, a tautological injection test, and a weakly sourced dark-comet list. These need correcting but do not change the nine flags.

VERDICT: REVISE
