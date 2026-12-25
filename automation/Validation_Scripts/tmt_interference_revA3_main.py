# -*- coding: utf-8 -*-
"""Rev A.3 targeted interference checks in saved main states for reverse pin/washer support geometry.
Run inside Inventor: exec(open(...).read(), globals())
"""
import os, sys, json, time, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
HERE = os.path.join(ROOT, "14_Automation", "Build_Scripts")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_inv as T
T.init(app)
from inv_helpers import cast
app.SilentOperation = True
CFG = os.path.join(ROOT, "13_Simulation", "Configurations")
OUT = os.path.join(ROOT, "13_Simulation", "interference_revA3_main_results.json")
PAIRS = [
    ("REV_PIN", "UPPER_COVER"), ("REV_PIN", "LOWER_CASING"), ("REV_PIN", "COUNTERSHAFT"),
    ("REV_PIN", "REV_IDLER"), ("REV_PIN", "REV_OUT_GEAR"), ("REV_PIN", "REV_WASHER_F"), ("REV_PIN", "REV_WASHER_R"),
    ("REV_WASHER_F", "UPPER_COVER"), ("REV_WASHER_R", "UPPER_COVER"),
    ("REV_WASHER_F", "LOWER_CASING"), ("REV_WASHER_F", "REV_WASHER_R"),
    ("REV_WASHER_F", "REV_IDLER"), ("REV_WASHER_R", "REV_IDLER"),
    ("REV_IDLER", "UPPER_COVER"), ("REV_IDLER", "LOWER_CASING"),
    ("FORK_R", "REV_PIN"), ("FORK_R", "REV_WASHER_F"), ("FORK_R", "REV_WASHER_R"),
]
try:
    res = json.load(open(OUT)) if os.path.isfile(OUT) else {"meta": {"note": "Rev A.3 main-state reverse pin/washer interference checks"}, "tests": []}
    res["tests"] = []
    for asm_file in ("State_Neutral.iam", "State_Reverse.iam"):
        T.close_all(app)
        doc = cast(app.Documents.Open(os.path.join(CFG, asm_file), True), "AssemblyDocument")
        cd = doc.ComponentDefinition
        occ = {}
        for i in range(1, cd.Occurrences.Count + 1):
            o = cd.Occurrences.Item(i); occ[o.Name] = o
        for pair in PAIRS:
            rec = {"assembly": asm_file, "pair": list(pair), "timestamp": time.strftime("%H:%M:%S")}
            try:
                col = app.TransientObjects.CreateObjectCollection()
                col.Add(occ[pair[0]]); col.Add(occ[pair[1]])
                r = cd.AnalyzeInterference(col, None)
                vol = 0.0; items = []
                for k in range(1, r.Count + 1):
                    it = r.Item(k); v = float(it.Volume) * 1000.0; vol += v
                    try: items.append({"mm3": round(v, 4), "occ1": it.OccurrenceOne.Name, "occ2": it.OccurrenceTwo.Name})
                    except Exception: pass
                rec.update({"status": "OK", "raw_count": r.Count, "volume_mm3": round(vol, 4), "items": items,
                            "verdict": "PASS" if vol == 0 else ("PASS_NUMERICAL_LT_0.1" if vol <= 0.1 else ("REVIEW_0.1_TO_1" if vol < 1.0 else "FAIL_INTERFERENCE"))})
            except Exception as e:
                rec.update({"status": "ERROR", "error": repr(e)[:160], "verdict": "ERROR"})
            res["tests"].append(rec)
            print("IFM", asm_file, pair, "->", rec.get("volume_mm3"), rec["verdict"])
        T.close_all(app)
    res["meta"]["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(res, open(OUT, "w"), indent=1)
    print("IF_MAIN_DONE", len(res["tests"]))
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
