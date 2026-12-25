# -*- coding: utf-8 -*-
"""Post-fix (CAD Rev A.1) targeted 3D interference verification for previously failing pairs + new housing checks.
Run inside Inventor: TMT_IF_BATCH=1 ; exec(open(...).read(), globals())
"""
import os, sys, json, time, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
sys.path.insert(0, os.path.join(ROOT, "14_Automation", "Build_Scripts"))
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_inv as T
T.init(app)
from inv_helpers import cast
BATCH = globals().get("TMT_IF_BATCH", 1)
OUT = os.path.join(ROOT, "13_Simulation", "interference_postfix_results.json")
CFG = os.path.join(ROOT, "13_Simulation", "Configurations")
app.SilentOperation = True
TESTS = {
 1: [
  ("State_Neutral.iam", ["COUNTERSHAFT", "LOWER_CASING"]),
  ("State_Neutral.iam", ["COUNTERSHAFT", "UPPER_COVER"]),
  ("State_Neutral.iam", ["REV_IDLER", "LOWER_CASING"]),
  ("State_Neutral.iam", ["REV_IDLER", "FORK_R"]),
  ("State_Neutral.iam", ["FORK_1_2", "SLEEVE_12"]),
  ("State_Neutral.iam", ["FORK_3_4", "SLEEVE_34"]),
  ("State_Neutral.iam", ["FORK_5", "SLEEVE_5"]),
  ("State_Neutral.iam", ["FORK_R", "REV_IDLER"]),
  ("State_Neutral.iam", ["INPUT_SHAFT", "LOWER_CASING"]),
  ("State_Neutral.iam", ["INPUT_SHAFT", "UPPER_COVER"]),
  ("State_Neutral.iam", ["OUTPUT_SHAFT", "REAR_COVER"]),
  ("State_Neutral.iam", ["OUTPUT_SHAFT", "LOWER_CASING"]),
  ("State_Neutral.iam", ["OUTPUT_SHAFT", "UPPER_COVER"]),
  ("State_Neutral.iam", ["INPUT_SHAFT", "FRONT_RETAINER"]),
  ("State_Neutral.iam", ["FRONT_RETAINER", "LOWER_CASING"]),
  ("State_Neutral.iam", ["FRONT_RETAINER", "UPPER_COVER"]),
  ("State_Neutral.iam", ["GEAR_1", "LOWER_CASING"]),
  ("State_Neutral.iam", ["GEAR_1", "UPPER_COVER"]),
  ("State_Neutral.iam", ["REV_WASHER_F", "REV_PIN"]),
  ("State_Neutral.iam", ["REV_WASHER_R", "REV_PIN"]),
  ("State_Neutral.iam", ["REV_WASHER_F", "REV_WASHER_R"]),
  ("State_1st.iam", ["GEAR_1", "SLEEVE_12"]),
  ("State_1st.iam", ["FORK_1_2", "SLEEVE_12"]),
  ("State_1st.iam", ["FORK_1_2", "GEAR_1"]),
  ("State_2nd.iam", ["GEAR_2", "SLEEVE_12"]),
  ("State_2nd.iam", ["FORK_1_2", "SLEEVE_12"]),
  ("State_3rd.iam", ["GEAR_3", "SLEEVE_34"]),
  ("State_3rd.iam", ["FORK_3_4", "SLEEVE_34"]),
 ],
 2: [
  ("State_4th.iam", ["FORK_3_4", "SLEEVE_34"]),
  ("State_4th.iam", ["SLEEVE_34", "INPUT_SHAFT"]),
  ("State_5th.iam", ["GEAR_5", "SLEEVE_5"]),
  ("State_5th.iam", ["FORK_5", "SLEEVE_5"]),
  ("State_Reverse.iam", ["REV_IDLER", "FORK_R"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_WASHER_F"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_WASHER_R"]),
  ("State_Reverse.iam", ["REV_IDLER", "LOWER_CASING"]),
  ("State_Reverse.iam", ["REV_IDLER", "UPPER_COVER"]),
  ("State_Reverse.iam", ["REV_IDLER", "COUNTERSHAFT"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_OUT_GEAR"]),
  ("State_Reverse.iam", ["FORK_R", "REV_OUT_GEAR"]),
  ("State_Reverse.iam", ["REV_IDLER", "REV_PIN"]),
  ("State_Reverse.iam", ["FORK_R", "LOWER_CASING"]),
  ("State_Reverse.iam", ["FORK_R", "UPPER_COVER"]),
  ("State_Reverse.iam", ["COUNTERSHAFT", "LOWER_CASING"]),
  ("State_Reverse.iam", ["COUNTERSHAFT", "UPPER_COVER"]),
  ("State_Reverse.iam", ["REV_WASHER_F", "LOWER_CASING"]),
  ("State_Reverse.iam", ["REV_WASHER_F", "UPPER_COVER"]),
  ("State_Reverse.iam", ["INPUT_SHAFT", "LOWER_CASING"]),
  ("State_Reverse.iam", ["OUTPUT_SHAFT", "LOWER_CASING"]),
 ],
}
try:
    res = json.load(open(OUT)) if os.path.isfile(OUT) else {"meta": {"note": "Post-fix Rev A.1 targeted interference verification", "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}, "tests": []}
    by_asm = {}
    cur_asm = None
    cur_name = None
    for asm_file, pair in TESTS[BATCH]:
        if cur_name != asm_file:
            T.close_all(app)
            ac_doc = cast(app.Documents.Open(os.path.join(CFG, asm_file), True), "AssemblyDocument")
            cur_asm = ac_doc.ComponentDefinition
            cur_name = asm_file
            occ = {}
            for i in range(1, cur_asm.Occurrences.Count + 1):
                o = cur_asm.Occurrences.Item(i); occ[o.Name] = o
        t0 = time.time()
        rec = {"assembly": asm_file, "pair": pair, "timestamp": time.strftime("%H:%M:%S")}
        try:
            col = app.TransientObjects.CreateObjectCollection()
            for nm in pair:
                col.Add(occ[nm])
            r = cur_asm.AnalyzeInterference(col, None)
            vol = 0.0; items = []
            for k in range(1, r.Count + 1):
                it = r.Item(k)
                v = float(it.Volume) * 1000.0
                vol += v
                try: items.append({"mm3": round(v, 4), "occ1": it.OccurrenceOne.Name, "occ2": it.OccurrenceTwo.Name})
                except Exception: pass
            rec.update({"status": "OK", "raw_count": r.Count, "volume_mm3": round(vol, 4), "items": items})
            if vol <= 0.1:
                rec["verdict"] = "PASS" if vol == 0 else "PASS_NUMERICAL_LT_0.1"
            elif vol < 1.0:
                rec["verdict"] = "REVIEW_0.1_TO_1"
            else:
                rec["verdict"] = "FAIL_INTERFERENCE"
        except Exception as e:
            rec.update({"status": "ERROR", "error": repr(e)[:160], "verdict": "ERROR"})
        rec["elapsed_s"] = round(time.time() - t0, 1)
        res["tests"].append(rec)
        json.dump(res, open(OUT, "w"), indent=1)
        print("IF", asm_file, pair, "->", rec.get("volume_mm3"), rec["verdict"], "t=%.1f" % rec["elapsed_s"])
    T.close_all(app)
    print("IF_BATCH_DONE", BATCH)
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
