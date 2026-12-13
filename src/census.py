"""Census of every SBDB asteroid with an estimated A1 or A2 (FREEZE.md). Writes results/census.csv,
results/flagged.csv, results/summary.json. Run after fetch.py and hardware.py:  python3 -I src/census.py
"""
import csv
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sbdb  # noqa: E402

ROOT = sbdb.ROOT
RES = os.path.join(ROOT, "results")
CHECKS = os.path.join(ROOT, "data", "checks", "manual_checks.json")

DARK_COMETS = {  # Seligman+2023 PSJ 4 35; Farnocchia+2023 PSJ 4 29; Seligman+2024 PNAS 121 e2406424121
    "2003 RM": "outer (Farnocchia+2023; Seligman+2024)", "2001 ME1": "outer (Seligman+2024)",
    "2005 UY6": "outer (Seligman+2024)", "1998 FR11": "outer (Seligman+2024)", "2012 UR158": "outer (Seligman+2024)",
    "2005 VL1": "inner (Seligman+2023)", "2010 RF12": "inner (Seligman+2023)", "1998 KY26": "inner (Seligman+2023)",
    "2016 NJ33": "inner (Seligman+2023)", "2010 VL65": "inner (Seligman+2023)", "2006 RH120": "inner (Seligman+2023)",
    "2013 BA74": "inner (Seligman+2024)", "2016 GW221": "inner (Seligman+2024)", "2013 XY20": "inner (Seligman+2024)",
}
SHORT_ARC_D = 30.0
SINGLE_APP_D = 365.0
DSH_MATCH = 0.10
OFFLINE = "--offline" in sys.argv


def designation(full_name):
    s = full_name.strip()
    return s[s.index("(") + 1:s.rindex(")")] if "(" in s else s


def comet_altdes(rec):
    alts = rec.get("object", {}).get("des_alt", []) or []
    hits = []
    for a in alts:
        for v in a.values():
            if isinstance(v, str) and (v.startswith(("P/", "C/", "D/")) or (v[:-1].isdigit() and v.endswith("P"))):
                hits.append(v)
    return hits


# AMENDMENT A1 (post-outcome, 2026-12-13): launch years for Project Pluto pages without an international
# designation in their title (from the page titles / mission records); None = unknown, not date-filtered.
PLUTO_LAUNCH_YEAR = {"66084b.htm": 1966, "j002e3.htm": 1969, "bepi.htm": 2018, "msl_cent.htm": 2011, "msl.htm": 2011,
                     "solo_cen.htm": 2020, "sol_orb.htm": 2020, "juno.htm": 2011, "kepler.htm": 2009, "lcross.htm": 2009,
                     "messenge.htm": 2004, "mro.htm": 2005, "mro_cent.htm": 2005, "rosetta2.htm": 2004, "stereo.htm": 2006,
                     "stereo_b.htm": 2006, "genesis.htm": 2001, "hayabusa.htm": 2003, "haya2.htm": 2014, "haya2_new.htm": 2014,
                     "cassini.htm": 1997, "deep_imp.htm": 2005, "epoxi.htm": 2005, "next.htm": 1999, "exo1.htm": 2016,
                     "exo2.htm": 2016, "exo1a.htm": 2016, "exo2a.htm": 2016, "tianwea.htm": 2020, "tianweb.htm": 2020,
                     "16055a.htm": 2016, "18065b.htm": 2018, "18017a.htm": 2018, "20047a.htm": 2020, "20047b.htm": 2020,
                     "2018av2.htm": None, "rk.htm": None, "6r1.htm": None}


def launch_year(source, hid, name, intl):
    m = re.match(r"(19|20)\d\d", intl or "")
    if m:
        return int(intl[:4])
    if source == "ProjectPluto":
        return PLUTO_LAUNCH_YEAR.get(hid)
    m = re.search(r"\b((?:19|20)\d\d)-\d{3}", name)
    return int(m.group(1)) if m else None


def load_hardware():
    path = os.path.join(RES, "hardware_orbits.csv")
    rows = []
    if not os.path.exists(path):
        return rows
    for r in csv.DictReader(open(path)):
        try:
            o = {k: float(r[k]) for k in ("q", "e", "i", "om", "w")}
        except ValueError:
            continue
        if o["e"] >= 1.0:
            continue
        info = {"jd": float(r["jd"]) if r["jd"] else None, "launch_year": launch_year(r["source"], r["id"], r["name"], r["intl"]),
                "simulation": "simulation" in r["name"].lower(),
                }
        rows.append((r["source"], r["id"], r["name"], o, info))
    return rows


