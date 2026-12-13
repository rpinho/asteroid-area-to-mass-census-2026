"""Markdown tables for REPORT.md from results/census.csv. Run: python3 -I src/tables.py"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")


def g(r, k, scale=1.0, f="{:.3g}"):
    v = r.get(k, "")
    if v in ("", "nan", "inf"):
        return {"inf": "n/a", "nan": "n/a"}.get(v, "")
    return f.format(float(v) * scale)


def main():
    rows = list(csv.DictReader(open(os.path.join(RES, "census.csv"))))
    a1 = [r for r in rows if r["in_A1_list"] == "True"]
    a1.sort(key=lambda r: float(r["rho_A1_p0.5"]) if r.get("rho_A1_p0.5") not in ("", None) else 1e99)
    L = ["| object | H | A1 (au/d2) | sigma | arc (d) | n obs | A/m (m2/kg) | rho p=0.03 | rho p=0.15 | rho p=0.5 (g/cm3) | rho p=0.5 at A1-3sigma | flag | class (amended) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in a1:
        L.append("| " + " | ".join([r["designation"], g(r, "H", f="{:.2f}"), g(r, "A1"), g(r, "A1_sigma"), g(r, "data_arc_d", f="{:.0f}"),
                 r["n_obs_used"], g(r, "AM_A1_m2kg"), g(r, "rho_A1_p0.03", 1e-3), g(r, "rho_A1_p0.15", 1e-3), g(r, "rho_A1_p0.5", 1e-3),
                 g(r, "rho_A1_p0.5_at_A1minus3sig", 1e-3) or "n/a", ("F_A1" + (" (3-sigma)" if r["F_A1_3sig"] == "True" else "")) if r["F_A1"] == "True" else (r["A1_status"] if r["A1_status"] != "ok" else ""),
                 r["ladder_amended"]]) + " |")
    open(os.path.join(RES, "a1_table.md"), "w").write("\n".join(L) + "\n")
    fl = [r for r in rows if r["flag_any"] == "True"]
    F = ["| object | flags | A2 / ceiling | A2 excess (sigma) | arc (d) | n obs | T_J | dark comet | best hardware D_SH (amended) | class frozen / amended | leading natural explanation |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in fl:
        flags = ",".join(k for k in ("F_A1", "F_A1_3sig", "F_A2", "F_A2_nominal") if r[k] == "True")
        F.append("| " + " | ".join([r["designation"], flags, g(r, "A2_over_max"), g(r, "A2_z_excess", f="{:.1f}"), g(r, "data_arc_d", f="{:.0f}"),
                 r["n_obs_used"], g(r, "T_J", f="{:.2f}"), r["dark_comet"] or "-",
                 f"{g(r, 'hw_best_DSH_amended', f='{:.2f}')} ({r['hw_best_name_amended']})", f"{r['ladder']} / {r['ladder_amended']}",
                 r["natural_explanation"].replace("|", "/")]) + " |")
    open(os.path.join(RES, "flagged_table.md"), "w").write("\n".join(F) + "\n")
    print("\n".join(L)); print(); print("\n".join(F))


if __name__ == "__main__":
    main()
