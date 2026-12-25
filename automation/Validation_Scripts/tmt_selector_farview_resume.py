# -*- coding: utf-8 -*-
"""Resume far-view rendering using existing Selector_Demo_Full.iam and already-rendered raw frames."""
import os, sys, json, math, time, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
HERE = os.path.join(ROOT, "14_Automation", "Build_Scripts")
if HERE not in sys.path: sys.path.insert(0, HERE)
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_inv as T
T.init(app)
from inv_helpers import cast, mm
app.SilentOperation = True
TG = app.TransientGeometry
DEMO = os.path.join(ROOT, "13_Simulation", "Selector_Rig", "Selector_Demo_Full.iam")
RAW = os.path.join(ROOT, "work", "selector_farview_raw")
META = os.path.join(ROOT, "work", "selector_farview_meta.json")
W, H = 1280, 800
PIV = (260.0, 0.0, 181.0); L = 72.5
CS_Y = -126.637; ID_Y, ID_Z = -93.85, 57.855
GEAR_PARTS = ["INPUT_SHAFT", "COUNTERSHAFT", "OUTPUT_SHAFT", "GEAR_3", "GEAR_2", "GEAR_1", "GEAR_5", "REV_OUT_GEAR",
              "REV_IDLER", "REV_PIN", "HUB_34", "HUB_12", "HUB_5", "SLEEVE_34", "SLEEVE_12", "SLEEVE_5", "OUTPUT_FLANGE"]
RATIOS = {"1st": 3.61538, "2nd": 2.04615, "3rd": 1.35343, "4th": 1.0, "5th": 0.82564, "Reverse": -3.63462}
FREE_RATIO = {"GEAR_1": 3.61538, "GEAR_2": 2.04615, "GEAR_3": 1.35343, "GEAR_5": 0.82564}

def mat_I(origin=(0.0, 0.0, 0.0)):
    m = TG.CreateMatrix(); m.SetCoordinateSystem(TG.CreatePoint(mm(origin[0]), mm(origin[1]), mm(origin[2])), TG.CreateVector(1, 0, 0), TG.CreateVector(0, 1, 0), TG.CreateVector(0, 0, 1)); return m
def mat_C(origin, xc, yc, zc):
    m = TG.CreateMatrix(); m.SetCoordinateSystem(TG.CreatePoint(mm(origin[0]), mm(origin[1]), mm(origin[2])), TG.CreateVector(*xc), TG.CreateVector(*yc), TG.CreateVector(*zc)); return m
def rot_from_u(u):
    ux, uy, uz = u; c = uz; kx, ky = -uy, ux; s = math.sqrt(kx * kx + ky * ky)
    if s < 1e-12: return [[1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]]
    kx, ky = kx / s, ky / s; K = [[0, 0, ky], [0, 0, -kx], [-ky, kx, 0]]; R = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            k2 = sum(K[i][p] * K[p][j] for p in range(3)); R[i][j] = (1.0 if i == j else 0.0) + s * K[i][j] + (1.0 - c) * k2
    return R
def mat_move(R):
    t = [PIV[i] - sum(R[i][j] * PIV[j] for j in range(3)) for i in range(3)]
    m = TG.CreateMatrix(); m.SetCoordinateSystem(TG.CreatePoint(mm(t[0]), mm(t[1]), mm(t[2])), TG.CreateVector(R[0][0], R[1][0], R[2][0]), TG.CreateVector(R[0][1], R[1][1], R[2][1]), TG.CreateVector(R[0][2], R[1][2], R[2][2])); return m
def pose_R(dx, ytip):
    rem = L * L - dx * dx - ytip * ytip
    return rot_from_u((-dx / L, -ytip / L, math.sqrt(max(1e-9, rem)) / L))
def stroke_for(rail_dx, ytip):
    sgn = 1.0 if rail_dx > 0 else -1.0
    face_x = (273.0 + rail_dx) if rail_dx > 0 else (247.0 + rail_dx)
    d = 8.9
    for _ in range(4):
        R0 = pose_R(sgn * d, ytip); sx = 12.8 * abs(R0[0][0]) + 6.0 * abs(R0[0][1]) + 2.5 * abs(R0[0][2]) + 0.005
        d = (face_x - 260.0 - sx) if rail_dx > 0 else (260.0 - face_x - sx)
    return sgn * d
