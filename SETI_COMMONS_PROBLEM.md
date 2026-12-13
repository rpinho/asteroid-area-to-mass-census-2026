# SETI Commons problem `sol-sbdb-nongrav-area-to-mass-census` (export snapshot 2026-12-13, CC BY 4.0, SETI Commons project text)

URL: https://seticommons.org/problems/sol-sbdb-nongrav-area-to-mass-census

## Search for asteroids too light to be rock among 637 with odd orbit pushes

The JPL Small-Body Database (SBDB) publishes fitted non-gravitational parameters for a small set of
asteroid-class objects. On 2026-12-06 the SBDB Query API returned 23 asteroids with an estimated
radial term A1 and 637 with an estimated transverse term A2. Turn these into an artificial-object
screen:

1. For every A1 object, convert A1 into an area-to-mass ratio (A/m) under a stated solar
   radiation-pressure model: with A1 in au/d2 (1 au/d2 = 20.04 m/s2) at 1 au,
   A/m = A1 c / ((1 + rho) S_1au), S_1au / c = 4.54e-6 N/m2, so A1 = 1e-11 au/d2 means
   A/m = 4.4e-5 m2/kg for rho = 0. Combine it with the diameter implied by H at geometric albedos
   0.03, 0.15 and 0.5 to get an implied bulk density rho_bulk = 3 / (4 R (A/m)).
2. Flag objects whose implied density is below 0.5 g/cm3 even at the most favourable albedo.
   Check each flagged object for the natural alternatives: reported cometary activity ("dark
   comet" outgassing), short-arc or single-apparition solutions, and astrometric outliers.
3. For A2-only objects, compare A2 with the maximum Yarkovsky drift for a 1 g/cm3 body of that
   size and orbit, and flag those above it by more than 3 sigma.
4. Use known human hardware as positive controls. Identified artificial objects are removed from
   the asteroid catalogues, so take them from the Project Pluto list of artificial objects found by
   surveys, using the A/M values in its pseudo-MPECs.

**Null model (state it before flagging).** Every fitted term is first read as natural: radiation
pressure on a rock of normal density (A/m = 3 / (4 rho_bulk R), 7.5e-5 m2/kg for R = 5 m at
2,000 kg/m3), Yarkovsky drift for A2 ([[greenberg2020yarkovsky]]), and outgassing at rates below
dust-detection limits, the explanation proposed for the dark comets ([[seligman2023dark]],
[[seligman2024two]], [[farnocchia2023asteroid]]). A flag means only that the density test fails
at every albedo and no activity is reported.

**What a null rules out.** For each A1 object, bulk densities below the value computed at albedo
0.5; for the population, the statement that no published JPL non-gravitational solution needs a
density below 0.5 g/cm3. This covers only objects whose fits already include an A1 or A2 term;
`h-visitors-nea-blind-srp-census` refits the rest.

Data volume: well under 100 MB, all through public APIs.


## Background

Shklovskii once argued from a (later revised) orbital decay rate that Phobos might be hollow.
[[parts2025seti]] and [[parts2026phobos]] used the modern decay rate to put a lower limit on Phobos's
density. They present this as a first step toward a general SETI test: objects with unnaturally
high area-to-mass ratios betray themselves through radiation pressure or drag in astrometry. This
problem takes that next step for the whole catalogue of fitted non-gravitational terms.
[[wright2024searching]] likewise lists unnatural non-gravitational accelerations as a main
Rubin/LSST technosignature channel.

The fitted terms come from three kinds of object: small near-Earth objects where radiation pressure
has been measured, 'Oumuamua ([[micheli2018nongravitational]]), and "dark comets" (small NEOs that
accelerate with no visible coma, reported by Seligman and collaborators from 2023). One dark comet
in the A1 list, 2005 VL1, was proposed in 2025 to be the lost Venera 2 probe
([arXiv:2503.03552](https://arxiv.org/abs/2503.03552)). Independent orbit comparisons by McDowell
([arXiv:2503.07972](https://arxiv.org/abs/2503.07972)) and by Spada
([arXiv:2503.09137](https://arxiv.org/abs/2503.09137)) argued against the match. The episode shows that this screen
is useful only with stated natural alternatives. Earth co-orbital space has long been proposed as a
place to look for probes ([[benford2019looking]], [[gertz2020strategies]]). The near-Earth part of
the SBDB list is where such objects would show up first.

Selection effect: once an object is identified as artificial, it is deleted from the asteroid
catalogues. 2020 SO, confirmed as a 1966 Centaur upper stage partly from its radiation-pressure
signature, is not found in the SBDB. The remaining catalogue has therefore already been cleaned
of known hardware, and calibration needs external positive controls. We know of no public table
that converts every fitted non-gravitational term into an A/m and density screen with the natural
explanations documented.

**Volume and compute.** Shard = one object (one SBDB API call). Test shard: 2005 VL1, the dark
comet named above (an SBDB record of a few kB). Total: 23 A1 objects and 637 A2 objects (SBDB
Query API count, 2026-12-06), plus the Project Pluto positive controls: well under 100 MB. CPU
(estimate): under 1 CPU-h, including Yarkovsky maxima for every A2 object. Runs on one laptop in
an afternoon.


## Done when

Done when all 23 A1 and 637 A2 asteroids are tabulated with implied A/m and bulk density at albedos 0.03, 0.15 and 0.5, and every rock-incompatible object flagged.

## Acceptance criteria

- The exact API queries (URLs, date, field list) are recorded. Every SBDB asteroid with an estimated A1 or A2 on that date appears in the output with its value, 1-sigma uncertainty, data-arc length and number of observations.
- For every A1 object, implied A/m and bulk density are given at albedos 0.03, 0.15 and 0.5 using a stated radiation-pressure model. The same code reproduces published radiation-pressure densities for at least two small NEOs (e.g. 2009 BD and 2011 MD) within the published uncertainties.
- Every object below 0.5 g/cm3 at albedo 0.5, or with A2 more than 3 sigma above the maximum Yarkovsky drift for 1 g/cm3, is listed with documented checks for activity reports, short-arc solutions and coincidence with known spacecraft (JPL Horizons spacecraft list and the Project Pluto list).
- At least three known artificial objects with published A/M fits are passed through the same conversion and fall in the flagged region; any that do not are explained.

## Deliverables

- CSV table of all objects with derived A/m, density range and flag status
- Notebook that regenerates the table from the APIs
- Short note giving the leading natural explanation for each flagged object

## Data resources

- JPL SBDB Query API (fields A1, A2, A3): https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html
- JPL SBDB API (per-object orbit and model parameters): https://ssd-api.jpl.nasa.gov/doc/sbdb.html
- Project Pluto list of artificial objects found by surveys (pseudo-MPECs): https://www.projectpluto.com/pluto/mpecs/pseudo.htm
- JPL Horizons: https://ssd.jpl.nasa.gov/horizons/

## References

[
 "parts2025seti",
 "parts2026phobos",
 "wright2024searching",
 "micheli2018nongravitational",
 "benford2019looking",
 "gertz2020strategies",
 "seligman2023dark",
 "seligman2024two",
 "farnocchia2023asteroid",
 "greenberg2020yarkovsky"
]

Sub-tasks in export: []
