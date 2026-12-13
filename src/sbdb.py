"""Read cached SBDB query lists and per-object records."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")


def load_query(name):
    d = json.load(open(os.path.join(RAW, "sbdb_query", name + ".json")))
    return [dict(zip(d["fields"], row)) for row in d["data"]], d


def load_obj(spkid):
    return json.load(open(os.path.join(RAW, "sbdb_obj", f"{spkid}.json")))


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def model_pars(rec):
    """Return {name: (value, sigma, kind)} from orbit.model_pars."""
    out = {}
    for p in rec.get("orbit", {}).get("model_pars", []) or []:
        out[p["name"]] = (fnum(p.get("value")), fnum(p.get("sigma")), p.get("kind"))
    return out


def g_constants(mp):
    def v(k, default):
        return mp[k][0] if k in mp and mp[k][0] is not None else default
    # AMENDMENT A5 (post-outcome, referee r1): when the record carries no g(r) constants, JPL uses its default
    # Marsden comet law (confirmed in the Horizons record of 2016 TA56). g(1 au) = 1 either way.
    if not any(k in mp for k in ("ALN", "R0", "NM", "NN", "NK")):
        return dict(ALN=0.1112620426, R0=2.808, NM=2.15, NN=5.093, NK=4.6142), "absent->JPL default Marsden law"
    return dict(ALN=v("ALN", 0.1112620426), R0=v("R0", 2.808), NM=v("NM", 2.15), NN=v("NN", 5.093), NK=v("NK", 4.6142)), "record"


def g_law(gc):
    """Label the g(r) law: 'r^-2' when it reduces to (1 au / r)^2, else 'Marsden' (default constants) or 'other'."""
    if gc["R0"] == 1.0 and gc["NM"] == 2.0 and gc["NK"] == 0.0 and gc["ALN"] == 1.0:
        return "r^-2"
    if (gc["ALN"], gc["R0"], gc["NM"], gc["NN"], gc["NK"]) == (0.1112620426, 2.808, 2.15, 5.093, 4.6142):
        return "Marsden"
    return "other"


def H_of(rec):
    for p in rec.get("phys_par", []) or []:
        if p.get("name") == "H":
            return fnum(p.get("value"))
    return None