def Rx(theta_deg, v):
    th = math.radians(theta_deg); c = math.cos(th); s = math.sin(th); return (v[0], c * v[1] - s * v[2], s * v[1] + c * v[2])
def mat_rot(base, theta, cy=0.0, cz=0.0, dx=0.0):
    O = base["o"]
    def rp(p):
        q = Rx(theta, (p[0], p[1] - cy, p[2] - cz)); return (q[0] + dx, q[1] + cy, q[2] + cz)
    nO = rp(O); nX = Rx(theta, base["x"]); nY = Rx(theta, base["y"]); nZ = Rx(theta, base["z"])
    m = TG.CreateMatrix(); m.SetCoordinateSystem(TG.CreatePoint(mm(nO[0]), mm(nO[1]), mm(nO[2])), TG.CreateVector(*nX), TG.CreateVector(*nY), TG.CreateVector(*nZ)); return m

def build_kp():
    def base_state(label="", sub="", kind="neutral", hold=0, trans=0):
        return {"label": label, "sub": sub, "kind": kind, "hold": hold, "trans": trans, "dx": 0.0, "ytip": 0.0, "retract": 0.0,
                "rail12": 0.0, "rail34": 0.0, "rail5": 0.0, "railR": 0.0, "s12": 0.0, "s34": 0.0, "s5": 0.0, "idler": 0.0, "ratio": 0.0}
    def gstate(gear, label, sub, hold=78, trans=8):
        k = base_state(label, sub, "gear", hold, trans)
        if gear == "1st": k.update(dx=stroke_for(8.8, -45.0), ytip=-45.0, rail12=8.8, s12=8.8)
        elif gear == "2nd": k.update(dx=stroke_for(-8.8, -45.0), ytip=-45.0, rail12=-8.8, s12=-8.8)
        elif gear == "3rd": k.update(dx=stroke_for(8.8, -15.0), ytip=-15.0, rail34=8.8, s34=8.8)
        elif gear == "4th": k.update(dx=stroke_for(-8.8, -15.0), ytip=-15.0, rail34=-8.8, s34=-8.8)
        elif gear == "5th": k.update(dx=stroke_for(8.8, 15.0), ytip=15.0, rail5=8.8, s5=8.8)
        elif gear == "Reverse": k.update(dx=-12.17, ytip=45.0, retract=15.5, railR=-49.0, idler=-49.0, kind="reverse")
        k["ratio"] = RATIOS[gear]; return k
    def lane_sel(ytip, label, sub, hold=0, trans=8):
        k = base_state(label, sub, "select", hold, trans); k["ytip"] = ytip; return k
    def shift_plane(ytip, label, sub, trans=8):
        k = base_state(label, sub, "select", 0, trans); k["ytip"] = ytip; return k
    def neutral(label="NEUTRAL", sub="", hold=0, trans=0, kind="neutral"):
        return base_state(label, sub, kind, hold, trans)
    KP = []
    KP.append(neutral("NEUTRAL", "Input shaft + countershaft rotate at −26/42 · free gears spin · output shaft stationary (0°)", hold=72))
    KP.append(lane_sel(-45.0, "SELECT 1/2 LANE", "Lever tilts in the H-gate · selector finger enters the 1/2 two-lug yoke", trans=10))
    KP.append(gstate("1st", "1st GEAR", "Rail/fork 1/2 +8.8 mm · sleeve engages 1st gear dog ring · output 3.615 : 1", trans=8))
    KP.append(shift_plane(-45.0, "SHIFTING · 1st → 2nd", "Lever returns to the shift plane X=260 · sleeve / rail return to 0"))
    KP.append(gstate("2nd", "2nd GEAR", "Rail/fork 1/2 −8.8 mm · sleeve engages 2nd gear · output 2.046 : 1", trans=8))
    KP.append(shift_plane(-45.0, "SHIFTING · 2nd → 3rd", "Lever back to shift plane, then neutral cross-channel"))
    KP.append(neutral("", "", trans=8)); KP.append(lane_sel(-15.0, "", "", trans=8))
    KP.append(gstate("3rd", "3rd GEAR", "Rail/fork 3/4 +8.8 mm · sleeve engages 3rd gear · output 1.353 : 1", trans=8))
    KP.append(shift_plane(-15.0, "SHIFTING · 3rd → 4th", "Lever returns to the shift plane X=260"))
    KP.append(gstate("4th", "4th GEAR — DIRECT 1:1", "Rail/fork 3/4 −8.8 mm · 3/4 sleeve locks output shaft directly to input shaft dog ring", trans=8))
    KP.append(shift_plane(-15.0, "SHIFTING · 4th → 5th", "Lever back to shift plane, then neutral cross-channel"))
    KP.append(neutral("", "", trans=8)); KP.append(lane_sel(15.0, "", "", trans=8))
    KP.append(gstate("5th", "5th GEAR", "Rail/fork 5 +8.8 mm · sleeve engages 5th gear · output 0.826 : 1 (overdrive)", trans=8))
    KP.append(shift_plane(15.0, "SHIFTING · 5th → REVERSE", "Lever returns to shift plane and neutral cross-channel"))
    KP.append(neutral("", "", trans=8))
    k = base_state("SELECT REVERSE LANE", "Lockout plunger retracted 15.5 mm · lever enters the reverse gate slot", "reverse", 0, 12); k.update(ytip=45.0, retract=15.5); KP.append(k)
    k = base_state("REVERSE GEAR", "Idler shifted −49 mm into mesh · rail/fork R −49 mm · output rotates opposite (−3.635 : 1)", "reverse", 78, 10); k.update(dx=-12.17, ytip=45.0, retract=15.5, railR=-49.0, idler=-49.0, ratio=RATIOS["Reverse"]); KP.append(k)
    k = base_state("SHIFTING · REVERSE → NEUTRAL", "Lever returns to shift plane · idler and rail R return to neutral park", "reverse", 0, 10); k.update(ytip=45.0, retract=15.5); KP.append(k)
    k = neutral("", "", trans=8); k["retract"] = 15.5; KP.append(k)
    KP.append(neutral("NEUTRAL — DEMO COMPLETE", "S5M 5-speed manual transmission · Rev A.4 selector + gear train · far-view demo", hold=30, trans=6, kind="neutral"))
    return KP

