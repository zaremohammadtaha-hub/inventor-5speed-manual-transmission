# -*- coding: utf-8 -*-
"""Export verified involute tooth loops for all gears to work/gear_loops.json (system Python)."""
import os, sys, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tmt_params as P
import tmt_gear_math as GM

def key_of(spec):
    return "%d|%.4f|%.3f|%.3f|%.4f|%.3f|%s" % (spec["z"], spec["mn"], spec["alpha_n_deg"], spec["beta_deg"],
                                                spec.get("x", 0.0), spec["b"], spec.get("hand", "R"))

def main():
    t0 = time.time()
    out = {}
    for name, spec in P.GEARS.items():
        if "out_1" in GEARS_KEYS if False else False:
            pass
    # unique geometry keys
    seen = {}
    for name, spec in P.GEARS.items():
        k = key_of(spec)
        if k in seen:
            continue
        pts = GM.tooth_loop(spec, tooth_index=0, n_flank=12, n_fillet=4, n_tip=3, n_root=3, embed=0.4)
        f = GM.fundamentals(spec)
        seen[k] = dict(name=name, z=spec["z"], pts=[[round(x, 5), round(y, 5)] for x, y in pts],
                       rf=round(f["rf"], 4), ra=round(f["ra"], 4), twist_deg=round(GM.twist_deg(spec), 5),
                       n=len(pts))
    os.makedirs(os.path.join(ROOT, "work"), exist_ok=True)
    path = os.path.join(ROOT, "work", "gear_loops.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(seen, fh)
    print("exported", len(seen), "loops ->", path, "in %.1fs" % (time.time() - t0))
    for k, v in seen.items():
        print(" ", v["name"], "z", v["z"], "pts", v["n"], "rf", v["rf"], "ra", v["ra"], "twist", v["twist_deg"])

if __name__ == "__main__":
    main()
