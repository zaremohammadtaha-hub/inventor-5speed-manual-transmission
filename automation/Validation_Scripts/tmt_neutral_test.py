# -*- coding: utf-8 -*-
"""Dedicated Neutral-state test with explicit log file (traceability closure for QA D-03).
Run inside Inventor main instance: exec(open(...).read()); does NOT save the assembly (closes without saving).
"""
import os, sys, math, json, time, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
HERE = os.path.join(ROOT, "14_Automation", "Build_Scripts")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_params as P
import tmt_inv as T
T.init(app)
from inv_helpers import cast
ASM = os.path.join(ROOT, "11_Main_Assembly", "5Speed_Manual_Transmission.iam")
LOG = os.path.join(ROOT, "work", "logs", "neutral_dedicated.log")
OUT = os.path.join(ROOT, "13_Simulation", "neutral_test_logged.json")
NAMES = ["INPUT_SHAFT", "COUNTERSHAFT", "GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5", "REV_OUT_GEAR", "OUTPUT_SHAFT",
         "HUB_34", "HUB_12", "HUB_5", "SLEEVE_34", "SLEEVE_12", "SLEEVE_5", "OUTPUT_FLANGE"]
app.SilentOperation = True
lines = []
def log(*a):
    s = " ".join(str(x) for x in a); print(s); lines.append(s)
    open(LOG, "a", encoding="utf-8").write(s + "\n")
def wrap180(a): return (a + 180.0) % 360.0 - 180.0
try:
    open(LOG, "a", encoding="utf-8").write("\n==== Neutral dedicated test %s ====\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
    T.close_all(app)
    asm = cast(app.Documents.Open(ASM, True), "AssemblyDocument"); ac = asm.ComponentDefinition
    def cons(): return {ac.Constraints.Item(i).Name: ac.Constraints.Item(i) for i in range(1, ac.Constraints.Count + 1)}
    C = cons()
    log("opened master: occ", ac.Occurrences.Count, "constraints", ac.Constraints.Count)
    log("pre-check: locks suppressed", {n: bool(C[n].Suppressed) for n in ("LOCK_1", "LOCK_2", "LOCK_3", "LOCK_4", "LOCK_5")},
        "rev suppressed", {n: bool(C[n].Suppressed) for n in ("GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT")}, "drive", C["DRIVE_INPUT_ANGLE"].Angle.Expression)
    def angles():
        out = {}
        for i in range(1, ac.Occurrences.Count + 1):
            o = ac.Occurrences.Item(i)
            try: nm = o.Name
            except Exception: continue
            if nm in NAMES:
                tr = o.Transformation; org, x, y, z = tr.GetCoordinateSystem()
                out[nm] = math.degrees(math.atan2(-x.Y, x.Z))
        return out
    base = angles(); log("base angles:", {k: round(v, 3) for k, v in base.items()})
    prev = base; cum = {n: 0.0 for n in NAMES}; pose_log = []
    for k, deg in enumerate((150.0, 30.0, -90.0), start=1):
        C = cons(); C["DRIVE_INPUT_ANGLE"].Angle.Expression = "%.4f deg" % deg; asm.Update()
        cur = angles(); d = {n: wrap180(cur[n] - prev[n]) for n in NAMES}
        for n in NAMES: cum[n] += d[n]
        pose_log.append({"step": k, "constraint_deg": deg, "INPUT": round(d["INPUT_SHAFT"], 3), "CS": round(d["COUNTERSHAFT"], 3), "OUT": round(d["OUTPUT_SHAFT"], 3)})
        log("pose %d constraint %.1f deg -> input %+.3f CS %+.3f GEAR_1 %+.3f OUTPUT %+.3f" % (k, deg, cur["INPUT_SHAFT"], cur["COUNTERSHAFT"], cur["GEAR_1"], cur["OUTPUT_SHAFT"]))
        prev = cur
    exp_cs = -360.0 * 26.0 / 42.0
    expg = {"GEAR_1": 360.0 / P.RATIOS["1st"], "GEAR_2": 360.0 / P.RATIOS["2nd"], "GEAR_3": 360.0 / P.RATIOS["3rd"], "GEAR_5": 360.0 / P.RATIOS["5th"]}
    ok = (abs(cum["INPUT_SHAFT"] - 360.0) < 0.5 and abs(cum["COUNTERSHAFT"] - exp_cs) < 0.5 and abs(cum["OUTPUT_SHAFT"]) < 0.05
          and all(abs(cum[k] - v) < 0.5 for k, v in expg.items())
          and all(abs(cum[k]) < 0.05 for k in ("HUB_12", "HUB_34", "HUB_5", "SLEEVE_12", "SLEEVE_34", "SLEEVE_5", "OUTPUT_FLANGE")))
    bad = [(n, int(c.HealthStatus)) for n, c in cons().items() if not (int(c.HealthStatus) == 11778 or (bool(c.Suppressed) and int(c.HealthStatus) == 11784))]
    rec = {"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "input_delta_deg": round(cum["INPUT_SHAFT"], 4), "counter_delta_deg": round(cum["COUNTERSHAFT"], 4),
           "expected_counter_delta_deg": round(exp_cs, 4), "output_delta_deg": round(cum["OUTPUT_SHAFT"], 4),
           "free_gears": {k: round(cum[k], 4) for k in ("GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5")},
           "expected_free_gears": {k: round(v, 4) for k, v in expg.items()},
           "hubs_sleeves_flange_delta_deg": {k: round(cum[k], 4) for k in ("HUB_12", "HUB_34", "HUB_5", "SLEEVE_12", "SLEEVE_34", "SLEEVE_5", "OUTPUT_FLANGE")},
           "unhealthy": bad, "poses": pose_log, "log_file": LOG, "verdict": "PASS" if ok and not bad else "FAIL"}
    log("RESULT: input %+.3f, CS %+.3f (expected %+.3f), output %+.3f, GEAR_1 %+.3f, GEAR_2 %+.3f, GEAR_3 %+.3f, GEAR_5 %+.3f, unhealthy %s -> %s" % (
        cum["INPUT_SHAFT"], cum["COUNTERSHAFT"], exp_cs, cum["OUTPUT_SHAFT"], cum["GEAR_1"], cum["GEAR_2"], cum["GEAR_3"], cum["GEAR_5"], bad[:3], rec["verdict"]))
    # restore drive to 270 (input back to nominal) and close WITHOUT saving
    C = cons(); C["DRIVE_INPUT_ANGLE"].Angle.Expression = "270 deg"; asm.Update()
    log("restored drive 270; closing without saving. master on disk unchanged (canonical neutral).")
    json.dump(rec, open(OUT, "w"), indent=1)
    asm.Close(True)
    log("NEUTRAL_DEDICATED_DONE", rec["verdict"])
except Exception:
    traceback.print_exc()
    try: T.close_all(app)
    except Exception: pass
finally:
    app.SilentOperation = False
