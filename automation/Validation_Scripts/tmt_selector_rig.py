# -*- coding: utf-8 -*-
"""Rev A.4 functional selector rig: builds a dedicated assembly of the selector parts and sweeps the lever through
all H-gate poses (neutral, lane selection, forward engagements, reverse gate with lockout plunger blocked/released),
setting occurrence transforms from rigid-body kinematics about the pivot and checking 3D interference at every pose.
Run inside Inventor: exec(open(...).read(), globals())
"""
import os, sys, json, math, time, traceback, shutil
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
HERE = os.path.join(ROOT, "14_Automation", "Build_Scripts")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_inv as T
T.init(app)
from inv_helpers import cast, mm
app.SilentOperation = True
TG = app.TransientGeometry
RIG_DIR = os.path.join(ROOT, "13_Simulation", "Selector_Rig"); os.makedirs(RIG_DIR, exist_ok=True)
RIG_PATH = os.path.join(RIG_DIR, "Selector_Rig.iam")
OUT = os.path.join(RIG_DIR, "selector_motion_results.json")
PIV = (260.0, 0.0, 181.0)
L = 72.5
GATE_Z = 245.0
LOCKOUT_RETRACT = 15.5

def mat_I(origin=(0.0, 0.0, 0.0)):
    m = TG.CreateMatrix()
    m.SetCoordinateSystem(TG.CreatePoint(mm(origin[0]), mm(origin[1]), mm(origin[2])),
                          TG.CreateVector(1, 0, 0), TG.CreateVector(0, 1, 0), TG.CreateVector(0, 0, 1))
    return m

def mat_C(origin, xc, yc, zc):
    m = TG.CreateMatrix()
    m.SetCoordinateSystem(TG.CreatePoint(mm(origin[0]), mm(origin[1]), mm(origin[2])),
                          TG.CreateVector(*xc), TG.CreateVector(*yc), TG.CreateVector(*zc))
    return m

def rot_from_u(u):
    ux, uy, uz = u
    c = uz
    kx, ky, kz = -uy, ux, 0.0
    s = math.sqrt(kx * kx + ky * ky + kz * kz)
    if s < 1e-12:
        return [[1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]]
    kx, ky, kz = kx / s, ky / s, kz / s
    K = [[0, -kz, ky], [kz, 0, -kx], [-ky, kx, 0]]
    R = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            k2 = sum(K[i][p] * K[p][j] for p in range(3))
            R[i][j] = (1.0 if i == j else 0.0) + s * K[i][j] + (1.0 - c) * k2
    return R

def mat_for_rigid_move(R):
    # world = P + R*(local - P) = R*local + (P - R*P)
    t = [PIV[i] - sum(R[i][j] * PIV[j] for j in range(3)) for i in range(3)]
    m = TG.CreateMatrix()
    m.SetCoordinateSystem(TG.CreatePoint(mm(t[0]), mm(t[1]), mm(t[2])),
                          TG.CreateVector(R[0][0], R[1][0], R[2][0]),
                          TG.CreateVector(R[0][1], R[1][1], R[2][1]),
                          TG.CreateVector(R[0][2], R[1][2], R[2][2]))
    return m

def pose_kin(dx, ytip):
    # finger target T = (260+dx, ytip, z) on sphere radius L below pivot
    rem = L * L - dx * dx - ytip * ytip
    if rem < 0:
        raise ValueError("unreachable %s %s" % (dx, ytip))
    dz = math.sqrt(rem)
    u = (-dx / L, -ytip / L, dz / L)
    R = rot_from_u(u)
    s = (GATE_Z - PIV[2]) / u[2]
    gx = PIV[0] + s * u[0]; gy = PIV[1] + s * u[1]
    r = 7.0
    sx = r * math.sqrt(1.0 + (u[0] / u[2]) ** 2)
    sy = r * math.sqrt(1.0 + (u[1] / u[2]) ** 2)
    return {"u": u, "R": R, "gate_center": (round(gx, 3), round(gy, 3)), "support_xy": (round(sx, 3), round(sy, 3)),
            "finger_center": (round(260.0 - L * u[0], 3), round(-L * u[1], 3), round(181.0 - L * u[2], 3))}

SLOTS = {"1_2": (51.0, 241.5, 278.5, 12.0), "3_4": (13.6, 243.5, 276.5, 8.5), "5": (-13.6, 243.5, 276.5, 8.5), "R": (-51.3, 251.5, 283.0, 12.5)}
CROSS = (252.0, 268.0, -62.0, 62.0)

