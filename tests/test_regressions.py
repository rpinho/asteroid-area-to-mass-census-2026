"""Every bug found becomes a test."""
import csv
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import census  # noqa: E402
import hardware  # noqa: E402
import physics as P  # noqa: E402


def test_mb_regex_keeps_wide_ids():
    # A4: IDs that fill the column have no leading whitespace
    names = [x[0] for x in hardware.spacecraft_list(offline=True)]
    assert "-54054450" in names and "-2" in names


def test_pluto_parser_skips_geocentric_blocks():
    rows = [r for r in hardware.pluto_orbits() if r["id"] == "rk.htm"]
    assert rows and all(r["a"] > 0.1 for r in rows)  # the geocentric a = 0.0146 au block is skipped


def _fake_hw(launch_year, simulation=False):
    o = {"q": 1.0, "e": 0.1, "i": 5.0, "om": 10.0, "w": 20.0}
    return [("ProjectPluto", "x.htm", "fake craft", o, {"jd": None, "launch_year": launch_year, "simulation": simulation})]


def test_amended_match_rejects_late_launch_and_simulation():
    # A1: hardware launched after the object's first observation cannot be the object
    orb = {"q": 1.0, "e": 0.1, "i": 5.0, "om": 10.0, "w": 20.0}
    d, _, _, rej = census.best_hw_match(orb, _fake_hw(2020), first_obs_year=2016, amended=True, offline=True)
    assert math.isinf(d) and "launched 2020" in rej
    d, _, _, _ = census.best_hw_match(orb, _fake_hw(2010), first_obs_year=2016, amended=True, offline=True)
    assert d == 0
    d, _, _, rej = census.best_hw_match(orb, _fake_hw(1990, simulation=True), first_obs_year=2016, amended=True, offline=True)
    assert math.isinf(d) and "simulation" in rej
    d, _, _, _ = census.best_hw_match(orb, _fake_hw(2020), first_obs_year=2016, amended=False)
    assert d == 0  # frozen rule kept for comparison


def _row(**kw):
    base = dict(F_A1=True, F_A1_3sig=True, F_A2=False, F_A2_nominal=False, short_arc=False, poor_condition=False,
                hw_match=False, hw_match_amended=False, identification="", dark_comet="", comet_altdes="", activity_report="")
    base.update(kw)
    return base


def test_ladder_activity_requires_report():
    # 'Oumuamua bug: text in the activity field must mean an actual activity report
    assert census.ladder(_row()) == "L3"
    assert census.ladder(_row(activity_report="coma seen")) == "L2b"
    assert census.ladder(_row(F_A1_3sig=False)) == "L1"
    assert census.ladder(_row(short_arc=True)) == "L1"
    assert census.ladder(_row(hw_match=True)) == "L2a"
    assert census.ladder(_row(hw_match=True), amended=True) == "L3"


def test_manual_checks_oumuamua_has_no_activity():
    m = json.load(open(os.path.join(ROOT, "data", "checks", "manual_checks.json")))
    assert m["A/2017 U1"]["activity"] == ""


def test_census_outputs():
    s = json.load(open(os.path.join(ROOT, "results", "summary.json")))
    assert s["query_counts"]["Q1_A1"] == 23 and s["query_counts"]["Q2_A2"] == 637 and s["query_counts"]["union"] == 642
    assert s["query_api_crosscheck_mismatches"] == []
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "census.csv"))))
    assert len(rows) == 642
    flagged = {r["designation"] for r in rows if r["flag_any"] == "True"}
    for r in rows:  # every flagged object has a documented check entry
        if r["flag_any"] == "True":
            assert r["natural_explanation"], r["designation"]
    assert "A/2017 U1" in flagged


def test_controls_pass():
    c = json.load(open(os.path.join(ROOT, "results", "controls.json")))
    assert c["C1_pass"] and c["C2_pass"] and c["C2_n_flagged"] >= 3
    assert all(r["flagged"] for r in c["C2b_post_hoc"])
    y = json.load(open(os.path.join(ROOT, "results", "c3_yarkovsky.json")))
    assert y["pass"]


def test_a2_ceiling_example_values():
    # 2016 TA56: |A2| = 3.186e-12, H = 18.13 -> ratio ~ 4.2 of the xi = 1, rho = 1 g/cm3 ceiling
    assert abs(3.18584e-12 / P.yarkovsky_max_aud2(18.13) - 4.169) < 0.01


def test_g_default_is_marsden():
    # A5 (referee r1): records without g(r) constants use JPL's default Marsden law, g(1 au) = 1
    import sbdb
    gc, src = sbdb.g_constants({"A2": (1e-12, 1e-13, "EST")})
    assert sbdb.g_law(gc) == "Marsden" and "Marsden" in src
    assert abs(P.g_at_1au(**gc) - 1) < 1e-6
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "census.csv"))))
    ta = [r for r in rows if r["designation"] == "2016 TA56"][0]
    assert ta["g_law"] == "Marsden"


def test_pluto_csv_path_matches_pages(tmp_path, monkeypatch):
    # A8: the public release has no Project Pluto pages; the derived CSV must give the same rows
    import glob as _g
    from_pages = hardware.pluto_orbits()
    monkeypatch.setattr(hardware.glob, "glob", lambda pat: [] if "pluto" in pat else _g.glob(pat))
    from_csv = hardware.pluto_orbits()
    key = lambda r: (r["id"], r["a"], r["e"])
    assert sorted(map(key, from_pages)) == sorted(map(key, from_csv))