GEO_BOUND_AU = 0.02  # amendment A1: hardware within 0.02 au of Earth at its element epoch is Earth-bound


def earth_range_au(hid, jd, offline):
    """Geocentric distance of a Horizons spacecraft at epoch jd (cached query)."""
    import hardware  # noqa: E402
    params = {"format": "json", "COMMAND": f"'{hid}'", "EPHEM_TYPE": "VECTORS", "CENTER": "'500@399'",
              "TLIST": f"'{jd:.1f}'", "OUT_UNITS": "AU-D", "VEC_TABLE": "2", "MAKE_EPHEM": "YES", "OBJ_DATA": "NO"}
    d = hardware.fetch(params, os.path.join(sbdb.RAW, "horizons", f"geo_{hid}_{jd:.1f}.json"), offline)
    res = d.get("result", "")
    if "$$SOE" not in res:
        return None
    blk = res.split("$$SOE")[1]
    xyz = [float(re.search(k + r"\s*=\s*([-+0-9.E]+)", blk).group(1)) for k in ("X", "Y", "Z")]
    return math.sqrt(sum(v * v for v in xyz))


def best_hw_match(orb, hw, first_obs_year=None, amended=False, offline=False):
    """Frozen: smallest D_SH over all hardware. Amended (A1): candidates with D_SH < DSH_MATCH are rejected if
    a simulation, launched after the object's first observation, or Earth-bound (geocentric distance < 0.02 au
    at the element epoch); the best surviving hardware orbit is reported. Returns (D, id, name, rejected)."""
    scored = sorted(((P.d_sh(orb, o), src, hid, name, info, o) for src, hid, name, o, info in hw), key=lambda t: t[0])
    if not amended:
        d, src, hid, name, _, _ = scored[0]
        return d, f"{src}:{hid}", name, ""
    rejected = []
    for d, src, hid, name, info, o in scored:
        why = ""
        if info["simulation"]:
            why = "simulation"
        elif first_obs_year and info["launch_year"] and info["launch_year"] > first_obs_year:
            why = f"launched {info['launch_year']} after first obs {first_obs_year}"
        elif src == "Horizons" and d < DSH_MATCH:
            rng = earth_range_au(hid, info["jd"], offline)
            if rng is not None and rng < GEO_BOUND_AU:
                why = f"Earth-bound ({rng:.4f} au from Earth)"
        if why:
            if d < DSH_MATCH:
                rejected.append(f"{name} (D={d:.3f}): {why}")
            continue
        return d, f"{src}:{hid}", name, "; ".join(rejected)
    return math.inf, "", "", "; ".join(rejected)


