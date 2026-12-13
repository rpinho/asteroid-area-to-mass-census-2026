"""Control C3: Bennu and Apophis must not be F_A2; injection-recovery of A2 = k * A2_max with real sigmas.
Also the per-object detectability: smallest A2/A2_max that would be flagged given each sigma.
Run after census.py: python3 -I src/c3_yarkovsky.py
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
KS = (0.5, 1.0, 1.5, 2.0, 5.0, 10.0)


def main():
    rows = list(csv.DictReader(open(os.path.join(RES, "census.csv"))))
    a2 = [r for r in rows if r["A2"] not in ("", None)]
    out = {"named": {}, "injection": {}, "detect_threshold_k": {}}
    for nm in ("101955", "99942"):
        hit = [r for r in a2 if r["full_name"].startswith(nm + " ") or r["full_name"].split(" ")[0] == nm]
        if hit:
            r = hit[0]
            out["named"][r["full_name"]] = {"A2": float(r["A2"]), "A2_over_max": float(r["A2_over_max"]),
                                             "F_A2": r["F_A2"] == "True"}
    # AMENDMENT A3 (post-outcome): Bennu's JPL orbit uses a thermal model (AMRAT, RHO), not A2, so it is not in
    # the A2 list. Substitute its published A2 = -45.49e-15 au/d^2 (Farnocchia et al. 2013, Icarus 224, 1)
    # with H from its cached SBDB record.
    rec = json.load(open(os.path.join(ROOT, "data", "raw", "sbdb_extra", "101955.json")))
    Hb = float([p["value"] for p in rec["phys_par"] if p["name"] == "H"][0])
    amax_b = P.yarkovsky_max_aud2(Hb)
    out["named"]["101955 Bennu (published A2, substitution)"] = {"A2": -45.49e-15, "H": Hb, "A2_max": amax_b,
                                                                "A2_over_max": 45.49e-15 / amax_b, "F_A2": 45.49e-15 > amax_b}
    out["bennu_jpl_model"] = [p["name"] for p in rec["orbit"]["model_pars"]]
    for k in KS:
        n = 0
        for r in a2:
            amax = float(r["A2_max_rho1_p0.5"])
            sig = float(r["A2_sigma"]) * float(r["g_1au"])
            z = (k * amax - amax) / sig
            n += z > P.NSIG_A2
        out["injection"][str(k)] = {"recovered": n, "of": len(a2), "fraction": n / len(a2)}
    ks = sorted(1 + P.NSIG_A2 * float(r["A2_sigma"]) * float(r["g_1au"]) / float(r["A2_max_rho1_p0.5"]) for r in a2)
    q = lambda f: ks[min(len(ks) - 1, int(f * len(ks)))]  # noqa: E731
    out["detect_threshold_k"] = {"min": ks[0], "median": q(0.5), "p90": q(0.9), "max": ks[-1]}
    out["pass"] = (all(not v["F_A2"] for v in out["named"].values()) and len(out["named"]) == 2
                   and out["injection"]["0.5"]["recovered"] == 0 and out["injection"]["1.0"]["recovered"] == 0
                   and out["injection"]["10.0"]["fraction"] >= out["injection"]["2.0"]["fraction"])
    json.dump(out, open(os.path.join(RES, "c3_yarkovsky.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
