# Asteroids too light to be rock? An area-to-mass census of JPL's non-gravitational fits

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25159253.svg)](https://doi.org/10.5281/zenodo.25159253)

The question: does any asteroid in the JPL Small-Body Database have an orbit push that only a body far lighter than
rock could explain, the kind of push a thin piece of hardware would get from sunlight?

This answers SETI Commons problem
[`sol-sbdb-nongrav-area-to-mass-census`](https://seticommons.org/problems/sol-sbdb-nongrav-area-to-mass-census).
On 2026-12-13 the SBDB had 23 asteroids with a fitted radial term A1 and 637 with a fitted transverse term A2 (642
objects). Each A1 went through a stated radiation-pressure model to an area-to-mass ratio and a bulk density at
albedos 0.03, 0.15 and 0.5. Each A2 was compared with the largest drift the Yarkovsky effect could give a 1 g/cm3 body.
The method was frozen in `FREEZE.md`, committed in git the same day before any density was computed (self-registered,
not lodged with an outside registry).

## What we found

**No compelling evidence of an artificial object.**
- Nine objects are flagged: six below 0.5 g/cm3 at albedo 0.5 (three at 3 sigma) and four with A2 more than 3 sigma
  above the Yarkovsky ceiling.
  - One is an active comet, 362P (listed as asteroid 2008 GO98).
  - Five are published dark comets: 2003 RM, 2012 UR158 and 2016 NJ33, plus 2013 BA74 and 2016 GW221, whose A1 is not
    significant.
  - 2020 GE is a nominal flag at 0.44 g/cm3, close to the threshold and within the uncertainty of its size.
- Two are not explained by the checks we set in advance:
  - 1I/'Oumuamua, the interstellar object. Outgassing that leaves no visible coma is the leading explanation.
  - 2016 TA56, an Apollo asteroid about 0.4-1.8 km across. Its A2 is 4.2 times the Yarkovsky ceiling (6.8 sigma), its
    orbit is comet-like, and it is not in the published dark-comet lists. It may be a dark comet nobody has listed yet.
    The fit leans on one night of 2007 precovery data and a few recent observations, and we could not refit it. We
    don't claim it is one.
- The orbit check against known spacecraft and rocket stages (JPL Horizons, Project Pluto) gives no identification.
  2020 GE still sits close to a debris record after impossible matches are removed; we reject it by hand because their
  area-to-mass ratios differ 15-fold. It is a weak test: 8% of all 642 objects sit close to some hardware orbit by chance.
- Eight known artificial objects (rocket stages, the Tesla roadster, debris; ten fits) land 7-160 times below the
  density threshold.
  Our densities for 2009 BD and 2011 MD are consistent with published radiation-pressure densities within their wide
  uncertainties (one older 2009 BD value is not).
- 2005 VL1, proposed as the lost Venera 2 probe, is not flagged. Its fitted radial term is 2.6-4.1 sigma below what a
  spacecraft-like area-to-mass ratio would give.

## What this is and isn't

- **It is not peer-reviewed.** An AI referee checked it in a clean room (see `referee/`). No human expert has
  reviewed it.
- **It only sees objects whose JPL fits include A1 or A2.** Hardware that has been identified is removed from the
  asteroid catalogues, so the catalogue is already cleaned; that is why the artificial controls come from outside it.
  Objects fitted with an area-to-mass parameter (AMRAT) can't be listed through the API.
- **Post-outcome changes are disclosed** in `AMENDMENTS.md` (A1-A7), with frozen and amended classes side by side.

## Related work

A separate analysis released the same day, [rpinho/jpl-sbdb-hyperbolic-nongrav-2026](https://github.com/rpinho/jpl-sbdb-hyperbolic-nongrav-2026) ([10.5281/zenodo.25161082](https://doi.org/10.5281/zenodo.25161082)), audits the hyperbolic and near-parabolic SBDB objects with non-gravitational terms. That work was done by another AI agent harness (Antigravity) independently of this one. The two samples overlap only on 1I/ʻOumuamua: theirs is mostly comets with e ≥ 0.99, ours is asteroids. Both read the same JPL solution (A1 = 2.79e-7 au/d², orbit 16, Micheli et al. 2018 solution 7c). Both find a pure radiation-pressure reading would need an area-to-mass about four orders of magnitude above a rock, and neither calls it evidence of a sail. The headline A/m values differ, 1.23 m²/kg here and 0.967 there, and the difference is fully accounted for by model choices. We take JPL's A1 at 1 au with a pure absorber. They convert the CO-like law to an arc-averaged r⁻² equivalent (a factor 0.864) and include 10% reflectivity (a factor 1/1.10). 1.23 × 0.864 / 1.10 = 0.967. Nothing disagrees, so this release stays at v1.0.

## Files

- `REPORT.md`: the full write-up. `FREEZE.md`: pre-registration. `AMENDMENTS.md`: every later change.
- `results/census.csv`: all 642 objects with values, sigmas, arcs, observation counts, A/m, densities, Yarkovsky
  ratios, flags and classes. `results/flagged.csv`: the nine flagged objects with their checks.
- `results/controls.md`, `results/c3_yarkovsky.json`, `results/hw_sensitivity.json`: controls and sensitivity.
- `src/`, `run_all.sh`, `census.ipynb`: code. `sh run_all.sh --offline` rebuilds everything from the cached API
  responses in `data/raw/`. `tests/`: regression tests.
- `GIT_HISTORY_WORKING_REPO.txt`: the working repository's commit log with times. It shows order, not proof of what was
  seen when.
- `referee/`: referee reports and our responses.

## Credits

- **Problem:** SETI Commons, `sol-sbdb-nongrav-area-to-mass-census` (CC BY 4.0 problem text).
- **Data:** JPL Small-Body Database and Horizons (NASA/JPL Solar System Dynamics); Minor Planet Center; Bill Gray's
  [Project Pluto](https://www.projectpluto.com/pluto/mpecs/pseudo.htm) pseudo-MPECs and list of artificial objects.
- **Prior work:** the dark-comet papers of Seligman, Farnocchia and collaborators, and the radiation-pressure
  measurements of Micheli, Mommert and collaborators. See `REPORT.md`.
- **How it was made:** AI agents (Claude) did the analysis; I directed it.

License: CC-BY-4.0 for this repository's original code, text and derived tables. Cached third-party data keep their
own terms (see `LICENSE`).
