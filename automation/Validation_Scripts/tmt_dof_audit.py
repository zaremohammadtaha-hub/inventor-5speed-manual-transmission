# -*- coding: utf-8 -*-
"""Read-only DOF / constraint audit of the main assembly; writes 13_Simulation/dof_audit.json."""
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
ASM = os.path.join(ROOT, "11_Main_Assembly", "5Speed_Manual_Transmission.iam")
OUT = os.path.join(ROOT, "13_Simulation", "dof_audit.json")
app.SilentOperation = True
try:
    T.close_all(app)
    asm = cast(app.Documents.Open(ASM, False), "AssemblyDocument")
    ac = asm.ComponentDefinition
    C = {}
    for i in range(1, ac.Constraints.Count + 1):
        c = ac.Constraints.Item(i)
        C[c.Name] = c
    un = []
    for n, c in C.items():
        h = int(c.HealthStatus); sup = bool(c.Suppressed)
        if h != 11778 and not (sup and h == 11784):
            un.append((n, h, sup))
    grounded = []; names = []
    for i in range(1, ac.Occurrences.Count + 1):
        o = ac.Occurrences.Item(i); names.append(o.Name)
        if o.Grounded: grounded.append(o.Name)
    def group(pred):
        return sorted(n for n in C if pred(n))
    g = {
        "stationary_3flush_locks": group(lambda n: n.startswith("LOCK_") and not any(n.startswith("LOCK_%d" % k) for k in range(1, 6))),
        "gear_mesh_relations": group(lambda n: n.startswith("GEAR_") and n not in ("GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT")),
        "reverse_mesh_relations": group(lambda n: n in ("GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT")),
        "selectable_locks": group(lambda n: n in ("LOCK_1", "LOCK_2", "LOCK_3", "LOCK_4", "LOCK_5")),
        "axis_mates": group(lambda n: n.startswith(("AX_", "BRGAX_", "HUBAX_", "SLAX_", "RGAX_"))),
        "axial_positions": group(lambda n: n.startswith(("POS_", "BRGPOS_", "HUBPOS_", "SLPOS_", "RGPOS_"))),
        "rotation_couplings_1to1": group(lambda n: n.startswith(("HUBROT_", "SLROT_", "RGROT_", "FLANGE_ROT", "REVOUT_ROT"))),
        "rail_guides": group(lambda n: n.startswith("RAILGUIDE_")),
        "rail_positions": group(lambda n: n.startswith("RAILPOS_")),
        "fork_ties": group(lambda n: n.startswith("FORKTIE_")),
        "drive_angle": group(lambda n: n == "DRIVE_INPUT_ANGLE"),
    }
    out = {"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "occurrences": ac.Occurrences.Count, "constraints": ac.Constraints.Count,
           "unhealthy": un, "grounded": grounded, "occ_names": sorted(names),
           "constraint_groups": {k: {"count": len(v), "names": v} for k, v in g.items()},
           "suppressed": sorted(n for n, c in C.items() if bool(c.Suppressed)),
           "total_grouped": sum(len(v) for v in g.values())}
    json.dump(out, open(OUT, "w"), indent=1)
    print("DOF_AUDIT_DONE", {k: len(v) for k, v in g.items()}, "ungrouped", ac.Constraints.Count - out["total_grouped"], "unhealthy", un[:5], "grounded", grounded)
    asm.Close(True)
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
