# -*- coding: utf-8 -*-
"""Create saved operating-state configuration assemblies in 13_Simulation/Configurations/.
Run: TMT_CFG_STATES=['Neutral','1st']; exec(open(...).read(), globals())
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
ASM_PATH = os.path.join(ROOT, "11_Main_Assembly", "5Speed_Manual_Transmission.iam")
CFG_DIR = os.path.join(ROOT, "13_Simulation", "Configurations")
os.makedirs(CFG_DIR, exist_ok=True)
STATES = globals().get("TMT_CFG_STATES", ["Neutral", "1st", "2nd", "3rd", "4th", "5th", "Reverse"])
NAMES = ["INPUT_SHAFT", "COUNTERSHAFT", "GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5", "OUTPUT_SHAFT", "REV_IDLER", "REV_OUT_GEAR"]
LOCK = {"1st": "LOCK_1", "2nd": "LOCK_2", "3rd": "LOCK_3", "4th": "LOCK_4", "5th": "LOCK_5"}
ENGAGE = {"1st": {"S12_Travel": "8.8 mm", "Rail_12_Pos": "8.8 mm"},
          "2nd": {"S12_Travel": "-8.8 mm", "Rail_12_Pos": "-8.8 mm"},
          "3rd": {"S34_Travel": "8.8 mm", "Rail_34_Pos": "8.8 mm"},
          "4th": {"S34_Travel": "-8.8 mm", "Rail_34_Pos": "-8.8 mm"},
          "5th": {"S5_Travel": "8.8 mm", "Rail_5_Pos": "8.8 mm"},
          "Reverse": {"X_Idler": "-49 mm", "Rail_R_Pos": "-49 mm"}}
app.SilentOperation = True
try:
    for state in STATES:
        t0 = time.time()
        T.close_all(app)
        asm = cast(app.Documents.Open(ASM_PATH, True), "AssemblyDocument"); ac = asm.ComponentDefinition
        def cons(): return {ac.Constraints.Item(i).Name: ac.Constraints.Item(i) for i in range(1, ac.Constraints.Count + 1)}
        def angle(nm):
            for i in range(1, ac.Occurrences.Count + 1):
                o = ac.Occurrences.Item(i)
                if o.Name == nm:
                    tr = o.Transformation; org, x, y, z = tr.GetCoordinateSystem()
                    return math.degrees(math.atan2(-x.Y, x.Z))
            raise KeyError(nm)
        C = cons()
        for n in list(LOCK.values()) + ["GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT"]:
            C[n].Suppressed = True
        C["DRIVE_INPUT_ANGLE"].Angle.Expression = "270 deg"
        up = ac.Parameters.UserParameters
        for nm in ("S12_Travel", "S34_Travel", "S5_Travel", "X_Idler", "Rail_12_Pos", "Rail_34_Pos", "Rail_5_Pos", "Rail_R_Pos"):
            up.Item(nm).Expression = "0 mm"
        asm.Update()
        rec = {"state": state, "file": None}
        if state != "Neutral":
            out_ang = angle("OUTPUT_SHAFT")
            if state in ("1st", "2nd", "3rd", "5th"):
                gn = {"1st": "GEAR_1", "2nd": "GEAR_2", "3rd": "GEAR_3", "5th": "GEAR_5"}[state]
                rg = 1.0 / P.RATIOS[state]
                theta0 = angle(gn)
                best = None
                for k in range(-25, 26):
                    din = ((out_ang + 15.0 * k) - theta0) / rg
                    if best is None or abs(din) < abs(best):
                        best = din
                din = best
            else:  # 4th: input dog slots align with sleeve lugs
                theta0 = angle("INPUT_SHAFT")
                best = None
                for k in range(-25, 26):
                    din = (out_ang + 15.0 * k) - theta0
                    if best is None or abs(din) < abs(best):
                        best = din
                din = best
            drv = 270.0 - din
            C = cons(); C["DRIVE_INPUT_ANGLE"].Angle.Expression = "%.4f deg" % drv; asm.Update()
            for nm, ex in ENGAGE[state].items():
                up.Item(nm).Expression = ex
            asm.Update()
            if state in LOCK:
                C = cons(); C[LOCK[state]].Suppressed = False
            else:
                C = cons(); C["GEAR_REV_CS_IDLER"].Suppressed = False; C["GEAR_REV_IDLER_OUT"].Suppressed = False
            asm.Update()
            rec["drive_constraint_deg"] = round(drv, 4)
            rec["engage"] = ENGAGE[state]
            rec["coupling"] = LOCK.get(state, "GEAR_REV_CS_IDLER + GEAR_REV_IDLER_OUT")
        # health check
        bad = []
        for n, c in cons().items():
            h = int(c.HealthStatus); sup = bool(c.Suppressed)
            if h != 11778 and not (sup and h == 11784):
                bad.append((n, h, sup))
        rec["unhealthy"] = bad[:8]
        rec["angles_deg"] = {n: round(angle(n), 3) for n in NAMES}
        out_path = os.path.join(CFG_DIR, "State_%s.iam" % state)
        T.close_if_open(app, out_path)
        asm.Update2(True)
        asm.SaveAs(out_path, False)
        rec["file"] = out_path
        rec["elapsed_s"] = round(time.time() - t0, 1)
        print("CONFIG", state, "saved", os.path.basename(out_path), "unhealthy", bad[:5], "angles", rec["angles_deg"], "t", rec["elapsed_s"])
        asm.Close(True)
        # log recipe
        rp = os.path.join(ROOT, "13_Simulation", "configurations.json")
        R = json.load(open(rp)) if os.path.isfile(rp) else {}
        R[state] = rec
        json.dump(R, open(rp, "w"), indent=1)
    print("CONFIGS_DONE", STATES)
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False
