# AMENDMENTS to FREEZE.md

All results are reported under the frozen rules and, where an amendment changes anything, under the amended rules as well.

## A1 — hardware-match filters (2026-12-13, POST-OUTCOME)
Seen first: the frozen D_SH < 0.10 test matched 2016 NJ33 to the EMM Hope spacecraft, 2016 GW221 to BepiColombo,
2013 BA74 to Mir and 2020 GE to the Vulcan Cert-2 Centaur. Every one of these is impossible on its face: Hope (2020),
BepiColombo (2018) and Cert-2 (2024) launched after the asteroid was first observed, and Mir was in low Earth orbit
(its heliocentric osculating elements are meaningless). The frozen list also contained planetary-defence
simulation entries ("2015 PDC (simulation)" etc.).
Change: a candidate match (D_SH < 0.10) is rejected if (i) the entry is a simulation, (ii) its launch year is later
than the object's first-observation year, or (iii) it was within 0.02 au of Earth at its element epoch (one cached
Horizons geocentric-vector query per candidate). Unknown launch years are not filtered. Rejected candidates are
listed per object (column hw_candidates_rejected). Effect: 2016 NJ33 moves from L2a to L2b (it is a published dark
comet). No other class changes. Frozen and amended classes are both in results/census.csv (ladder, ladder_amended).

## A2 — extra artificial controls with JPL's own fits (2026-12-13, POST-OUTCOME)
While checking the matches we found Horizons object records for man-made objects that carry JPL non-gravitational
fits: 1966-084B = 2020 SO (A1 = 3.56e-9 au/d2), 2023 NM (identified debris, A1 = 2.70e-9), the SpaceX Roadster
(A1 = 2.97e-9) and the Luna-25 stage (A1 = 1.63e-9). They are passed through the same conversion as control C2b.
They are an addition, not a replacement: the frozen C2 controls are unchanged.

## A3 — Bennu substitution in control C3 (2026-12-13, POST-OUTCOME)
FREEZE C3 names Bennu, but its JPL orbit now uses a thermal model (AMRAT, RHO) and has no A2, so it is not in the
A2 list. We substitute its published A2 = -45.49e-15 au/d2 (Farnocchia et al. 2013) with H from its SBDB record.
Apophis is in the list and is used as frozen.

## A4 — parser bug fix (2026-12-13, POST-OUTCOME)
The Horizons major-body list parser required leading whitespace and dropped two spacecraft whose IDs fill the
column (e.g. -54054450, the Surveyor 2 Centaur = 2020 SO). Fixed; regression test in tests/. No class changed.

## A5 — g(r) for records without constants (2026-12-13, POST-OUTCOME, referee r1)
Eight records carry no g(r) constants (1989 AC, 2001 ME1, 1998 FR11, 2005 UY6, 2008 GO98, 2003 RM, 2016 TA56,
2012 UR158). The code assumed r^-2 for them. The Horizons record of 2016 TA56 shows JPL uses its default Marsden comet
law (ALN 0.1112620426, R0 2.808 au, NM 2.15, NN 5.093, NK 4.6142) in that case. Fixed: these records now use the
Marsden law (column g_law; summary.json non_r2_g lists them, plus 'Oumuamua with its own constants). Since g(1 au) = 1
for both laws, no number at 1 au changes and no flag or class changes. FREEZE.md's sentence that the A2 ratio is
orbit-independent holds only for r^-2 objects. For the Marsden-law objects the comparison is still made at 1 au; inside
about 2.8 au the Marsden law falls roughly as r^-2.15, close to the r^-2 of the ceiling. JPL's choice of the comet law
for these objects is itself a sign that they were fitted as cometary-type accelerations.

## A6 — hardware-test sensitivity, C3 wording, dark-comet sources (2026-12-13, POST-OUTCOME, referee r1)
- New script src/hw_sensitivity.py: D_SH between the Horizons and Project Pluto element sets of the same artificial
  object, plus the chance-match background over all 642 census objects. Descriptive only; no class depends on it.
- C3 "injection" is relabelled a sensitivity table: it applies the flag definition to k times the ceiling with each
  object's real sigma. It does not inject anything into astrometry and does not test the JPL fits.
- Dark-comet membership: all 14 names used in src/census.py are in Tables 1 and 2 of Seligman et al. 2024
  (arXiv:2412.07603); the earlier six (and 2003 RM) are in Seligman et al. 2023 and Farnocchia et al. 2023. The
  inner/outer labels for the seven objects new in 2024 follow that paper's size and orbit criteria.
- The freeze commit is identified in GIT_HISTORY_WORKING_REPO.txt (hash and time) and tagged `freeze` in the
  working repository.

## A7 — errata, scope and wording (2026-12-13, POST-OUTCOME, referee r2)
- Erratum: FREEZE.md says "Southworth–Hall D_SH"; the criterion is Southworth & Hawkins (1963), as implemented in src/physics.py.
- Scope of A1 (iii): the 0.02 au test removes craft near Earth, which includes Sun-Earth L1/L2 craft as well as
  Earth-orbiting ones. L1/L2 hardware is not excluded by physics. In this census the clause removed two candidates:
  Mir (low Earth orbit; 2013 BA74) and IMAP (Sun-Earth L1, launched 2025; 2020 GE). IMAP postdates 2020 GE's first
  observation (2020-03-29), so the launch-date clause would have removed it too.
- Post hoc, not frozen: the 14-name dark-comet list in src/census.py (FREEZE cites only the papers) and the activity
  search procedure for flagged objects (SBDB comet alternate designations, the published lists, a web search by
  designation, and for the L3 objects the MPC observation record).
- Wording: the study is self-registered. FREEZE.md was committed in this git repository the same day, before any
  density or Yarkovsky ratio was computed for the real sample (GIT_HISTORY_WORKING_REPO.txt), and was not lodged with
  an external registry. Post-outcome amendments are A1-A7.

## A8 — release packaging (2026-12-13, POST-OUTCOME, orchestrator; no result changed)

- The cached Project Pluto pseudo-MPEC pages (Bill Gray's work) are left out of the public release. `src/hardware.py`
  now writes the orbital elements it parses from them to `data/derived/pluto_elements.csv` and reads that file when the
  pages are absent. With the pages removed, `run_all.sh --offline` reproduces every results file byte for byte
  (checked 2026-12-13); a regression test covers the CSV path. The control A/M values were already hard-coded in
  `src/controls.py` with their page ids.
