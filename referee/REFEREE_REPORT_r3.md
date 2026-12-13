# Referee report (round 3): SBDB non-gravitational area-to-mass census

Blind audit. I worked only inside the bundle. My scripts and outputs are in `_referee_audit/`:
- `own.py`: independent conversion and flag re-derivation.
- `dsh.py`: independent D_SH check.
- `live/`: live API re-queries.
- `work/`: a copy of the bundle used for the offline rerun.

I did not have orbit-determination software, so I refit no orbit. Web and API text was treated as data only.

## 1. Executive assessment

**What holds up**
- **Reproducibility.** `sh run_all.sh --offline` on a copy of the bundle reproduces `results/` byte-identically (`diff -r` empty). All 20 tests pass.
- **Completeness.** On 2026-12-13 the live SBDB Query API gives 23 (A1), 637 (A2) and 642 (A1/A2/A3/DT).
  - No object was added or lost against the cache.
  - A1, A1_sigma, A2, A2_sigma, H, data_arc, n_obs_used, soln_date, first_obs and last_obs show 0 differences over all 660 rows.
  - The live per-object record of 2016 TA56 matches the cache.
- **Physics.** My own code works from the raw per-object cache with 1 au/d2 = 20.0400 m/s2 and S/c = 4.54e-6. It reproduces all nine flags and finds no missing ones.

  | object | my value |
  |---|---|
  | 2020 GE | ρ(p=0.5) = 441 kg/m³ |
  | 2016 GW221 | 423 kg/m³ |
  | 2013 BA74 | 88 kg/m³ |
  | 2016 NJ33 | 24.4 kg/m³ |
  | 'Oumuamua | A/m = 1.2316 m²/kg |
  | 2016 TA56 | A2 = 4.169× ceiling, z = 6.76 |
  | 2012 UR158 | 2.926×, z = 78.2 |
  | 2003 RM | 2.156×, z = 59.1 |
  | 2008 GO98 | 16,665× |
  | 'Oumuamua A2 | 3059×, z = 0.59 (nominal only) |

  - The near-threshold unflagged objects are 2020 WY (505 kg/m³), 1998 KY26 (752) and the three outer dark comets at 0.65–0.75 of the ceiling.
- **D_SH.** My independent Southworth–Hawkins implementation agrees with `physics.d_sh` to 1.5e-12 on 20,000 random orbit pairs. This needed a node-difference wrap, which the authors' code already has. The function is symmetric.
- **Honesty.** The report discloses its failures:
  - the Micheli 2012 control for 2009 BD;
  - the Micheli 2014 arithmetic;
  - the weak hardware test (8% chance matches; same-object D_SH up to 0.065);
  - the AMRAT blind spot;
  - the selection effect;
  - the unfinished 2016 TA56 refit.

  No technosignature language is present. The ladder tops out at L3.

**What fails or is overstated (all non-fatal)**
1. **Control count is inflated in the release headlines.**
   - README and `.zenodo.json` say "Ten known artificial objects" fall in the flagged region.
   - C2 and C2b overlap: 2020 SO (Surveyor 2 Centaur) and the Tesla Roadster appear in both.
   - There are 8 distinct objects, not 10.
   - REPORT.md's "six of six … four of four" is correct as a count of fits, but the "ten objects" wording is not.
2. **Wrong MPC observation count for 2016 TA56.**
   - REPORT.md and `manual_checks.json` say "the MPC holds 125 observations".
   - The cached OBS80 has 125 lines, but 23 of them are the second ("s") lines of the satellite observations (C51).
   - The MPC holds 102 optical observations and JPL uses 94.
   - The conclusion is unchanged, but the number is wrong.
3. **Small count and value mismatches** (section 2(i)).
   - The Horizons/Pluto split is 264/37 in the data, against 263/38 in the text.
   - The 2020 CD3 A/m is quoted as 6.9e-4, while the census gives 5.99e-4 from SBDB A1.
