"""Fetch SBDB Query API lists and per-object SBDB records, caching every response in data/raw/.

Run: python3 -I src/fetch.py [--offline]
--offline: never touch the network; fail if a cache file is missing.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
UA = "open-science-research-client (sequential, cached)"

QUERY_URL = "https://ssd-api.jpl.nasa.gov/sbdb_query.api"
SBDB_URL = "https://ssd-api.jpl.nasa.gov/sbdb.api"
FIELDS = ("spkid,full_name,pdes,name,prefix,kind,neo,pha,class,H,diameter,albedo,e,a,q,i,om,w,epoch,"
          "A1,A1_sigma,A2,A2_sigma,A3,A3_sigma,DT,DT_sigma,data_arc,n_obs_used,n_del_obs_used,n_dop_obs_used,"
          "first_obs,last_obs,condition_code,rms,two_body,source,producer,soln_date")
QUERIES = {
    "Q1_A1": {"AND": ["A1|DF"]},
    "Q2_A2": {"AND": ["A2|DF"]},
    "Q3_any": {"OR": ["A1|DF", "A2|DF", "A3|DF"]},
}


def query_params(cdata):
    return {"fields": FIELDS, "sb-kind": "a", "sb-cdata": json.dumps(cdata, separators=(",", ":"))}


def get(url, params, path, offline, sleep=0.6):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    if offline:
        raise SystemExit(f"offline mode and cache missing: {path}")
    full = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(full, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode())
            break
        except Exception as exc:  # retry politely
            print("retry", attempt, full, exc, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    else:
        raise SystemExit(f"failed: {full}")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"_url": full, "_fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **data}, f)
    os.replace(tmp, path)
    time.sleep(sleep)
    return data


def main(offline=False):
    lists = {}
    for name, cdata in QUERIES.items():
        lists[name] = get(QUERY_URL, query_params(cdata), os.path.join(RAW, "sbdb_query", name + ".json"), offline)
        print(name, "rows:", len(lists[name]["data"]))
    fields = lists["Q1_A1"]["fields"]
    ispk = fields.index("spkid")
    spkids = sorted({row[ispk] for q in ("Q1_A1", "Q2_A2") for row in lists[q]["data"]})
    print("union Q1+Q2:", len(spkids))
    for n, spk in enumerate(spkids):
        get(SBDB_URL, {"sstr": str(spk), "full-prec": "1", "phys-par": "1", "discovery": "1", "alt-des": "1"},
            os.path.join(RAW, "sbdb_obj", f"{spk}.json"), offline)
        if n % 50 == 0:
            print("objects", n, "/", len(spkids), flush=True)
    print("done")


if __name__ == "__main__":
    main(offline="--offline" in sys.argv)
