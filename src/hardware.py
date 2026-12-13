"""Known-hardware reference orbits.

(a) JPL Horizons major-body list: every spacecraft (negative ID). Heliocentric ecliptic osculating elements
    at the last epoch covered by its ephemeris (or 2026-01-01 TDB if still covered).
(b) Project Pluto pseudo-MPECs (heliocentric artificial objects with printed elements), parsed from data/raw/pluto.
Output: results/hardware_orbits.csv. Run: python3 -I src/hardware.py [--offline]
"""
import csv
import datetime as dt
import glob
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
HZ = "https://ssd.jpl.nasa.gov/api/horizons.api"
UA = "open-science-research-client (sequential, cached)"
DEFAULT_JD = 2461041.5  # 2026-01-01 TDB
MONTHS = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def fetch(params, path, offline):
    if os.path.exists(path):
        return json.load(open(path))
    if offline:
        raise SystemExit("offline and missing " + path)
    url = HZ + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                d = json.loads(r.read().decode())
            break
        except Exception as exc:
            print("retry", attempt, exc, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    else:
        raise SystemExit("failed " + url)
    d["_url"] = url
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(d, open(path, "w"))
    time.sleep(0.6)
    return d


def jd_from_text(s):
    m = re.search(r"A\.D\. (\d{4})-([A-Z]{3})-(\d{2}) (\d{2}):(\d{2})", s)
    if not m:
        return None
    t = dt.datetime(int(m.group(1)), MONTHS[m.group(2)], int(m.group(3)), int(m.group(4)), int(m.group(5)))
    return (t - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400.0 + 2451545.0


def el_params(cmd, jd):
    return {"format": "json", "COMMAND": f"'{cmd}'", "EPHEM_TYPE": "ELEMENTS", "CENTER": "'500@10'",
            "TLIST": f"'{jd:.1f}'", "REF_PLANE": "ECLIPTIC", "OUT_UNITS": "AU-D", "MAKE_EPHEM": "YES", "OBJ_DATA": "NO"}


def parse_elements(result):
    if "$$SOE" not in result:
        return None
    blk = result.split("$$SOE")[1].split("$$EOE")[0]
    def g(key):
        m = re.search(r"\b" + key + r"\s*=\s*([-+0-9.E]+)", blk)
        return float(m.group(1)) if m else None
    jd = float(blk.split()[0])
    return {"jd": jd, "e": g("EC"), "q": g("QR"), "i": g("IN"), "om": g("OM"), "w": g("W"), "a": g("A")}


def spacecraft_list(offline):
    d = fetch({"format": "json", "COMMAND": "'MB'"}, os.path.join(RAW, "horizons", "MB.json"), offline)
    out = []
    for line in d["result"].splitlines():
        m = re.match(r"^\s*(-\d+)\s+(.{34})\s*(\S*)", line)
        if m:
            out.append((m.group(1), m.group(2).strip(), m.group(3)))
    return out


def horizons_orbits(offline):
    rows = []
    for sid, name, intl in spacecraft_list(offline):
        path0 = os.path.join(RAW, "horizons", f"el_{sid}_default.json")
        d = fetch(el_params(sid, DEFAULT_JD), path0, offline)
        res = d.get("result", "") + (d.get("error") or "")
        el = parse_elements(res)
        note = "2026-01-01"
        if el is None:
            jd_end = jd_from_text(res) if "after A.D." in res else None
            if jd_end:
                jd_try = jd_end - 1.0
                d2 = fetch(el_params(sid, jd_try), os.path.join(RAW, "horizons", f"el_{sid}_end.json"), offline)
                el = parse_elements(d2.get("result", "") + (d2.get("error") or ""))
                note = "ephemeris end"
            else:
                note = "no elements: " + " ".join(res.split())[:120]
        rows.append({"source": "Horizons", "id": sid, "name": name, "intl": intl, "note": note, **(el or {})})
    return rows


PLUTO_CSV = os.path.join(ROOT, "data", "derived", "pluto_elements.csv")
PLUTO_KEYS = ["source", "id", "name", "intl", "note", "jd", "e", "q", "i", "om", "w", "a"]


def pluto_orbits():
    """Heliocentric element blocks from Project Pluto pseudo-MPECs (a in au, e < 1).

    The pages themselves (https://www.projectpluto.com/pluto/mpecs/<id>) are Bill Gray's work and are not
    redistributed in the public release. When the cached pages are present in data/raw/pluto/ they are parsed and
    the extracted elements are written to data/derived/pluto_elements.csv; otherwise that CSV is read.
    """
    if not glob.glob(os.path.join(RAW, "pluto", "*.htm")):
        with open(PLUTO_CSV, newline="") as fh:
            rows = list(csv.DictReader(fh))
        for r in rows:
            for k in ("e", "q", "i", "om", "w", "a"):
                r[k] = float(r[k])
            r["jd"] = None
        return rows
    rows = _parse_pluto_pages()
    os.makedirs(os.path.dirname(PLUTO_CSV), exist_ok=True)
    with open(PLUTO_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=PLUTO_KEYS)
        w.writeheader()
        w.writerows(rows)
    return rows


def _parse_pluto_pages():
    rows = []
    for f in sorted(glob.glob(os.path.join(RAW, "pluto", "*.htm"))):
        s = html.unescape(re.sub(r"<[^>]+>", "", open(f, errors="replace").read()))
        title = re.search(r"Pseudo-MPEC for (.*)", s)
        for blk in re.finditer(r"\na\s+([0-9.]+)( \+/-[^\n]*)?\s+Node\s+([0-9.]+)[^\n]*\ne\s+([0-9.]+)[^\n]*Incl\.\s+([0-9.]+)", s):
            a, om, e, inc = float(blk.group(1)), float(blk.group(3)), float(blk.group(4)), float(blk.group(5))
            pre = s[max(0, blk.start() - 400):blk.start()]
            mw = re.findall(r"Peri\.\s+([0-9.]+)", pre)
            if e >= 1 or a > 100 or a < 0.1 or not mw:  # skip geocentric (km) and hyperbolic blocks
                continue
            rows.append({"source": "ProjectPluto", "id": os.path.basename(f), "name": title.group(1).strip() if title else "",
                         "intl": "", "note": "pseudo-MPEC", "jd": None, "e": e, "q": a * (1 - e), "i": inc, "om": om,
                         "w": float(mw[-1]), "a": a})
    return rows


def main(offline=False):
    rows = horizons_orbits(offline) + pluto_orbits()
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    keys = ["source", "id", "name", "intl", "note", "jd", "a", "e", "q", "i", "om", "w"]
    with open(os.path.join(ROOT, "results", "hardware_orbits.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    ok = sum(1 for r in rows if r.get("e") is not None)
    print("hardware rows", len(rows), "with elements", ok)


if __name__ == "__main__":
    main(offline="--offline" in sys.argv)