4. **2016 TA56 remains unresolved.**
   - The A2 lever arm is a one-night 2007 tracklet plus 11 sparse observations in 2020–2026, and the refit without the tracklet is not done.
   - L3 plus "dark-comet candidate" is a fair description, and the text is appropriately hedged.
   - It is the only flagged result whose reality is unchecked. It should be stated as such in the summary and README, not only in section 6.
5. **"Pre-registered" in the claim brief.**
   - The documents correctly say "self-registered, same day, 25 minutes before computation".
   - The dark-comet list and the activity-search procedure are post hoc.
   - Wording should stay "self-registered".
6. **C1 is weak.** It is a consistency check inside wide published intervals, with a look-elsewhere margin: several published solutions and two reflectivity conventions. It is described honestly.

None of these changes the nine flags or their classes.

## 2. Detailed audit

### (a) Pre-registration
- **Specificity.** FREEZE.md fixes the query URLs and field list, the model, the albedo set, the ceiling formula, the thresholds, the controls and the ladder. I could implement it from the text alone.
- **Disclosure.** FREEZE.md's "what was seen before" list is candid: the A1 head of the list, the 2009 BD record, the Pluto A/M values and literature densities.
- **Timing.** The git log shows the freeze at 09:55, controls at 09:59 and the census at 10:18. It is self-timestamped and not externally registered, and the documents say so.
- **Amendments.** A1–A7 are labelled post-outcome, and frozen and amended classes are both published.
  - A1 only removes hardware matches. It moves 2016 NJ33 from L2a to L2b, which is justified because Hope launched after the first observation.
  - A5 (g(r)) changes no 1 au number.
  - A2 and A3 add or substitute controls.
  - No amendment moves a conclusion in the authors' favour. The nearest case is the 2020 GE hand rejection, which is a judgment call and is disclosed.
- **Gaps.** The 14-name dark-comet list and the activity procedure were not frozen. A7 says so.
- **Minor.** FREEZE says Q3 is "comets excluded by kind", but it is an A1/A2/A3 OR query. This is cosmetic.

### (b) Physics
- **Units and conversion.** 1 au/d2 = 20.0400 m/s2, S/c = 4.54e-6, A/m = A1·20.04/4.54e-6, ρ = 3/(4R·A/m), D = 1329 km/√p·10^(−H/5). My numbers match to all printed digits.
- **Reflectivity convention.** ρ_refl = 0 gives the smallest density, which is the conservative choice for a flag. The Lambertian sensitivity moves 2020 GE to 0.48 and flips no flag.
- **Sphere assumption.** A non-spherical body with the same A/m has a higher density, so the screen is biased toward flagging. This is stated.
- **Yarkovsky ceiling.**
  - a_t ≤ (A/m)(S/c) is a defensible hard bound. Thermal emission cannot carry more than the absorbed momentum flux, and a Lambertian emitter gives at most about 2/3 of it.
  - The ceiling uses ρ = 1 g/cm³ and p = 0.5 (smallest R, and it ignores the Bond-albedo reflected fraction), so it is generous.
  - Real ξ is about 0.01–0.5. Bennu (0.023) and Apophis (0.024) sit at 2%.
- **g(r) normalisation.** g(1 au) = 1 for all 642 records, so the 1 au comparison is correct. The ceiling and JPL's g(r) differ away from 1 au for the Marsden-law records (A5 states this).
- **'Oumuamua.** Its A1 is an outgassing term in JPL's fit. The density 1.7e-5 g/cm³ is a formal number, and the report says so.

### (c) Controls
- **Cited densities.** From a web search I could confirm Mommert et al. 2014 for 2009 BD (D = 2.9 ± 0.3 m; and 4 ± 1 m with ρ = 1.7 +0.7/−0.4 g/cm³). I could not independently verify the Micheli et al. 2012 and 2014 numbers (A/M 2.97e-4, ρ = 640). They match my recollection, and they are the numbers the authors report as only partially reproduced.
- **C1 results.**
  - 2009 BD: our ρ is 2091 (low-Γ, passes only with the Lambertian factor, 2401 against a lower bound of 2400), 1516 (high-Γ) and 767 (Micheli 2012, fails).
  - 2011 MD: 475 and 762.
  - The pass is "any one solution, either convention". That is a loose criterion, but it is disclosed, and it meets the spec's "within published uncertainties" in letter.
  - Our values sit 12–26% below the published central values.
