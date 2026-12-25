# -*- coding: utf-8 -*-
"""Round-4 (Rev A.2) interference verification: reverse idler support/pocket, fork_R, rear cover."""
import os, sys, json, time, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
sys.path.insert(0, os.path.join(ROOT, "14_Automation", "Build_Scripts"))
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_inv as T
T.init(app)
from inv_helpers import cast
OUT = os.path.join(ROOT, "13_Simulation", "interference_postfix_results.json")
CFG = os.path.join(ROOT, "13_Simulation", "Configurations")
app.SilentOperation = True
TESTS = [
  ("State_Neutral.iam", ["REV_IDLER", "UPPER_COVER"]),
  ("State_Neutral.iam", ["REV_IDLER", "LOWER_CASING"]),
  ("State_Neutral.iam", ["FORK_R", "LOWER_CASING"]),
  ("State_Neutral.iam", ["FORK_R", "UPPER_COVER"]),
  ("State_Neutral.iam", ["REAR_COVER", "UPPER_COVER"]),
  ("State_Neutral.iam", ["REAR_COVER", "LOWER_CASING"]),
  ("State_Neutral.iam", ["REV_IDLER", "REAR_COVER"]),
  ("State_Neutral.iam", ["FORK_R", "REAR_COVER"]),
  ("State_Neutral.iam", ["REV_IDLER", "REV_PIN"]),
  ("State_Neutral.iam", ["REV_IDLER", "FORK_R"]),
  ("State_Neutral.iam", ["REV_IDLER", "REV_WASHER_F"]),
  ("State_Neutral.iam", ["REV_IDLER", "REV_WASHER_R"]),
  ("State_Neutral.iam", ["FORK_R", "REV_OUT_GEAR"]),
  ("State_Neutral.iam", ["REV_WASHER_F", "REV_PIN"]),
  ("State_Reverse.iam", ["REV_IDLER", "LOWER_CASING"]),
  ("State_Reverse.iam", ["REV_IDLER", "UPPER_COVER"]),
  ("State_Reverse.iam", ["FORK_R", "LOWER_CASING"]),
  ("State_Reverse.iam", ["FORK_R", "UPPER_COVER"]),
  ("State_Reverse.iam", ["REV_IDLER", "FORK_R"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_WASHER_F"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_WASHER_R"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_OUT_GEAR"]),
  ("State_Reverse.iam", ["REV_IDLER", "COUNTERSHAFT"]),
  ("State_Reverse.iam", ["FORK_R", "REV_OUT_GEAR"]),
  ("State_Reverse.iam", ["FORK_R", "REAR_COVER"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_PIN"]),
  ("State_Reverse.iam", ["REV_IDLER", "REAR_COVER"]),
  ("State_Reverse.iam", ["OUTPUT_SHAFT", "REAR_COVER"]),
  ("State_Reverse.iam", ["OUTPUT_SHAFT", "UPPER_COVER"]),
]
try:
    res = json.load(open(OUT)) if os.path.isfile(OUT) else {"meta": {"note": "Post-fix Rev A.1/A.2 targeted interference verification", "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}, "tests": []}
    # drop previous round4 duplicates if rerun
    res["tests"] = [t for t in res["tests"] if not t.get("round4")]
    cur_name = None; cur = None; occ = {}
    for asm_file, pair in TESTS:
        if cur_name != asm_file:
            T.close_all(app)
            doc = cast(app.Documents.Open(os.path.join(CFG, asm_file), True), "AssemblyDocument")
            cur = doc.ComponentDefinition; cur_name = asm_file
            occ = {}
            for i in range(1, cur.Occurrences.Count + 1):
                o = cur.Occurrences.Item(i); occ[o.Name] = o
        rec = {"assembly": asm_file, "pair": pair, "round4": True, "timestamp": time.strftime("%H:%M:%S")}
        t0 = time.time()
        try:
            col = app.TransientObjects.CreateObjectCollection()
            for nm in pair: col.Add(occ[nm])
            r = cur.AnalyzeInterference(col, None)
            vol = 0.0; items = []
            for k in range(1, r.Count + 1):
                it = r.Item(k); v = float(it.Volume) * 1000.0; vol += v
                try: items.append({"mm3": round(v, 4), "occ1": it.OccurrenceOne.Name, "occ2": it.OccurrenceTwo.Name})
                except Exception: pass
            rec.update({"status": "OK", "raw_count": r.Count, "volume_mm3": round(vol, 4), "items": items})
            rec["verdict"] = "PASS" if vol == 0 else ("PASS_NUMERICAL_LT_0.1" if vol <= 0.1 else ("REVIEW_0.1_TO_1" if vol < 1.0 else "FAIL_INTERFERENCE"))
        except Exception as e:
            rec.update({"status": "ERROR", "error": repr(e)[:160], "verdict": "ERROR"})
        rec["elapsed_s"] = round(time.time() - t0, 1)
        res["tests"].append(rec)
        json.dump(res, open(OUT, "w"), indent=1)
        print("IF4", asm_file, pair, "->", rec.get("volume_mm3"), rec["verdict"], "t=%.1f" % rec["elapsed_s"])
    T.close_all(app)
    print("ROUND4_TESTS_DONE")
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
