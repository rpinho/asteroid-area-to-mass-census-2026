# Response to referee round 1 (verdict REVISE, no FATAL)

1. g(r): fixed. Records without constants use JPL's default Marsden law (amendment A5); column g_law; summary.json
   non_r2_g lists the 8 records plus 'Oumuamua. No number at 1 au changed. REPORT sections 2-3 rewritten.
2. Hardware headline: rewritten. The summary now says 2020 GE keeps an amended match (2023 NM debris) and that we
   reject it by hand. Note: the debris A/m is 0.0119 m2/kg from its JPL A1 (2.70e-9 au/d2), a factor 15 above 2020 GE,
   not 0.134 as the report states.
3. Hardware sensitivity: added src/hw_sensitivity.py and results/hw_sensitivity.json (same-object D_SH for 8 objects;
   chance-match background 51/642 = 8%). REPORT section 8.
4. C3 relabelled a sensitivity table (A6); "could see" line rewritten in terms of formal sigma.
5. 2016 TA56: single-night 2007 tracklet (1.3 h), 0.9 mag brightness offset, Marsden law, and the refit without the
   2007 tracklet stated as an open check we could not do.
6. Dark-comet table with sources added (all 14 names in Seligman et al. 2024 Tables 1-2, arXiv:2412.07603).
7. C1 described as consistency within wide uncertainties; offsets and the 1 kg/m3 low-Gamma margin stated.
8. 2020 GE automatic-pipeline solution date stated.
9. Hygiene: internal reference removed from tests; data credits and licence notes added (REPORT, LICENSE);
   dependency statement made consistent.
10. Freeze: GIT_HISTORY_WORKING_REPO.txt gives the freeze commit hash and time; tag `freeze` in the working repo.
