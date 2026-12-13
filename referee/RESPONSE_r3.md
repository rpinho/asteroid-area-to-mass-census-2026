# Response to referee round 3 (verdict REVISE, no FATAL)

1. "Ten artificial objects" replaced by "eight distinct objects (ten fits)" in README, REPORT, .zenodo.json, LAUNCH_FACTS.
2. 2016 TA56: 102 MPC observations (125 lines include 23 NEOWISE satellite-position lines), JPL uses 94; corrected in
   REPORT and manual_checks.json. Per-year counts (2007: 12, 2016: 40, 2017: 39, 2020: 2, 2022: 4, 2025: 3, 2026: 2) verified.
3. Hardware set counts corrected to 264 Horizons and 37 Project Pluto element sets. 2020 CD3 A/m: published 6.9e-4,
   ours 6.0e-4 from the current JPL A1.
4. The 2016 TA56 flag is called unverified (one 2007 night, a few late points, no refit) in the REPORT headline,
   README, .zenodo.json and LAUNCH_FACTS. We have no orbit-determination software, so the refit is not done.
5. Section 8 now notes 'Oumuamua's nominal, non-significant A2.
6. "Self-registered" and "consistent within wide published uncertainties" kept throughout.
7. C3 pass-condition weakness stated (0.5x and 1x unflagged by construction).
8. The STATUS.md reference removed; the fresh-clone check is described in REPORT section 10.