try:
    T.close_all(app)
    doc = cast(app.Documents.Open(DEMO, True), "AssemblyDocument")
    ac = doc.ComponentDefinition
    occ = {ac.Occurrences.Item(i).Name: ac.Occurrences.Item(i) for i in range(1, ac.Occurrences.Count + 1)}
    bases = {}
    for nm in GEAR_PARTS:
        o = occ[nm]; tr = o.Transformation; org, x, y, z = tr.GetCoordinateSystem()
        bases[nm] = {"o": [org.X * 10.0, org.Y * 10.0, org.Z * 10.0], "x": [x.X, x.Y, x.Z], "y": [y.X, y.Y, y.Z], "z": [z.X, z.Y, z.Z]}
    # camera
    cam = app.ActiveView.Camera; tgt = (248.0, -55.0, 112.0); dirv = (0.85, -1.05, 1.0); nrm = math.sqrt(sum(v * v for v in dirv)); dist = 120.0
    cam.Perspective = False; cam.Target = TG.CreatePoint(mm(tgt[0]), mm(tgt[1]), mm(tgt[2]))
    cam.Eye = TG.CreatePoint(mm(tgt[0] + dirv[0] / nrm * dist), mm(tgt[1] + dirv[1] / nrm * dist), mm(tgt[2] + dirv[2] / nrm * dist))
    cam.UpVector = TG.CreateUnitVector(0, 0, 1); cam.SetExtents(67.0, 41.875); cam.ApplyWithoutTransition(); time.sleep(0.5)

    KP = build_kp()
    keys = ("dx", "ytip", "retract", "rail12", "rail34", "rail5", "railR", "s12", "s34", "s5", "idler")
    plan = []; acc = {"in": 0.0, "cs": 0.0, "out": 0.0, "idler": 0.0}; prev = None; fi = 0; DPHI = 5.0
    for kp in KP:
        if kp["trans"] > 0 and prev is not None:
            n = kp["trans"]; cap_label = kp["label"] or prev["label"]; cap_sub = kp["sub"] or prev["sub"]; cap_kind = kp["kind"] if kp["label"] else prev["kind"]
            for j in range(1, n + 1):
                t = j / float(n); s = t * t * t * (t * (t * 6 - 15) + 10)
                p = {k: prev[k] + (kp[k] - prev[k]) * s for k in keys}; p["retract"] = p["retract"]
                plan.append({"i": fi, "p": p, "acc": dict(acc), "meta": {"i": fi, "label": cap_label, "sub": cap_sub, "kind": cap_kind, "phase": "move", "key": kp["label"]}}); fi += 1
        for h in range(kp["hold"]):
            acc["in"] += DPHI; acc["cs"] += -DPHI * 26.0 / 42.0; acc["out"] += DPHI * kp.get("ratio", 0.0)
            if kp.get("ratio", 0.0) < 0: acc["idler"] += DPHI * 0.68783
            p = {k: kp[k] for k in keys}
            plan.append({"i": fi, "p": p, "acc": dict(acc), "meta": {"i": fi, "label": kp["label"], "sub": kp["sub"], "kind": kp["kind"], "phase": "hold", "key": kp["label"]}}); fi += 1
        prev = kp
    json.dump({"width": W, "height": H, "fps": 24, "frames": [x["meta"] for x in plan]}, open(META, "w", encoding="utf-8"), indent=1)
    print("PLAN", len(plan), "frames", flush=True)

    def apply_state(p, a):
        R = pose_R(p["dx"], p["ytip"]); m = mat_move(R)
        occ["SHIFT_LEVER"].Transformation = m; occ["SELECTOR_FINGER"].Transformation = m
        occ["RAIL_1_2"].Transformation = mat_I((p["rail12"], 0.0, 0.0)); occ["FORK_1_2"].Transformation = mat_I((p["rail12"], 0.0, 0.0))
        occ["RAIL_3_4"].Transformation = mat_I((p["rail34"], 0.0, 0.0)); occ["FORK_3_4"].Transformation = mat_I((p["rail34"], 0.0, 0.0))
        occ["RAIL_5"].Transformation = mat_I((p["rail5"], 0.0, 0.0)); occ["FORK_5"].Transformation = mat_I((p["rail5"], 0.0, 0.0))
        occ["RAIL_R"].Transformation = mat_I((p["railR"], 0.0, 0.0)); occ["FORK_R"].Transformation = mat_I((p["railR"], 0.0, 0.0))
        occ["LOCKOUT_PLUNGER"].Transformation = mat_C((260.0, -80.5 - p["retract"], 245.5), (1, 0, 0), (0, 0, -1), (0, 1, 0))
        occ["INPUT_SHAFT"].Transformation = mat_rot(bases["INPUT_SHAFT"], a["in"])
        occ["COUNTERSHAFT"].Transformation = mat_rot(bases["COUNTERSHAFT"], a["cs"], CS_Y, 0.0)
        occ["OUTPUT_SHAFT"].Transformation = mat_rot(bases["OUTPUT_SHAFT"], a["out"]); occ["OUTPUT_FLANGE"].Transformation = mat_rot(bases["OUTPUT_FLANGE"], a["out"])
        for g, rat in FREE_RATIO.items(): occ[g].Transformation = mat_rot(bases[g], a["in"] / rat)
        occ["REV_OUT_GEAR"].Transformation = mat_rot(bases["REV_OUT_GEAR"], a["out"])
        occ["REV_IDLER"].Transformation = mat_rot(bases["REV_IDLER"], a["idler"], ID_Y, ID_Z, dx=p["idler"])
        occ["REV_PIN"].Transformation = mat_I((0, 0, 0))
        for h in ("HUB_34", "HUB_12", "HUB_5"): occ[h].Transformation = mat_rot(bases[h], a["out"])
        for sl, sx in (("SLEEVE_12", p["s12"]), ("SLEEVE_34", p["s34"]), ("SLEEVE_5", p["s5"])): occ[sl].Transformation = mat_rot(bases[sl], a["out"], 0.0, 0.0, dx=sx)
        doc.Update()

    t0 = time.time(); done = 0; skipped = 0
    for fr in plan:
        out = os.path.join(RAW, "raw_%05d.png" % fr["i"])
        if os.path.isfile(out):
            skipped += 1; continue
        if time.time() - t0 > 240.0:
            print("BUDGET_REACHED after", done, "new frames; remaining", len(plan) - skipped - done, flush=True); break
        apply_state(fr["p"], fr["acc"]); app.ActiveView.SaveAsBitmap(out, W, H); done += 1
        if done % 25 == 0: print("resume rendered", done, "frame", fr["i"], flush=True)
    remain = sum(1 for fr in plan if not os.path.isfile(os.path.join(RAW, "raw_%05d.png" % fr["i"])))
    print("RESUME_DONE new", done, "skipped", skipped, "remaining", remain, "total", len(plan), flush=True)
    doc.Close(True)
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