def build():
    q1, meta1 = sbdb.load_query("Q1_A1")
    q2, meta2 = sbdb.load_query("Q2_A2")
    q3, _ = sbdb.load_query("Q3_any")
    qrow = {}
    for r in q1 + q2:
        qrow[r["spkid"]] = r
    hw = load_hardware()
    manual = json.load(open(CHECKS)) if os.path.exists(CHECKS) else {}
    rows, xcheck_bad = [], []
    for spk in sorted(qrow):
        qr = qrow[spk]
        rec = sbdb.load_obj(spk)
        orb = rec["orbit"]
        mp = sbdb.model_pars(rec)
        gc, gsrc = sbdb.g_constants(mp)
        g1 = P.g_at_1au(**gc)
        H = sbdb.H_of(rec)
        if H is None:
            H = sbdb.fnum(qr["H"])
        A1, sA1, kA1 = mp.get("A1", (None, None, None))
        A2, sA2, kA2 = mp.get("A2", (None, None, None))
        A3, sA3, kA3 = mp.get("A3", (None, None, None))
        # Query-API cross-check (2 s.f.)
        for nm, val in (("A1", A1), ("A2", A2)):
            qv = sbdb.fnum(qr.get(nm))
            if (qv is None) != (val is None) or (qv is not None and abs(qv - val) > 0.051 * abs(val) + 1e-30):
                xcheck_bad.append((spk, nm, qv, val))
        el = {e["name"]: sbdb.fnum(e["value"]) for e in orb["elements"]}
        o = {"q": el["q"], "e": el["e"], "i": el["i"], "om": el["om"], "w": el["w"]}
        des = designation(qr["full_name"])
        r = {"spkid": spk, "full_name": qr["full_name"].strip(), "designation": des, "neo": qr["neo"], "class": qr["class"],
             "H": H, "a": el.get("a"), "e": el["e"], "q": el["q"], "i": el["i"],
             "A1": A1 if kA1 == "EST" else None, "A1_sigma": sA1 if kA1 == "EST" else None,
             "A2": A2 if kA2 == "EST" else None, "A2_sigma": sA2 if kA2 == "EST" else None,
             "A3": A3 if kA3 == "EST" else None, "A3_sigma": sA3 if kA3 == "EST" else None,
             "A1_kind": kA1, "A2_kind": kA2, "g_1au": g1, "g_source": gsrc, "g_law": sbdb.g_law(gc), "orbit_comment": orb.get("comment") or "",
             "data_arc_d": sbdb.fnum(orb.get("data_arc")), "n_obs_used": orb.get("n_obs_used"),
             "n_del_obs_used": orb.get("n_del_obs_used"), "n_dop_obs_used": orb.get("n_dop_obs_used"),
             "first_obs": orb.get("first_obs"), "last_obs": orb.get("last_obs"),
             "condition_code": orb.get("condition_code"), "rms": sbdb.fnum(orb.get("rms")), "soln_date": orb.get("soln_date")}
        a_ = el.get("a")
        r["T_J"] = (5.2026 / a_ + 2 * math.cos(math.radians(el["i"])) * math.sqrt(a_ / 5.2026 * (1 - el["e"] ** 2))
                    if a_ and a_ > 0 and el["e"] < 1 else None)
        for p in P.ALBEDOS:
            r[f"D_m_p{p}"] = P.diameter_m(H, p)
        # A1 screen
        r["in_A1_list"] = r["A1"] is not None
        if r["A1"] is not None and r["A1"] > 0:
            a1 = r["A1"] * g1
            am = P.area_to_mass(a1)
            r["AM_A1_m2kg"] = am
            for p in P.ALBEDOS:
                r[f"rho_A1_p{p}"] = P.bulk_density(am, r[f"D_m_p{p}"])
            r["rho_A1_p0.5_lambert"] = P.bulk_density(P.area_to_mass(a1, P.lambert_factor(0.5)), r["D_m_p0.5"])
            r["A1_snr"] = r["A1"] / r["A1_sigma"]
            lo = (r["A1"] - 3 * r["A1_sigma"]) * g1
            r["rho_A1_p0.5_at_A1minus3sig"] = P.bulk_density(P.area_to_mass(lo), r["D_m_p0.5"]) if lo > 0 else math.inf
            r["F_A1"] = r["rho_A1_p0.5"] < P.RHO_FLAG_A1
            r["F_A1_3sig"] = r["rho_A1_p0.5_at_A1minus3sig"] < P.RHO_FLAG_A1
            r["A1_status"] = "ok"
        elif r["A1"] is not None:
            r["A1_status"] = "A1 not positive"
            r["F_A1"] = r["F_A1_3sig"] = False
            r["A1_snr"] = r["A1"] / r["A1_sigma"]
        else:
            r["A1_status"] = "no A1"
            r["F_A1"] = r["F_A1_3sig"] = False
        # A2 screen
        r["in_A2_list"] = r["A2"] is not None
        r["A2_only"] = r["A2"] is not None and r["A1"] is None
        if r["A2"] is not None:
            a2 = r["A2"] * g1
            amax = P.yarkovsky_max_aud2(H)
            r["A2_max_rho1_p0.5"] = amax
            r["A2_over_max"] = abs(a2) / amax
            r["A2_over_max_p0.15"] = abs(a2) / P.yarkovsky_max_aud2(H, p=0.15)
            r["A2_z_excess"] = (abs(a2) - amax) / (r["A2_sigma"] * g1)
            r["F_A2"] = r["A2_z_excess"] > P.NSIG_A2
            r["A2_snr"] = abs(r["A2"]) / r["A2_sigma"]
            r["AM_min_A2_m2kg"] = abs(a2) * P.AUD2_TO_MS2 / P.S_OVER_C
            for p in P.ALBEDOS:
                r[f"rhomax_A2_p{p}"] = P.rho_max_from_A2(a2, r[f"D_m_p{p}"])
            r["F_A2_nominal"] = r["A2_over_max"] > 1
        else:
            r["F_A2"] = r["F_A2_nominal"] = False
        # natural-alternative checks
        r["dark_comet"] = DARK_COMETS.get(des, "")
        r["comet_altdes"] = ";".join(comet_altdes(rec))
        r["short_arc"] = (r["data_arc_d"] or 0) <= SHORT_ARC_D
        r["single_apparition_proxy"] = (r["data_arc_d"] or 0) < SINGLE_APP_D
        r["poor_condition"] = int(r["condition_code"] or 0) >= 6 if str(r["condition_code"]).isdigit() else False
        r["flag_any"] = r["F_A1"] or r["F_A2"] or r["F_A2_nominal"]
        if r["flag_any"] and hw:
            d, hid, name, _ = best_hw_match(o, hw)
            r["hw_best_DSH"], r["hw_best_id"], r["hw_best_name"] = d, hid, name
            r["hw_match"] = d < DSH_MATCH
            fy = int(str(r["first_obs"])[:4]) if r["first_obs"] else None
            d2, hid2, name2, rej = best_hw_match(o, hw, fy, amended=True, offline=OFFLINE)
            r["hw_best_DSH_amended"], r["hw_best_id_amended"], r["hw_best_name_amended"] = d2, hid2, name2
            r["hw_candidates_rejected"] = rej
            r["hw_match_amended"] = d2 < DSH_MATCH
        m = manual.get(des, {})
        r["activity_report"] = m.get("activity", "")
        r["identification"] = m.get("identification", "")
        r["natural_explanation"] = m.get("natural_explanation", "")
        r["check_sources"] = m.get("sources", "")
        r["ladder"] = ladder(r)
        r["ladder_amended"] = ladder(r, amended=True)
        rows.append(r)
    return rows, xcheck_bad, (len(q1), len(q2), len(q3)), (meta1, meta2)