- **C2 inputs.** I checked these against the cached Pluto pages:

  | object | value on page |
  |---|---|
  | 2020 SO | A1 = 2.87e-9 ± 9.29e-12, H 28.5 |
  | 2018 AV2 | AMR 0.014483 ± 0.000901, H 28.9 (element block; the machine-readable comment says 28.8) |
  | 2010 KQ | AMR 0.0076973, H 29.1 |
  | Hope booster | AMR 0.044919, H 26.2 |
  | Roadster | AMR 0.01287, H 25.4 |
  | 6R10DB9 | AMR 0.0010917, H 29.6 |
  | J002E3 | AMR 0.0084247 (also 0.00902 and 0.0092281 at other epochs); H 26.4 at the scored epoch, 26.0 elsewhere |

  - The Find_Orb constant 2.2654e-7 au/d2 per m²/kg equals S/c divided by 1 au/d2, so the AMR convention is the absorber convention and is consistent.
  - All six are flagged, with ρ = 3.1–68.5 kg/m³.
  - 6R10DB9 gives 608 kg/m³ and is correctly not flagged.
  - The H choices do not change any outcome.
- **C2b overlap.** C2b repeats two C2 objects. This is the count issue in section 1(1).
  - The two fits of 2020 SO differ by 24% in A/m (0.0127 against 0.0157).
  - This is informative about fit-to-fit scatter, but it is not an independent control.
- **C3.** I checked the figures:
  - Apophis 0.0244 and Bennu 0.0228 of the ceiling.
  - 0 of 637 flagged at k ≤ 1.
  - 633 of 637 at k = 1.5; 635 at k = 10.
  - The four exceptions are 'Oumuamua, 2008 GO98, 2016 TA56 (k = 2.41) and 1998 FR11 (k = 1.50).
  - Median detection k = 1.010.
  - It is labelled a flag-definition sensitivity table, not an injection test, which is correct. It shows nothing about whether the JPL fits can separate a real excess from other unmodelled forces.
  - The C3 pass condition tests only that 0.5× and 1× are not flagged, which is true by construction. It is a weak control.

### (d) Completeness
Confirmed (see section 1). My re-query used `sb-kind=a` and the same A1|DF / A2|DF filters. The union is 642 and the A1/A2/A3/DT query is 642, so there are no DT-only objects. The census matches the problem's 12-06 counts. AMRAT-fitted objects cannot be listed through the API, which is stated. The cached per-object records are the same solutions as the live ones (soln_date identical for the sample I checked, including 2016 TA56, 2020 GE and the dark comets).

### (e) Flagged objects
- **2008 GO98 = 362P.** An active comet, flagged correctly.
- **2003 RM, 2012 UR158, 2016 NJ33, 2013 BA74, 2016 GW221.** Published dark comets. The two nominal ones (A1/σ 0.13 and 0.53) are correctly L1.
- **'Oumuamua.** L3 follows from the frozen ladder, and the text explains that this is a ladder artefact of an interstellar body fitted as outgassing.
  - REPORT section 8 lists "no A2 above the ceiling except…" but omits 'Oumuamua's nominal A2 (3059×, 0.6σ). This is a minor omission, because it is listed in section 5.
- **2016 TA56.**
  - Record checked live: kind `an` (Apollo), no comet designation, A2 = −3.1858e-12 ± 3.58e-13, 94 observations over 6844 d, condition code 0, rms 0.43, soln 2026-06-17.
  - `producer` is a named JPL analyst (Davide Farnocchia). The authors report this as "a JPL analyst".
  - The Marsden default law is confirmed in the Horizons record (ALN, NK, NM, NN, R0 present, AMRAT = 0, A1 = A3 = 0).
  - A web search found no activity report or dark-comet listing, so the authors' "no report" is supported.
  - Fit-quality caveats are real:
    - The MPC holds 102 optical observations (see section 1(2)), of which JPL uses 94.
    - Of the 102 observations, 12 are the 2007 tracklet (sites 568 and T14, one night, 2007-09-14); 79 are from 2016–2017; and 11 are sparse points in 2020 (2), 2022 (4, sites F52 at mag 23–24), 2025 (3) and 2026 (2).
    - The A2 therefore rests on one 2007 night and a few late points.
  - The authors' checks are adequate for the stated ladder. The missing refit is a real limitation, and I could not do it either.
