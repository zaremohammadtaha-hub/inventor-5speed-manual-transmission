# -*- coding: utf-8 -*-
"""Verify each saved State_*.iam configuration: constraint health, active couplings, sleeve/rail/idler positions, dog-slot phase."""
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
CFG = os.path.join(ROOT, "13_Simulation", "Configurations")
OUT = os.path.join(ROOT, "13_Simulation", "state_config_verification.json")
STATES = ["Neutral", "1st", "2nd", "3rd", "4th", "5th", "Reverse"]
EXPECT_LOCK = {"Neutral": None, "1st": "LOCK_1", "2nd": "LOCK_2", "3rd": "LOCK_3", "4th": "LOCK_4", "5th": "LOCK_5", "Reverse": None}
SYNC_STATION = {"SLEEVE_12": 260.0, "SLEEVE_34": 110.0, "SLEEVE_5": 353.0}
app.SilentOperation = True
res = {"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "states": {}}
try:
    for st in STATES:
        p = os.path.join(CFG, "State_%s.iam" % st)
        T.close_all(app)
        rec = {"file": p, "exists": os.path.isfile(p)}
        try:
            asm = cast(app.Documents.Open(p, True), "AssemblyDocument")
            ac = asm.ComponentDefinition
            occ = {}
            for i in range(1, ac.Occurrences.Count + 1):
                o = ac.Occurrences.Item(i)
                occ[o.Name] = o
            C = {}
            for i in range(1, ac.Constraints.Count + 1):
                c = ac.Constraints.Item(i); C[c.Name] = c
            suppressed = sorted(n for n, c in C.items() if bool(c.Suppressed))
            active = sorted(n for n, c in C.items() if not bool(c.Suppressed))
            unhealthy = []
            for n, c in C.items():
                h = int(c.HealthStatus); sup = bool(c.Suppressed)
                if h != 11778 and not (sup and h == 11784):
                    unhealthy.append((n, h, sup))
            rec["occ_count"] = ac.Occurrences.Count
            rec["constraint_count"] = ac.Constraints.Count
            rec["unhealthy"] = unhealthy
            rec["grounded"] = [n for n, o in occ.items() if o.Grounded]
            rec["active_locks"] = [n for n in ("LOCK_1", "LOCK_2", "LOCK_3", "LOCK_4", "LOCK_5") if n in active]
            rec["rev_active"] = [n for n in ("GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT") if n in active]
            exp_l = EXPECT_LOCK[st]
            rec["expected_lock"] = exp_l
            if st == "Reverse":
                lock_ok = rec["active_locks"] == [] and rec["rev_active"] == ["GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT"]
            elif exp_l is None:
                lock_ok = rec["active_locks"] == [] and rec["rev_active"] == []
            else:
                lock_ok = rec["active_locks"] == [exp_l] and rec["rev_active"] == []
            rec["lock_state_ok"] = lock_ok
            # positions
            def orgx(nm):
                o = occ[nm].Transformation.Translation
                return round(o.X * 10.0, 3)
            rec["positions_x"] = {
                "SLEEVE_12": orgx("SLEEVE_12"), "SLEEVE_34": orgx("SLEEVE_34"), "SLEEVE_5": orgx("SLEEVE_5"),
                "REV_IDLER": orgx("REV_IDLER"), "RAIL_1_2": orgx("RAIL_1_2"), "RAIL_3_4": orgx("RAIL_3_4"),
                "RAIL_5": orgx("RAIL_5"), "RAIL_R": orgx("RAIL_R"),
            }
            p = rec["positions_x"]
            exp_pos = {"Neutral": (260.0, 110.0, 353.0, 0.0), "1st": (268.8, 110.0, 353.0, 0.0), "2nd": (251.2, 110.0, 353.0, 0.0),
                       "3rd": (260.0, 118.8, 353.0, 0.0), "4th": (260.0, 101.2, 353.0, 0.0), "5th": (260.0, 110.0, 361.8, 0.0),
                       "Reverse": (260.0, 110.0, 353.0, -49.0)}[st]
            pos_ok = (abs(p["SLEEVE_12"] - exp_pos[0]) < 0.05 and abs(p["SLEEVE_34"] - exp_pos[1]) < 0.05
                      and abs(p["SLEEVE_5"] - exp_pos[2]) < 0.05 and abs(p["REV_IDLER"] - exp_pos[3]) < 0.05)
            rec["positions_ok"] = pos_ok
            # dog alignment phase mod 15 deg
            def ang(nm):
                tr = occ[nm].Transformation; o, x, y, z = tr.GetCoordinateSystem()
                return math.degrees(math.atan2(-x.Y, x.Z))
            def mod15(a):
                v = a % 15.0
                return round(min(v, 15.0 - v), 4)
            a_out = ang("OUTPUT_SHAFT")
            rec["angles_deg"] = {n: round(ang(n), 3) for n in ("INPUT_SHAFT", "COUNTERSHAFT", "OUTPUT_SHAFT", "GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5", "REV_IDLER")}
            if st in ("1st", "2nd", "3rd", "5th"):
                gn = {"1st": "GEAR_1", "2nd": "GEAR_2", "3rd": "GEAR_3", "5th": "GEAR_5"}[st]
                rec["dog_phase_error_deg_mod15"] = mod15(ang(gn) - a_out)
                rec["dog_phase_ok"] = rec["dog_phase_error_deg_mod15"] < 0.15
            elif st == "4th":
                rec["dog_phase_error_deg_mod15"] = mod15(ang("INPUT_SHAFT") - a_out)
                rec["dog_phase_ok"] = rec["dog_phase_error_deg_mod15"] < 0.15
            else:
                rec["dog_phase_ok"] = None
            # idler axial + needle bearing follows
            rec["needle_idler_x"] = orgx("NEEDLE_IDLER")
            rec["needle_idler_ok"] = abs(rec["needle_idler_x"] - (491.0 + exp_pos[3])) < 0.1
            rec["verdict"] = "PASS" if (rec["occ_count"] == 60 and rec["constraint_count"] == 167 and not unhealthy and lock_ok and pos_ok and rec["needle_idler_ok"] and rec["dog_phase_ok"] in (True, None)) else "FAIL"
            asm.Close(True)
        except Exception:
            rec["error"] = traceback.format_exc()
            rec["verdict"] = "ERROR"
            try: T.close_all(app)
            except Exception: pass
        res["states"][st] = rec
        json.dump(res, open(OUT, "w"), indent=1)
        print("STATE_CONFIG", st, rec.get("verdict"), "locks", rec.get("active_locks"), "rev", rec.get("rev_active"), "positions_ok", rec.get("positions_ok"), "phase", rec.get("dog_phase_error_deg_mod15"), rec.get("dog_phase_ok"), "unhealthy", rec.get("unhealthy"))
    print("CONFIG_VERIFY_DONE")
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
