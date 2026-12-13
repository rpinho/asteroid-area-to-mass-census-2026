# FREEZE — pre-registration for SETI Commons `sol-sbdb-nongrav-area-to-mass-census`

Written 2026-12-13, before any implied density or Yarkovsky ratio was computed for the real sample.
Later changes go in AMENDMENTS.md, dated and marked pre-outcome or post-outcome.

## What was seen before this freeze (disclosure)
- One field-name probe of the SBDB Query API (A1 defined, no kind filter) printed the first ~12 rows
  (full_name, A1, A1_sigma), e.g. 2008 GO98, 1998 KY26, 2005 VL1, 2006 RH120, 2009 BD, 2010 RF12,
  2011 MD, 2012 LA, 2012 TC4. No H values, no densities, no A2 values were looked at.
- The per-object SBDB record of 2009 BD (a control) was read to learn the record structure.
- Project Pluto pseudo-MPECs for the artificial controls were downloaded and read (A/M, H).
- A literature check gave published A/M and densities for 2009 BD, 2011 MD and the dark-comet lists.

## Hypothesis
H0 (null, natural): every JPL non-gravitational term on an SBDB asteroid is produced by a natural body:
radiation pressure on a rock of ordinary density, Yarkovsky drift, or outgassing below dust-detection
limits (dark comets). H1 (screen): some fitted term needs an area-to-mass ratio that no rock of
bulk density >= 0.5 g/cm3 (A1) or >= 1 g/cm3 at full Yarkovsky efficiency (A2) can give at any
albedo in {0.03, 0.15, 0.5}. A flag is a screen result, not a claim of artificiality.

## Data: exact queries (query date = the day the census script runs; recorded in results/query_meta.json)
Base URL `https://ssd-api.jpl.nasa.gov/sbdb_query.api`, parameters (URL-encoded by the script):
- `fields=spkid,full_name,pdes,name,prefix,kind,neo,pha,class,H,diameter,albedo,e,a,q,i,om,w,epoch,A1,A1_sigma,A2,A2_sigma,A3,A3_sigma,DT,DT_sigma,data_arc,n_obs_used,n_del_obs_used,n_dop_obs_used,first_obs,last_obs,condition_code,rms,two_body,source,producer,soln_date`
- `sb-kind=a`
- Query Q1: `sb-cdata={"AND":["A1|DF"]}`; Query Q2: `sb-cdata={"AND":["A2|DF"]}`.
- Q3 (cross-check, comets excluded by kind): same fields, `sb-cdata={"OR":["A1|DF","A2|DF","A3|DF"]}`.

The census sample is the union of Q1 and Q2. For every object in it, one call to
`https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=<spkid>&full-prec=1&phys-par=1&discovery=1&alt-des=1`
gives full-precision A1, A2 (value, sigma, kind EST/SET), the g(r) constants (ALN, R0, NM, NN, NK),
the orbit comment, H and alternate designations. Values are taken from this per-object record; the
Query API values (2 significant figures) are a cross-check. Only parameters with kind EST count.
Every response is cached in data/raw/ and the pipeline can run fully from cache.

## Radiation-pressure model (A1)
- Acceleration at 1 au: a1 = A1 * g(1 au), with g(r) = ALN (r/R0)^-NM (1 + (r/R0)^NN)^-NK from the
  record (g(1 au) = 1 for the standard r^-2 and Marsden normalizations; computed, not assumed).
- Units: 1 au/d^2 = 149597870700 / 86400^2 = 20.0399 m/s^2.
- S_1au / c = 4.54e-6 N/m^2 (S = 1361 W/m^2), as in the SETI Commons spec.
- A/m = a1 / ((1 + rho_refl) S/c). Primary: rho_refl = 0 (perfect absorber, the convention of Find_Orb,
  Micheli et al. and the spec example; it gives the largest A/m and so the lowest density).
  Sensitivity: Lambertian factor (1 + 4 A_B / 9) with Bond albedo A_B = q p, q = 0.290 + 0.684 G = 0.393 (G = 0.15).
- Diameter: D = 1329 km / sqrt(p) * 10^(-H/5), p in {0.03, 0.15, 0.5}; H from the per-object record.
- Bulk density of a sphere: rho_bulk = 3 / (4 R (A/m)), R = D/2. Highest (most natural-favourable) at p = 0.5.
- A1 <= 0 is unphysical for radiation pressure: no density is computed; status "A1 not positive".

## Flags
- F_A1 (spec flag): A1 EST, A1 > 0, and rho_bulk(p = 0.5) < 0.5 g/cm3 at the A1 point value.
  Robustness tag: F_A1_3sig if the density computed from (A1 - 3 sigma) is still < 0.5 g/cm3 (and A1 - 3 sigma > 0).
  Objects with A1/sigma < 3 that are flagged at the point value are reported as "nominal flag, A1 not significant".
- Yarkovsky maximum (A2): the hard physical ceiling on the transverse thermal acceleration is the whole
  absorbed-and-re-emitted momentum flux, a_t <= Phi = (A/m) S/c (Greenberg et al. 2020 efficiency xi <= 1;
  real bodies have xi ~ 0.01–0.5). With A/m = 3/(4 R rho), rho = 1 g/cm3 and R at p = 0.5 (smallest body,
  largest allowed drift):
  A2_max = 3 S/c / (4 R(p=0.5) * 1000 kg/m3), converted to au/d^2 at 1 au.
  Orbit dependence: JPL A2 is the 1-au value of an r^-d law (d = 2 by default; g(r) read from the record);
  Phi also scales as r^-2, so for d = 2 the ratio is orbit-independent. Records with another g(r) are listed.