- **2020 GE.**
  - A/m 7.79e-4 and ρ(p=0.5) = 441, which flips above 500 for an albedo or H change at the 0.2 mag level. The nominal flag is appropriate.
  - A2 is fitted too (A2/σ = 89, but 0.025 of the ceiling), so it is a joint fit.
  - Amended hardware candidates at D_SH ≈ 0.046–0.047 are Aditya-L1, IMAP, SWFO-L1 and "2023 NM (debris)". All are L1 or Earth-like objects, and the launch-date clause removes the first three.
  - The surviving debris record has launch year unknown. The authors reject it by hand on A/m (0.0119 against 7.8e-4) and on a (0.956 against 0.987 au). That is reasonable, and it is disclosed. Because the debris launch date is unknown, the screening step alone cannot reject it.
  - The automatic pipeline solution is from 2024-11-26 and has not been updated.
- **Missing flags.** None found. My count of nine flagged objects equals theirs.

### (f) Hardware check
- **D_SH.** The implementation is correct (section 1) and the tests cover identity, node wrap, symmetry and the e-term.
- **Threshold.** 0.10 is a convention from meteoroid-stream work. It is weak here, and the authors quantify that:
  - the chance background is 51/642 = 7.9% (reproduced);
  - the same-object Horizons/Pluto D_SH is up to 0.065 (reproduced);
  - hardware that has flown by a planet is missed (BepiColombo 0.36, Solar Orbiter 0.55).
- **A1 rejections.**
  - Rejections for launch after first observation and for simulations are correct.
  - The ranking by launch year uses the Pluto launch-year table in `census.py`. The entries I spot-checked against known missions (Kepler 2009, STEREO 2006, BepiColombo 2018, Hope 2020) are right.
  - The 0.02 au "Earth-bound" clause correctly removes Mir (LEO; 0.0000 au from Earth). It also removes L1 craft such as IMAP, which is not excluded by physics. A7 states this, and the launch-date clause covers the same case.
  - A real match to hardware on a heliocentric Earth-like orbit that is in neither Horizons nor Pluto would be missed.

### (g) 2005 VL1 / Venera 2
- **Fit values.** A1 = −8.30e-10 ± 7.59e-10 and |A2| = 0.024 of the ceiling. An assumed A/m of 0.005 gives A1 = 1.13e-9 (2.6σ above the fit), and 0.01 gives 2.27e-9 (4.1σ).
- **Papers.** The three papers are described neutrally and correctly: Loeb & Cloete for; McDowell and Spada against.
- **Caveats.** The assumed Venera 2 A/m is flagged as an assumption, which is fair. The A1–A2 correlation in the fit is not mentioned, which is a small omission.

### (h) What the test could and could not see
This section is honest overall.
- The "wide margin" for hardware-like A/m applies only to the 23 A1 objects and should be said so.
- The selection effect and the AMRAT blind spot are handled.
- "A real match would be caught" is not claimed; the opposite is stated.
- The 2016 TA56 fit leverage caveat belongs in the headline summary as well.

### (i) REPORT.md against the results files
Everything below matches.
- **Counts.** 23 / 637 / 642; 20 positive and 3 negative A1; 619 A2-only; F_A1 = 6 (3 at 3σ); F_A2 = 4; 9 flagged.
- **Ladder.** L0 633 / 633, L1 3 / 3, L2a 1 / 0, L2b 3 / 4, L3 2 / 2.
- **Other values.** The A1 table, all section 6 numbers for 2016 TA56 (4.17×, 7.6× at p = 0.15, ρ_max 240 kg/m³, T_J 2.69) and 2020 GE, the C3 figures, the C2/C2b densities, and the 51/642 background.