def ladder(r, amended=False):
    robust = r["F_A1_3sig"] or r["F_A2"]
    if not (r["F_A1"] or r["F_A2"] or r["F_A2_nominal"]):
        return "L0"
    if not robust or r["short_arc"] or r["poor_condition"]:
        return "L1"
    if r.get("hw_match_amended" if amended else "hw_match") or r.get("identification"):
        return "L2a"
    if r["dark_comet"] or r["comet_altdes"] or r.get("activity_report"):
        return "L2b"
    return "L3"


def fmt(v):
    if isinstance(v, float):
        return f"{v:.6g}"
    return v


def main():
    rows, xbad, counts, metas = build()
    os.makedirs(RES, exist_ok=True)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(RES, "census.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: fmt(r.get(k, "")) for k in keys})
    fl = [r for r in rows if r["flag_any"]]
    with open(os.path.join(RES, "flagged.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in fl:
            w.writerow({k: fmt(r.get(k, "")) for k in keys})
    a1 = [r for r in rows if r["in_A1_list"]]
    summary = {
        "query_counts": {"Q1_A1": counts[0], "Q2_A2": counts[1], "Q3_any": counts[2], "union": len(rows)},
        "query_fetched_utc": {"Q1": metas[0].get("_fetched_utc"), "Q2": metas[1].get("_fetched_utc")},
        "query_urls": {"Q1": metas[0].get("_url"), "Q2": metas[1].get("_url")},
        "n_A1_est": len(a1), "n_A1_positive": sum(r["A1_status"] == "ok" for r in a1),
        "n_A2_est": sum(r["in_A2_list"] for r in rows), "n_A2_only": sum(r["A2_only"] for r in rows),
        "n_F_A1": sum(r["F_A1"] for r in rows), "n_F_A1_3sig": sum(r["F_A1_3sig"] for r in rows),
        "n_F_A2": sum(r["F_A2"] for r in rows), "n_F_A2_nominal": sum(r["F_A2_nominal"] for r in rows),
        "n_flag_any": len(fl), "ladder_counts": {k: sum(r["ladder"] == k for r in rows) for k in ("L0", "L1", "L2a", "L2b", "L3")},
        "ladder_counts_amended": {k: sum(r["ladder_amended"] == k for r in rows) for k in ("L0", "L1", "L2a", "L2b", "L3")},
        "query_api_crosscheck_mismatches": xbad,
        "g_1au_not_1": [(r["designation"], r["g_1au"]) for r in rows if abs(r["g_1au"] - 1) > 1e-3],
        "g_law_counts": {k: sum(r["g_law"] == k for r in rows) for k in ("r^-2", "Marsden", "other")},
        "non_r2_g": [(r["designation"], r["g_law"], r["g_source"]) for r in rows if r["g_law"] != "r^-2"],
        "flagged": [{k: r.get(k) for k in ("designation", "F_A1", "F_A1_3sig", "F_A2", "F_A2_nominal", "ladder", "ladder_amended", "hw_best_DSH", "hw_best_name", "hw_best_DSH_amended", "hw_best_name_amended")} for r in fl],
    }
    json.dump(summary, open(os.path.join(RES, "summary.json"), "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("query_urls",)}, indent=1, default=str))


if __name__ == "__main__":
    main()
