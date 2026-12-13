"""Hardware-match sensitivity (added after referee r1; AMENDMENTS A6).
(1) Same-object test: D_SH between the Horizons and the Project Pluto element sets of the same artificial object,
    taken at different epochs. A match test cannot be sharper than this.
(2) Chance-match background: fraction of all 642 census objects whose best hardware D_SH (simulations and
    later-launched hardware removed, no Earth-bound check) is below 0.10.
Run after hardware.py and census.py: python3 -I src/hw_sensitivity.py
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import census  # noqa: E402
import physics as P  # noqa: E402
import sbdb  # noqa: E402

RES = census.RES
PAIRS = [("1966-084B = 2020 SO (Centaur)", "-54054450", "66084b.htm", "passive"),
         ("SpaceX Roadster", "-143205", "18017a.htm", "passive"),
         ("MSL Centaur stage", "-760", "msl_cent.htm", "passive"),
         ("Kepler", "-227", "kepler.htm", "few manoeuvres"),
         ("STEREO-B", "-235", "stereo_b.htm", "manoeuvred"),
         ("Tianwen-1 (cruise)", "-9901491", "tianwea.htm", "manoeuvred"),
         ("BepiColombo", "-121", "bepi.htm", "manoeuvres and flybys"),
         ("Solar Orbiter", "-144", "sol_orb.htm", "manoeuvres and flybys")]


def main():
    hw = list(csv.DictReader(open(os.path.join(RES, "hardware_orbits.csv"))))
    el = lambda r: {k: float(r[k]) for k in ("q", "e", "i", "om", "w")}  # noqa: E731
    out = {"same_object": [], "background": {}}
    for name, hid, page, note in PAIRS:
        h = [r for r in hw if r["source"] == "Horizons" and r["id"] == hid and r["e"]]
        p = [r for r in hw if r["source"] == "ProjectPluto" and r["id"] == page]
        if not h or not p:
            out["same_object"].append({"object": name, "D_SH": None, "note": "missing"})
            continue
        ds = [P.d_sh(el(h[0]), el(x)) for x in p]
        out["same_object"].append({"object": name, "horizons_epoch_jd": float(h[0]["jd"]), "D_SH_min": min(ds),
                                   "n_pluto_sets": len(p), "history": note})
    rows = list(csv.DictReader(open(os.path.join(RES, "census.csv"))))
    hwl = census.load_hardware()
    n_lt = 0
    for r in rows:
        rec = sbdb.load_obj(r["spkid"])
        e = {x["name"]: sbdb.fnum(x["value"]) for x in rec["orbit"]["elements"]}
        o = {"q": e["q"], "e": e["e"], "i": e["i"], "om": e["om"], "w": e["w"]}
        fy = int(r["first_obs"][:4]) if r["first_obs"] else None
        best = min((P.d_sh(o, oo) for src, hid, nm, oo, info in hwl
                    if not info["simulation"] and not (fy and info["launch_year"] and info["launch_year"] > fy)),
                   default=float("inf"))
        n_lt += best < census.DSH_MATCH
    out["background"] = {"n_objects": len(rows), "n_best_DSH_below_0.10": n_lt, "fraction": n_lt / len(rows),
                         "note": "no Earth-bound filter; chance coincidences in orbital-element space"}
    json.dump(out, open(os.path.join(RES, "hw_sensitivity.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