def gate_margins(k, lane):
    gx, gy = k["gate_center"]; sx, sy = k["support_xy"]
    u = k["u"]
    sx = sx + 3.0 * abs(u[0] / u[2])   # union over the 6 mm gate plate thickness
    sy = sy + 3.0 * abs(u[1] / u[2])
    if lane in SLOTS:
        yc, x0, x1, yh = SLOTS[lane]
        return {"slot": lane, "x_min": round(gx - sx - x0, 2), "x_max": round(x1 - (gx + sx), 2),
                "y_lo": round((gy - sy) - (yc - yh), 2), "y_hi": round((yc + yh) - (gy + sy), 2)}
    x0, x1, y0, y1 = CROSS
    return {"slot": "cross", "x_min": round(gx - sx - x0, 2), "x_max": round(x1 - (gx + sx), 2),
            "y_lo": round((gy - sy) - y0, 2), "y_hi": round(y1 - (gy + sy), 2)}

PART_LIST = [
    ("UPPER_COVER", r"09_Housing\S5M-172_Upper_Cover.ipt", "I", (0, 0, 0)),
    ("LEVER_HOUSING", r"07_Shift_Selector\S5M-140_Shift_Lever_Housing.ipt", "I", (0, 0, 0)),
    ("GATE_PLATE", r"07_Shift_Selector\S5M-141_Gate_Plate.ipt", "I", (0, 0, 0)),
    ("SHIFT_LEVER", r"07_Shift_Selector\S5M-139_Shift_Lever.ipt", "I", (0, 0, 0)),
    ("SELECTOR_FINGER", r"07_Shift_Selector\S5M-142_Selector_Finger.ipt", "I", (0, 0, 0)),
    ("RAIL_1_2", r"07_Shift_Selector\S5M-131_Rail_1_2.ipt", "I", (0, 0, 0)),
    ("RAIL_3_4", r"07_Shift_Selector\S5M-133_Rail_3_4.ipt", "I", (0, 0, 0)),
    ("RAIL_5", r"07_Shift_Selector\S5M-135_Rail_5.ipt", "I", (0, 0, 0)),
    ("RAIL_R", r"07_Shift_Selector\S5M-137_Rail_Reverse.ipt", "I", (0, 0, 0)),
    ("FORK_1_2", r"07_Shift_Selector\S5M-132_Fork_1_2.ipt", "I", (0, 0, 0)),
    ("FORK_3_4", r"07_Shift_Selector\S5M-134_Fork_3_4.ipt", "I", (0, 0, 0)),
    ("FORK_5", r"07_Shift_Selector\S5M-136_Fork_5.ipt", "I", (0, 0, 0)),
    ("FORK_R", r"07_Shift_Selector\S5M-138_Fork_Reverse.ipt", "I", (0, 0, 0)),
    ("LOCKOUT_PLUNGER", r"07_Shift_Selector\S5M-146_Reverse_Lockout_Plunger.ipt", "C", (260.0, -80.5, 245.5)),
]
for yi, y in enumerate((-45.0, -15.0, 15.0, 45.0)):
    for xi, x in enumerate(((170.0, 330.0) if y == 15.0 else (170.0, 350.0))):
        PART_LIST.append(("DETENT_BALL_%d_%d" % (yi + 1, xi + 1), r"07_Shift_Selector\S5M-143_Detent_Ball.ipt", "BALL", (x, y)))
        PART_LIST.append(("DETENT_SPRING_%d_%d" % (yi + 1, xi + 1), r"07_Shift_Selector\S5M-144_Detent_Spring.ipt", "I", (x, y, 112.8)))