Mismatches:
1. "MPC holds 125 observations" is wrong; it is 102 (section 1(2)). It appears in REPORT.md and `manual_checks.json`.
2. "263 Horizons spacecraft with elements / 38 Pluto element sets" is 264 and 37 in `hardware_orbits.csv`. The total of 301 matches the run log.
3. "2020 CD3 A/m 6.9e-4" is the literature value; the census table gives 5.99e-4. This should be stated as "published" against "SBDB-derived".
4. "Ten artificial objects" (README, `.zenodo.json`) is 8 distinct objects (section 1(1)).
5. REPORT section 10 says the pipeline needs only the standard library. True: no `numpy` import in `src/`. Tests and the notebook need `pytest` and `pandas`, as stated.

### (j) Acceptance criteria
- **Queries.** Exact URLs, date and fields are recorded: met.
- **Tabulation.** All 660 rows (642 distinct objects) have value, sigma, arc and observation count: met.
- **A1 densities.** A/m and ρ at p = 0.03, 0.15 and 0.5 for all A1 objects (negative A1 reported as "not positive"): met.
- **Two NEOs reproduced.** Met in letter and weakly in substance (section 2(c)). "Reproduced" should read "consistent within wide uncertainties".
- **Flagged objects.** Documented checks exist. The hardware check is weak and says so. The activity checks were done, but the 2016 TA56 refit is unmet and is stated as unmet.
- **Three artificial objects.** Met (6 of 6 scored; 4 post hoc, 2 of them repeats).
- **Deliverables.** The CSV and the note are present. The notebook only wraps `run_all.sh`, which is thin but acceptable.

### (k) Release hygiene
- No local paths, usernames, secrets or tokens appear in the bundle outside the cached third-party data. The word "secret" occurs only in a cached JPL description of Hayabusa 2.
- The author name and ORCID appear in LICENSE, CITATION.cff and `.zenodo.json`. This is deliberate authorship.
- `STATUS.md`, `LAUNCH_FACTS.md` and `__pycache__` are absent. This is fine, but the task brief lists `STATUS.md` and the README mentions no such file. The fresh-clone note in REPORT section 10 points to a STATUS.md that is not in the release.
- There is no technosignature or alien claim. "Confirmed" appears only for external facts.
- Data sources are credited. Cached Project Pluto and MPC data stay under their own terms, and the LICENSE says so.
- The README says an AI referee checked the work and that no human has. That is the correct disclosure.

## 3. Required fixes

**FATAL**
- None. The census, flags, classes and physics are correct and reproducible.

**NON-FATAL**
1. Replace "ten known artificial objects" (README, `.zenodo.json`) with "eight distinct objects (ten fits; 2020 SO and the Roadster appear in both control sets)".
2. Correct the MPC count for 2016 TA56 to 102 observations (125 lines include 23 satellite offset lines), in REPORT.md and `manual_checks.json`.
3. Correct the hardware set counts to 264 Horizons and 37 Pluto sets, or explain the 263/38 split. Label the 2020 CD3 A/m of 6.9e-4 as a published value, and give the pipeline value of 6.0e-4.
4. State in the README and the headline paragraph that the 2016 TA56 A2 rests on one 2007 night and a few late points, and that the refit is undone. Either do the refit or say plainly that the result is unverified.
5. State that the REPORT section 8 "no A2 above the ceiling" list also excludes 'Oumuamua's nominal A2, or add it.
6. Keep "self-registered" and "consistent within wide published uncertainties" wording everywhere. Do not use "pre-registered" or "reproduced".
7. Note the weakness of the C3 pass condition (0.5× and 1× are unflagged by construction).
8. Remove the reference to a `STATUS.md` that is not shipped, or ship it.

## 4. Verdict
The data, arithmetic, flags and classification all check out against my own code and the live APIs. What remains is a set of small factual miscounts in release text and one honestly disclosed but unfinished check on 2016 TA56. No result changes.

VERDICT: REVISE
