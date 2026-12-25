# -*- coding: utf-8 -*-
"""Rev A.3 targeted 3D interference verification for rebuilt modules S5M-310 (housing/fasteners) and S5M-308 (selector).
Run inside Inventor: TMT_IF_BATCH='310' | '308' ; exec(open(...).read(), globals())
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
SUB = os.path.join(ROOT, "10_Subassemblies")
OUT = os.path.join(ROOT, "13_Simulation", "interference_revA3_results.json")
BATCH = globals().get("TMT_IF_BATCH", "310")
TESTS = {}
# ---------------- S5M-310 housing + fasteners
p310 = []
p310 += [("S5M-310_Housing_Assembly.iam", ["Inspection_Cover", "Upper_Cover"]),
         ("S5M-310_Housing_Assembly.iam", ["Shift_Lever_Housing", "Upper_Cover"]),
         ("S5M-310_Housing_Assembly.iam", ["Gate_Plate", "Shift_Lever_Housing"]),
         ("S5M-310_Housing_Assembly.iam", ["Gate_Plate", "Upper_Cover"]),
         ("S5M-310_Housing_Assembly.iam", ["Inspection_Cover", "Shift_Lever_Housing"]),
         ("S5M-310_Housing_Assembly.iam", ["Inspection_Cover", "Breather_Boss"]) if False else ("S5M-310_Housing_Assembly.iam", ["Inspection_Cover", "Rail_Plug_1"])]
for i in range(1, 25):
    b = "Flange_Bolt_%02d" % i; w = "Flange_Washer_%02d" % i
    p310.append(("S5M-310_Housing_Assembly.iam", [b, "Lower_Casing"]))
    p310.append(("S5M-310_Housing_Assembly.iam", [b, "Upper_Cover"]))
    p310.append(("S5M-310_Housing_Assembly.iam", [b, "Housing_Gasket"]))
    p310.append(("S5M-310_Housing_Assembly.iam", [w, "Upper_Cover"]))
for i in (1, 2, 12, 24):
    p310.append(("S5M-310_Housing_Assembly.iam", ["Flange_Bolt_%02d" % i, "Flange_Washer_%02d" % i]))
for i in range(1, 7):
    p310.append(("S5M-310_Housing_Assembly.iam", ["Front_Retainer_Bolt_%d" % i, "Front_Bearing_Retainer"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Front_Retainer_Bolt_%d" % i, "Lower_Casing"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Front_Retainer_Bolt_%d" % i, "Upper_Cover"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Rear_Cover_Bolt_%d" % i, "Rear_Bearing_Cover"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Rear_Cover_Bolt_%d" % i, "Lower_Casing"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Rear_Cover_Bolt_%d" % i, "Upper_Cover"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Inspection_Bolt_%d" % i, "Inspection_Cover"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Inspection_Bolt_%d" % i, "Upper_Cover"]))
for i in range(1, 5):
    p310.append(("S5M-310_Housing_Assembly.iam", ["Lever_Housing_Bolt_%d" % i, "Gate_Plate"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Lever_Housing_Bolt_%d" % i, "Shift_Lever_Housing"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Lever_Housing_Bolt_%d" % i, "Upper_Cover"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Lever_Housing_Washer_%d" % i, "Gate_Plate"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Dowel_Pin_%d" % i, "Lower_Casing"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Dowel_Pin_%d" % i, "Upper_Cover"]))
    p310.append(("S5M-310_Housing_Assembly.iam", ["Dowel_Pin_%d" % i, "Housing_Gasket"]))
p310 += [("S5M-310_Housing_Assembly.iam", ["Plug_Drain", "Lower_Casing"]),
         ("S5M-310_Housing_Assembly.iam", ["Plug_Level", "Lower_Casing"]),
         ("S5M-310_Housing_Assembly.iam", ["Plug_Level", "Rear_Bearing_Cover"]),
         ("S5M-310_Housing_Assembly.iam", ["Plug_Fill", "Upper_Cover"]),
         ("S5M-310_Housing_Assembly.iam", ["Breather_M12", "Upper_Cover"]),
         ("S5M-310_Housing_Assembly.iam", ["Rail_Plug_1", "Upper_Cover"]),
         ("S5M-310_Housing_Assembly.iam", ["Rail_Plug_1", "Lower_Casing"]),
         ("S5M-310_Housing_Assembly.iam", ["Rail_Plug_2", "Lower_Casing"]),
         ("S5M-310_Housing_Assembly.iam", ["Rail_Plug_3", "Lower_Casing"]),
         ("S5M-310_Housing_Assembly.iam", ["Rail_Plug_4", "Lower_Casing"]),
         ("S5M-310_Housing_Assembly.iam", ["Lower_Casing", "Rear_Bearing_Cover"])]
TESTS["310"] = p310
# ---------------- S5M-308 selector
p308 = []
for yi, y in enumerate((-45.0, -15.0, 15.0, 45.0)):
    rail = ["Rail_1_2", "Rail_3_4", "Rail_5", "Rail_Reverse"][yi]
    for xi, x in enumerate(((170.0, 330.0) if y == 15.0 else (170.0, 350.0))):
        ball = "Detent_Ball_%d_%d" % (yi + 1, xi + 1); spr = "Detent_Spring_%d_%d" % (yi + 1, xi + 1)
        p308.append(("S5M-308_Shift_Selector_Assembly.iam", [ball, rail]))
        p308.append(("S5M-308_Shift_Selector_Assembly.iam", [ball, "Fork_1_2"]))
        p308.append(("S5M-308_Shift_Selector_Assembly.iam", [ball, "Fork_3_4"]))
        p308.append(("S5M-308_Shift_Selector_Assembly.iam", [ball, "Fork_5"]))
        p308.append(("S5M-308_Shift_Selector_Assembly.iam", [ball, "Fork_Reverse"]))
        p308.append(("S5M-308_Shift_Selector_Assembly.iam", [spr, rail]))
        p308.append(("S5M-308_Shift_Selector_Assembly.iam", [ball, spr]))
for k in range(1, 4):
    p308.append(("S5M-308_Shift_Selector_Assembly.iam", ["Interlock_Pin_%d" % k, "Rail_1_2"]))
    p308.append(("S5M-308_Shift_Selector_Assembly.iam", ["Interlock_Pin_%d" % k, "Rail_3_4"]))
    p308.append(("S5M-308_Shift_Selector_Assembly.iam", ["Interlock_Pin_%d" % k, "Rail_5"]))
    p308.append(("S5M-308_Shift_Selector_Assembly.iam", ["Interlock_Pin_%d" % k, "Rail_Reverse"]))
p308 += [("S5M-308_Shift_Selector_Assembly.iam", ["Selector_Finger", "Rail_1_2"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Selector_Finger", "Rail_3_4"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Selector_Finger", "Rail_5"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Selector_Finger", "Rail_Reverse"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Selector_Finger", "Shift_Lever_Housing"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Selector_Finger", "Gate_Plate"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Gate_Plate", "Shift_Lever_Housing"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Shift_Lever", "Gate_Plate"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Shift_Lever", "Shift_Lever_Housing"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Reverse_Lockout_Plunger", "Gate_Plate"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Fork_1_2", "Fork_3_4"]),
         ("S5M-308_Shift_Selector_Assembly.iam", ["Fork_5", "Fork_Reverse"])]
TESTS["308"] = p308

try:
    res = json.load(open(OUT)) if os.path.isfile(OUT) else {"meta": {"note": "Rev A.3 targeted interference verification (rebuilt S5M-310 housing/fasteners and S5M-308 selector)", "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}, "tests": []}
    res["tests"] = [t for t in res["tests"] if t.get("batch") != BATCH]
    cur_name = None; cur_asm = None; occ = {}
    for asm_file, pair in TESTS[BATCH]:
        if cur_name != asm_file:
            T.close_all(app)
            ac_doc = cast(app.Documents.Open(os.path.join(SUB, asm_file), True), "AssemblyDocument")
            cur_asm = ac_doc.ComponentDefinition; cur_name = asm_file
            occ = {}
            for i in range(1, cur_asm.Occurrences.Count + 1):
                o = cur_asm.Occurrences.Item(i); occ[o.Name] = o
        t0 = time.time()
        rec = {"batch": BATCH, "assembly": asm_file, "pair": pair, "timestamp": time.strftime("%H:%M:%S")}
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
            rec["verdict"] = "PASS" if vol == 0 else ("PASS_NUMERICAL_LT_0.1" if vol <= 0.1 else ("REVIEW_0.1_TO_1" if vol < 1.0 else "FAIL_INTERFERENCE"))
        except Exception as e:
            rec.update({"status": "ERROR", "error": repr(e)[:160], "verdict": "ERROR"})
        rec["elapsed_s"] = round(time.time() - t0, 1)
        res["tests"].append(rec)
        json.dump(res, open(OUT, "w"), indent=1)
        print("IF", BATCH, pair, "->", rec.get("volume_mm3"), rec["verdict"], "t=%.1f" % rec["elapsed_s"])
    res["meta"]["last_run_" + BATCH] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(res, open(OUT, "w"), indent=1)
    print("IF_BATCH_DONE", BATCH, len(TESTS[BATCH]))
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
