"""Controls C1 (natural SRP densities) and C2 (artificial objects). Writes results/controls.json and .md.
Run: python3 -I src/controls.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sbdb  # noqa: E402

ROOT = sbdb.ROOT

# Published solutions (FREEZE.md C1). rho in kg/m^3; interval = published 1-sigma range.
PUBLISHED = [
    {"obj": "2009 BD", "ref": "Micheli, Tholen & Elliott 2012, New Astron. 17, 446", "D": None, "H": 28.43, "p": 0.12,
     "AM_pub": 2.97e-4, "rho": 640.0, "lo": 640.0 * (1 - 0.111), "hi": 640.0 * (1 + 0.111),
     "note": "interval from the 11% A/M uncertainty only (no density interval printed)"},
    {"obj": "2009 BD", "ref": "Mommert et al. 2014, ApJ 786, 148 (low-Gamma)", "D": 2.9, "p": 0.85,
     "AM_pub": 1.8e-4, "rho": 2900.0, "lo": 2400.0, "hi": 3400.0, "note": ""},
    {"obj": "2009 BD", "ref": "Mommert et al. 2014, ApJ 786, 148 (high-Gamma)", "D": 4.0, "p": 0.45,
     "AM_pub": 2.2e-4, "rho": 1700.0, "lo": 1300.0, "hi": 2400.0, "note": ""},
    {"obj": "2011 MD", "ref": "Micheli, Tholen & Elliott 2014, ApJL 788, L1", "D": None, "H": 28.0, "p": 0.12,
     "AM_pub": 3.2e-4, "rho": 640.0, "lo": 310.0, "hi": 970.0, "note": "68% range as printed"},
    {"obj": "2011 MD", "ref": "Mommert et al. 2014, ApJL 789, L22", "D": 6.0, "p": 0.3,
     "AM_pub": None, "rho": 1100.0, "lo": 600.0, "hi": 1800.0, "note": ""},
]

# Artificial controls from Project Pluto pseudo-MPECs (FREEZE.md C2). A1 in au/d^2 or Find_Orb AMR in m^2/kg.
ARTIFICIAL = [
    {"obj": "2020 SO (Surveyor 2 Centaur, 1966-084B)", "page": "66084b.htm", "A1": 2.87e-9, "sA1": 9.29e-12, "H": 28.5, "scored": True},
    {"obj": "J002E3 (Apollo 12 S-IVB)", "page": "j002e3.htm", "AMR": 0.0084247, "sAMR": None, "H": 26.4, "scored": True},
    {"obj": "2018 AV2 (ZA9872D, space junk)", "page": "2018av2.htm", "AMR": 0.014483, "sAMR": 0.000901, "H": 28.9, "scored": True},
    {"obj": "2010 KQ (RK252A5, probable rocket stage)", "page": "rk.htm", "AMR": 0.0076973, "sAMR": None, "H": 29.1, "scored": True},
    {"obj": "Tesla roadster + Falcon Heavy stage (2018-017A)", "page": "18017a.htm", "AMR": 0.01287, "sAMR": 0.000429, "H": 25.4, "scored": True},
    {"obj": "EMM Hope booster (2020-047B)", "page": "20047b.htm", "AMR": 0.044919, "sAMR": 0.00305, "H": 26.2, "scored": True},
    {"obj": "6R10DB9 (probable rock, not scored)", "page": "6r1.htm", "AMR": 0.0010917, "sAMR": None, "H": 29.6, "scored": False},
]

# AMENDMENT A2 (post-outcome, 2026-12-13): artificial objects with JPL's own non-grav fits, found in the Horizons
# object data of man-made entries while checking hardware matches (data/raw/horizons/objdata_<id>.json).
ARTIFICIAL_JPL = [
    {"obj": "1966-084B = 2020 SO (Surveyor 2 Centaur), JPL fit", "hid": "-54054450", "A1": 3.5566674695484e-9, "H": 28.444},
    {"obj": "2023 NM (identified man-made debris), JPL fit", "hid": "-999789", "A1": 2.696495571333e-9, "H": 30.012},
    {"obj": "SpaceX Roadster (2018-017A), JPL fit", "hid": "-143205", "A1": 2.969858760763e-9, "H": 25.281},
    {"obj": "Luna-25 stage, JPL fit", "hid": "-9901492", "A1": 1.63315649422452e-9, "H": 28.707},
]


def sbdb_a1(desig):
    rows, _ = sbdb.load_query("Q1_A1")
    for r in rows:
        if r["pdes"] == desig:
            rec = sbdb.load_obj(r["spkid"])
            mp = sbdb.model_pars(rec)
            gc, _ = sbdb.g_constants(mp)
            return mp["A1"][0] * P.g_at_1au(**gc), mp["A1"][1], sbdb.H_of(rec)
    raise KeyError(desig)


def run():
    out = {"C1": [], "C2": []}
    for s in PUBLISHED:
        a1, sa1, H_sbdb = sbdb_a1(s["obj"])
        D = s["D"] if s["D"] is not None else P.diameter_m(s["H"], s["p"])
        am = P.area_to_mass(a1)
        am_l = P.area_to_mass(a1, P.lambert_factor(s["p"]))
        rho = P.bulk_density(am, D)
        rho_l = P.bulk_density(am_l, D)
        rho_pubam = P.bulk_density(s["AM_pub"], D) if s["AM_pub"] else None
        frac = sa1 / a1
        row = dict(s, D_used=D, A1_sbdb=a1, sA1_sbdb=sa1, H_sbdb=H_sbdb, AM_absorber=am, rho_absorber=rho,
                   rho_absorber_lo=rho / (1 + frac), rho_absorber_hi=rho / (1 - frac),
                   rho_lambert=rho_l, rho_from_published_AM=rho_pubam,
                   pass_absorber=s["lo"] <= rho <= s["hi"], pass_lambert=s["lo"] <= rho_l <= s["hi"])
        out["C1"].append(row)
    for s in ARTIFICIAL:
        a1 = s.get("A1") or P.findorb_amr_to_a1(s["AMR"])
        am = P.area_to_mass(a1)
        dens = {str(p): P.bulk_density(am, P.diameter_m(s["H"], p)) for p in P.ALBEDOS}
        out["C2"].append(dict(s, A1_equiv=a1, AM=am, rho_by_albedo=dens,
                              flagged=dens["0.5"] < P.RHO_FLAG_A1))
    out["C2b_post_hoc"] = []
    for s in ARTIFICIAL_JPL:
        am = P.area_to_mass(s["A1"])
        dens = {str(p): P.bulk_density(am, P.diameter_m(s["H"], p)) for p in P.ALBEDOS}
        out["C2b_post_hoc"].append(dict(s, AM=am, rho_by_albedo=dens, flagged=dens["0.5"] < P.RHO_FLAG_A1))
    c1 = {}
    for r in out["C1"]:
        c1.setdefault(r["obj"], False)
        c1[r["obj"]] |= (r["pass_absorber"] or r["pass_lambert"])
    out["C1_pass_per_object"] = c1
    out["C1_pass"] = all(c1.values())
    n_flag = sum(r["flagged"] for r in out["C2"] if r["scored"])
    out["C2_n_flagged"] = n_flag
    out["C2_n_scored"] = sum(r["scored"] for r in out["C2"])
    out["C2_pass"] = n_flag >= 3
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "results", "controls.json"), "w"), indent=1, default=float)
    lines = ["# Controls (generated by src/controls.py)", "",
             "## C1 natural SRP densities (our SBDB A1 + published diameter)", "",
             "| object | published solution | D (m) | published rho (1-sigma range) | ours, absorber | ours, Lambertian | pass |",
             "|---|---|---|---|---|---|---|"]
    for r in out["C1"]:
        lines.append(f"| {r['obj']} | {r['ref']} | {r['D_used']:.2f} | {r['rho']:.0f} ({r['lo']:.0f}–{r['hi']:.0f}) | "
                     f"{r['rho_absorber']:.0f} ({r['rho_absorber_lo']:.0f}–{r['rho_absorber_hi']:.0f}) | {r['rho_lambert']:.0f} | "
                     f"{'yes' if (r['pass_absorber'] or r['pass_lambert']) else 'no'} |")
    lines += ["", f"Per object: {c1}. C1 pass: {out['C1_pass']}.", "",
              "Arithmetic check (published A/M + published D -> density): " +
              "; ".join(f"{r['obj']} {r['ref'].split(',')[0]}: {r['rho_from_published_AM']:.0f} vs {r['rho']:.0f}"
                        for r in out["C1"] if r["rho_from_published_AM"]), "",
              "## C2 artificial objects (Project Pluto pseudo-MPECs)", "",
              "| object | A/M (m2/kg) | H | rho p=0.03 | rho p=0.15 | rho p=0.5 (kg/m3) | flagged |", "|---|---|---|---|---|---|---|"]
    for r in out["C2"]:
        d = r["rho_by_albedo"]
        lines.append(f"| {r['obj']} | {r['AM']:.4g} | {r['H']} | {d['0.03']:.1f} | {d['0.15']:.1f} | {d['0.5']:.1f} | {r['flagged']} |")
    lines += ["", f"C2: {n_flag} of {out['C2_n_scored']} scored artificial objects flagged; pass: {out['C2_pass']}.", "",
              "## C2b (post-hoc, AMENDMENTS A2): artificial objects with JPL's own A1 fits (Horizons object data)", "",
              "| object | Horizons id | A1 (au/d2) | A/M (m2/kg) | H | rho p=0.03 | rho p=0.15 | rho p=0.5 (kg/m3) | flagged |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in out["C2b_post_hoc"]:
        d = r["rho_by_albedo"]
        lines.append(f"| {r['obj']} | {r['hid']} | {r['A1']:.3g} | {r['AM']:.4g} | {r['H']} | {d['0.03']:.1f} | {d['0.15']:.1f} | {d['0.5']:.1f} | {r['flagged']} |")
    open(os.path.join(ROOT, "results", "controls.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return out


if __name__ == "__main__":
    run()