def add_occ(ac, name, rel, kind, pos):
    path = os.path.join(ROOT, rel)
    if kind == "I":
        m = mat_I(pos)
    elif kind == "C":
        m = mat_C(pos, (1, 0, 0), (0, 0, -1), (0, 1, 0))
    elif kind == "BALL":
        m = mat_C((pos[0], pos[1] - 3.6, 108.8), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    o = ac.Occurrences.Add(path, m)
    o.Name = name
    return o

# pose list: name, dx, ytip, lane_for_slot, rail shifts dict, plunger_retract, note
POSES = [
    ("N_Neutral", 0.0, 0.0, None, {}, 0.0, "neutral lever vertical in cross channel"),
    ("SEL_1_2", 0.0, -45.0, "1_2", {}, 0.0, "select 1/2 lane"),
    ("SEL_3_4", 0.0, -15.0, "3_4", {}, 0.0, "select 3/4 lane"),
    ("SEL_5", 0.0, 15.0, "5", {}, 0.0, "select 5th lane"),
    ("SEL_R_blocked", 0.0, 45.0, "R", {}, 0.0, "reverse gate selected with lockout plunger PROTRUDED -> collision expected"),
    ("SEL_R_released", 0.0, 45.0, "R", {}, LOCKOUT_RETRACT, "reverse gate selected with lockout plunger RETRACTED"),
    ("G1_1st", 8.87, -45.0, "1_2", {"RAIL_1_2": 8.8, "FORK_1_2": 8.8}, 0.0, "1st: rail 1/2 +8.8"),
    ("G2_2nd", -8.87, -45.0, "1_2", {"RAIL_1_2": -8.8, "FORK_1_2": -8.8}, 0.0, "2nd: rail 1/2 -8.8"),
    ("G3_3rd", 8.87, -15.0, "3_4", {"RAIL_3_4": 8.8, "FORK_3_4": 8.8}, 0.0, "3rd: rail 3/4 +8.8"),
    ("G4_4th", -8.87, -15.0, "3_4", {"RAIL_3_4": -8.8, "FORK_3_4": -8.8}, 0.0, "4th: rail 3/4 -8.8"),
    ("G5_5th", 8.87, 15.0, "5", {"RAIL_5": 8.8, "FORK_5": 8.8}, 0.0, "5th: rail 5 +8.8"),
    ("R_input_released", -12.17, 45.0, "R", {}, LOCKOUT_RETRACT, "reverse relay input stroke -12.3 (relay output -49 -> rail R not modelled in rig)"),
]

try:
    T.close_all(app)
    for _old in (RIG_PATH,):
        if os.path.isfile(_old):
            try: os.remove(_old)
            except Exception as e: print('remove warn', str(e)[:80])
    doc = T.new_asm(app); ac = doc.ComponentDefinition
    occ = {}
    for name, rel, kind, pos in PART_LIST:
        occ[name] = add_occ(ac, name, rel, kind, pos)
    doc.SaveAs(RIG_PATH, False)
    try:
        ps = doc.PropertySets.Item("Inventor Summary Information"); ps.Item("Author").Value = "Taha Zare"
        ps2 = doc.PropertySets.Item("Design Tracking Properties"); ps2.Item("Designer").Value = "Taha Zare"; ps2.Item("Engineer").Value = "Taha Zare"; ps2.Item("Title").Value = "S5M Selector Functional Rig (Rev A.4)"; ps2.Item("Description").Value = "Selector conformance rig: lever, finger, gate plate, tower, rails, forks, lockout plunger, detent balls/springs"
    except Exception as e:
        print("prop warn", str(e)[:80])
    print("RIG_SAVED", RIG_PATH, "occurrences", ac.Occurrences.Count)

    rails = {"1_2": "RAIL_1_2", "3_4": "RAIL_3_4", "5": "RAIL_5", "R": "RAIL_R"}
    balls = {"RAIL_1_2": ["DETENT_BALL_1_1", "DETENT_BALL_1_2"], "RAIL_3_4": ["DETENT_BALL_2_1", "DETENT_BALL_2_2"],
             "RAIL_5": ["DETENT_BALL_3_1", "DETENT_BALL_3_2"], "RAIL_R": ["DETENT_BALL_4_1", "DETENT_BALL_4_2"]}
    res = {"meta": {"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "rig": RIG_PATH, "pivot_mm": PIV, "lower_arm_mm": L,
                    "note": "Poses set by rigid-body kinematics about pivot; 3D interference via native AnalyzeInterference on the rig at each pose. Reverse rail R is driven through a reverse relay (not modelled); rig checks the relay input stroke only."},
           "poses": []}
    total_checks = 0; total_fail = 0
    for pname, dx, ytip, lane, shifts, retract, note in POSES:
        if shifts:
            # exact kinematic stroke: finger face tangent to the rail lug face at the commanded rail shift (-0.005 mm safety)
            rail_dx = [v for kk, v in shifts.items() if kk.startswith("RAIL_")][0]
            sgn = 1.0 if rail_dx > 0 else -1.0
            face_x = (273.0 + rail_dx) if rail_dx > 0 else (247.0 + rail_dx)
            d = 8.9
            for _it in range(4):
                kk = pose_kin(sgn * d, ytip); R0 = kk["R"]
                sx_block = 12.8 * abs(R0[0][0]) + 6.0 * abs(R0[0][1]) + 2.5 * abs(R0[0][2]) + 0.005
                d = ((face_x - 260.0 - sx_block) if rail_dx > 0 else (260.0 - face_x - sx_block))
            dx = sgn * d
        k = pose_kin(dx, ytip)
        R = k["R"]
        # reset all moving parts
        occ["SHIFT_LEVER"].Transformation = mat_for_rigid_move(R)
        occ["SELECTOR_FINGER"].Transformation = mat_for_rigid_move(R)
        for nm in ("RAIL_1_2", "RAIL_3_4", "RAIL_5", "RAIL_R", "FORK_1_2", "FORK_3_4", "FORK_5", "FORK_R"):
            occ[nm].Transformation = mat_I((shifts.get(nm, 0.0), 0.0, 0.0))
        occ["LOCKOUT_PLUNGER"].Transformation = mat_C((260.0, -80.5 - retract, 245.5), (1, 0, 0), (0, 0, -1), (0, 1, 0))
        asm = cast(doc, "AssemblyDocument"); asm.Update()
        pairs = [
            ["SHIFT_LEVER", "GATE_PLATE"], ["SHIFT_LEVER", "LEVER_HOUSING"], ["SHIFT_LEVER", "UPPER_COVER"],
            ["SELECTOR_FINGER", "LEVER_HOUSING"], ["SELECTOR_FINGER", "UPPER_COVER"],
            ["SELECTOR_FINGER", "RAIL_1_2"], ["SELECTOR_FINGER", "RAIL_3_4"], ["SELECTOR_FINGER", "RAIL_5"], ["SELECTOR_FINGER", "RAIL_R"],
            ["SELECTOR_FINGER", "FORK_1_2"], ["SELECTOR_FINGER", "FORK_3_4"], ["SELECTOR_FINGER", "FORK_5"], ["SELECTOR_FINGER", "FORK_R"],
            ["SHIFT_LEVER", "SELECTOR_FINGER"], ["GATE_PLATE", "LEVER_HOUSING"], ["LEVER_HOUSING", "UPPER_COVER"],
            ["LOCKOUT_PLUNGER", "GATE_PLATE"], ["LOCKOUT_PLUNGER", "SHIFT_LEVER"],
            ["RAIL_1_2", "FORK_1_2"], ["RAIL_3_4", "FORK_3_4"], ["RAIL_5", "FORK_5"], ["RAIL_R", "FORK_R"],
            ["RAIL_1_2", "UPPER_COVER"], ["RAIL_3_4", "UPPER_COVER"], ["RAIL_5", "UPPER_COVER"], ["RAIL_R", "UPPER_COVER"],
            ["FORK_1_2", "UPPER_COVER"], ["FORK_3_4", "UPPER_COVER"], ["FORK_5", "UPPER_COVER"], ["FORK_R", "UPPER_COVER"],
        ]
        for rn, bl in balls.items():
            for bn in bl:
                pairs.append([bn, rn]); pairs.append([bn, "UPPER_COVER"])
            for bn in bl:
                pairs.append([bn, bn.replace("BALL", "SPRING")])
            spr = [b.replace("BALL", "SPRING") for b in bl]
            for sn in spr:
                pairs.append([sn, "UPPER_COVER"]); pairs.append([sn, rn])
        rec = {"pose": pname, "dx_mm": dx, "tip_y_mm": ytip, "lane": lane, "rail_shifts_mm": shifts, "lockout_retract_mm": retract,
               "lever_u": [round(v, 5) for v in k["u"]], "finger_center_mm": k["finger_center"], "gate_center_mm": k["gate_center"],
               "gate_margins_mm": gate_margins(k, lane if lane else "cross"), "note": note, "tests": []}
        for pair in pairs:
            col = app.TransientObjects.CreateObjectCollection(); col.Add(occ[pair[0]]); col.Add(occ[pair[1]])
            r = ac.AnalyzeInterference(col, None)
            vol = 0.0
            for i in range(1, r.Count + 1):
                vol += float(r.Item(i).Volume) * 1000.0
            rec["tests"].append({"pair": pair, "volume_mm3": round(vol, 4), "ok": vol <= 0.1})
            total_checks += 1
            if vol > 0.1: total_fail += 1
        rec["fail_pairs"] = [t for t in rec["tests"] if not t["ok"]]
        res["poses"].append(rec)
        print("POSE", pname, "gate", rec["gate_center_mm"], "margins", rec["gate_margins_mm"], "fails", [(t["pair"], t["volume_mm3"]) for t in rec["fail_pairs"]])
    res["summary"] = {"poses": len(POSES), "checks": total_checks, "failed_checks": total_fail}
    json.dump(res, open(OUT, "w"), indent=1)
    # restore neutral transforms and save rig at neutral
    k0 = pose_kin(0.0, 0.0)
    occ["SHIFT_LEVER"].Transformation = mat_for_rigid_move(k0["R"]); occ["SELECTOR_FINGER"].Transformation = mat_for_rigid_move(k0["R"])
    for nm in ("RAIL_1_2", "RAIL_3_4", "RAIL_5", "RAIL_R", "FORK_1_2", "FORK_3_4", "FORK_5", "FORK_R"):
        occ[nm].Transformation = mat_I((0.0, 0.0, 0.0))
    occ["LOCKOUT_PLUNGER"].Transformation = mat_C((260.0, -80.5, 245.5), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    doc.Save()
    print("SELECTOR_RIG_DONE", res["summary"])
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