- F_A2: A2 EST and (|A2| - A2_max) / sigma_A2 > 3. Computed for every object with an estimated A2
  (the spec asks for A2-only objects; A1+A2 objects are also reported, marked).
- For A2 objects we also tabulate the minimum A/m = |A2| / (S/c) (xi = 1) and the maximum bulk density
  compatible with Yarkovsky, rho_max = 3 S/c / (4 R |A2|), at p = 0.03, 0.15, 0.5.

## Checks on every flagged object
1. Activity: listed as a dark comet (Seligman et al. 2023 PSJ 4 35; Farnocchia et al. 2023 PSJ 4 29;
   Seligman et al. 2024 PNAS 121 e2406424121), a comet alternate designation in the SBDB record, or a
   literature/web report of activity (searched by designation; recorded with source).
2. Fit quality: short arc (data_arc <= 30 d), single apparition proxy (data_arc < 365 d),
   condition_code >= 6, normalized rms, number of observations, radar.
3. Known hardware: orbit similarity (Southworth–Hall D_SH) of heliocentric elements to (a) every spacecraft
   in the JPL Horizons major-body list (negative IDs), elements at the end of each ephemeris, and
   (b) Project Pluto heliocentric artificial objects; match if D_SH < 0.10. Also a by-name check.
4. Literature: published identifications (e.g. 2005 VL1 / Venera 2).

## Evidence ladder
- L0: no flag.
- L1: nominal flag only: A1 or A2 excess below 3 sigma, or short arc (<= 30 d) / condition_code >= 6.
- L2a: robust flag explained by known human hardware (spacecraft match or published identification accepted in the literature).
- L2b: robust flag with reported activity or published dark-comet status (natural: outgassing).
- L3: robust flag, multi-apparition, no activity report, no hardware match: "unexplained by the stated
  checks"; the leading natural explanation is still given (porosity, H error, undetected outgassing, model error).
- L4: independent physical evidence of artificiality (spectra, lightcurve, identification). Out of scope here.
No class means "artificial"; the highest class this test can assign is L3.

## Controls (run first; must pass or be explained before real flags count)
C1. Natural SRP densities (pass = our density, from the SBDB A1 for that object and the published diameter,
    falls inside the published 1-sigma interval for at least one published solution per object):
    - 2009 BD: Micheli et al. 2012 (D = 8 m at p = 0.12, rho ~ 640 kg/m3, A/M uncertainty 11%);
      Mommert et al. 2014 ApJ 786 148 low-Gamma (D = 2.9 +/- 0.3 m, rho = 2.9 +/- 0.5) and high-Gamma
      (D = 4 +/- 1 m, rho = 1.7 +0.7/-0.4 g/cm3).
    - 2011 MD: Micheli et al. 2014 ApJL 788 L1 (rho = 640 +/- 330 kg/m3 at H 28.0, p 0.12);
      Mommert et al. 2014 ApJL 789 L22 (D = 6 +4/-2 m, rho = 1.1 +0.7/-0.5 g/cm3).
    Also the arithmetic check: published A/M + published D reproduce the published density.
    Both rho_refl = 0 and the Lambertian factor are reported.
C2. Artificial objects through the same conversion (pass = rho_bulk(p = 0.5) < 0.5 g/cm3), A/M or A1 and H
    from Project Pluto pseudo-MPECs: 2020 SO (Surveyor 2 Centaur, A1 = 2.87e-9 au/d2, H 28.5),
    J002E3 (Apollo 12 S-IVB, AMR 0.0084247, H 26.4), 2018 AV2 (AMR 0.014483 +/- 0.000901, H 28.9),
    2010 KQ (AMR 0.0076973, H 29.1), Tesla roadster 2018-017A (AMR 0.01287, H 25.4),
    EMM Hope booster 2020-047B (AMR 0.044919, H 26.2). Find_Orb AMR is converted to A1 with its own
    SRP1AU = 2.2654e-7 au/d2 per m2/kg (absorber). At least three must fall in the flagged region.
    Reported, not scored: 6R10DB9 ("probable rock", AMR 0.0010917, H 29.6).
C3. Yarkovsky: Bennu (101955) and Apophis must not be F_A2. Injection: for every real A2 object,
    replace A2 by k * A2_max (k = 0.5, 1, 2, 5, 10) with its real sigma; report recovery fraction.
    Pass = 0 flags at k <= 1 and recovery rising with k. Randomized-sign nulls are not needed (|A2| used).
C4. Cross-check: Query API (2 s.f.) values agree with per-object values to rounding; counts vs spec (23 / 637 on 2026-12-06).

## Thresholds summary
rho_bulk(p = 0.5) < 0.5 g/cm3 (A1); (|A2| - A2_max)/sigma > 3 (A2); D_SH < 0.10 (hardware match);
short arc <= 30 d; single apparition < 365 d.

## What a null rules out
For each A1 object: bulk densities below the p = 0.5 value. For the population: that any published JPL
non-gravitational solution on an SBDB asteroid needs a density below 0.5 g/cm3 (A1) or a Yarkovsky
acceleration above the xi = 1 ceiling for 1 g/cm3 (A2). It says nothing about objects without a fitted
A1/A2, and the catalogue is already cleaned of identified hardware (selection effect).
