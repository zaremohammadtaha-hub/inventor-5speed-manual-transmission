# -*- coding: utf-8 -*-
"""Render the Rev A.4 selector rig position sequence to raw PNG frames for the demo video.
Run inside Inventor: exec(open(...).read(), globals())
"""
import os, sys, json, math, time, shutil, traceback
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
RIG = os.path.join(ROOT, "13_Simulation", "Selector_Rig", "Selector_Rig.iam")
FRAMES_DIR = os.path.join(ROOT, "work", "selector_video_raw")
META = os.path.join(ROOT, "work", "selector_video_meta.json")
W, H = 1280, 800
PIV = (260.0, 0.0, 181.0)
L = 72.5
GATE_Z = 245.0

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
    kx, ky = -uy, ux
    s = math.sqrt(kx * kx + ky * ky)
    if s < 1e-12:
        return [[1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]]
    kx, ky = kx / s, ky / s
    K = [[0, 0, ky], [0, 0, -kx], [-ky, kx, 0]]
    R = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            k2 = sum(K[i][p] * K[p][j] for p in range(3))
            R[i][j] = (1.0 if i == j else 0.0) + s * K[i][j] + (1.0 - c) * k2
    return R

def mat_move(R):
    t = [PIV[i] - sum(R[i][j] * PIV[j] for j in range(3)) for i in range(3)]
    m = TG.CreateMatrix()
    m.SetCoordinateSystem(TG.CreatePoint(mm(t[0]), mm(t[1]), mm(t[2])),
                          TG.CreateVector(R[0][0], R[1][0], R[2][0]),
                          TG.CreateVector(R[0][1], R[1][1], R[2][1]),
                          TG.CreateVector(R[0][2], R[1][2], R[2][2]))
    return m

def pose_R(dx, ytip):
    rem = L * L - dx * dx - ytip * ytip
    if rem < 1e-6:
        raise ValueError("unreachable %s %s" % (dx, ytip))
    u = (-dx / L, -ytip / L, math.sqrt(rem) / L)
    return rot_from_u(u)

def stroke_for(rail_dx, ytip):
    sgn = 1.0 if rail_dx > 0 else -1.0
    face_x = (273.0 + rail_dx) if rail_dx > 0 else (247.0 + rail_dx)
    d = 8.9
    for _ in range(4):
        R0 = pose_R(sgn * d, ytip)
        sx = 12.8 * abs(R0[0][0]) + 6.0 * abs(R0[0][1]) + 2.5 * abs(R0[0][2]) + 0.005
        d = (face_x - 260.0 - sx) if rail_dx > 0 else (260.0 - face_x - sx)
    return sgn * d

# key poses (trans_in frames from previous key, hold frames)
KP = []
def add(label, sub, dx, ytip, shifts=None, retract=0.0, hold=0, trans=0, kind="neutral", key=None):
    KP.append({"label": label, "sub": sub, "dx": dx, "ytip": ytip, "shifts": shifts or {}, "retract": retract,
               "hold": hold, "trans": trans, "kind": kind, "key": key or label})

add("NEUTRAL", "Lever vertical · selector finger parked in the lug pocket · all rails at 0 mm", 0.0, 0.0, hold=20, kind="neutral", key="N")
add("SELECT 1/2 LANE", "Lever tilts laterally in the cross-channel · finger enters the 1/2 two-lug yoke", 0.0, -45.0, hold=12, trans=8, kind="select", key="SEL_12")
add("1st GEAR", "Finger pushes fork 1/2 lugs · rail / fork +8.8 mm · detent seats in the engaged notch", stroke_for(8.8, -45.0), -45.0, {"RAIL_1_2": 8.8, "FORK_1_2": 8.8}, hold=18, trans=6, kind="gear", key="G1")
add("", "", 0.0, -45.0, hold=0, trans=6, kind="select", key="")
add("2nd GEAR", "Finger pushes the front lugs · rail / fork −8.8 mm", stroke_for(-8.8, -45.0), -45.0, {"RAIL_1_2": -8.8, "FORK_1_2": -8.8}, hold=18, trans=6, kind="gear", key="G2")
add("", "", 0.0, -45.0, hold=0, trans=6, kind="select", key="")
add("", "", 0.0, 0.0, hold=0, trans=6, kind="neutral", key="")
add("SELECT 3/4 LANE", "Back through neutral cross-channel · lever tilts to the 3/4 lane", 0.0, -15.0, hold=12, trans=8, kind="select", key="SEL_34")
add("3rd GEAR", "Rail 3/4 and fork 3/4 shift +8.8 mm", stroke_for(8.8, -15.0), -15.0, {"RAIL_3_4": 8.8, "FORK_3_4": 8.8}, hold=18, trans=6, kind="gear", key="G3")
add("", "", 0.0, -15.0, hold=0, trans=6, kind="select", key="")
add("4th GEAR — DIRECT 1:1", "Rail 3/4 + fork shift −8.8 mm · 3/4 sleeve locks output to input dog ring", stroke_for(-8.8, -15.0), -15.0, {"RAIL_3_4": -8.8, "FORK_3_4": -8.8}, hold=18, trans=6, kind="gear", key="G4")
add("", "", 0.0, -15.0, hold=0, trans=6, kind="select", key="")
add("", "", 0.0, 0.0, hold=0, trans=6, kind="neutral", key="")
add("SELECT 5th LANE", "Neutral cross-channel to the 5th lane", 0.0, 15.0, hold=12, trans=8, kind="select", key="SEL_5")
add("5th GEAR", "Rail 5 + fork 5 shift +8.8 mm", stroke_for(8.8, 15.0), 15.0, {"RAIL_5": 8.8, "FORK_5": 8.8}, hold=18, trans=6, kind="gear", key="G5")
add("", "", 0.0, 15.0, hold=0, trans=6, kind="select", key="")
add("", "", 0.0, 0.0, hold=0, trans=6, kind="neutral", key="")
add("REVERSE GATE — BLOCKED", "Lockout plunger PROTRUDED · lever stopped at the plunger: reverse gate is locked (508 mm³ contact in rig)", 0.0, 38.0, hold=24, trans=10, kind="lock", key="LOCK_BLOCKED")
add("LOCKOUT RELEASED", "Plunger retracted 15.5 mm · reverse gate becomes selectable", 0.0, 38.0, retract=15.5, hold=16, trans=6, kind="lock", key="LOCK_RETRACT")
add("REVERSE GATE SELECTED", "Lever reaches the reverse gate slot · finger aligned with the reverse relay input", 0.0, 45.0, retract=15.5, hold=14, trans=6, kind="reverse", key="REV_SEL")
add("REVERSE RELAY INPUT −12.2 mm", "Relay output drives reverse rail R −49 mm (4:1 relay lever NOT modelled; rail R has no direct lugs)", -12.17, 45.0, retract=15.5, hold=22, trans=8, kind="reverse", key="REV_INPUT")
add("", "", 0.0, 45.0, retract=15.5, hold=0, trans=6, kind="reverse", key="")
add("", "", 0.0, 0.0, retract=15.5, hold=0, trans=10, kind="neutral", key="")
add("NEUTRAL — SEQUENCE COMPLETE", "Rev A.4 functional selector rig: 12 poses · 840 interference checks · 0 unintended failures · reverse relay NOT modelled", 0.0, 0.0, retract=0.0, hold=24, trans=6, kind="neutral", key="END")

try:
    T.close_all(app)
    if os.path.isdir(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    doc = cast(app.Documents.Open(RIG, True), "AssemblyDocument")
    doc.Activate()
    ac = doc.ComponentDefinition
    occ = {ac.Occurrences.Item(i).Name: ac.Occurrences.Item(i) for i in range(1, ac.Occurrences.Count + 1)}
    for n in ["UPPER_COVER", "LEVER_HOUSING", "FORK_3_4", "FORK_5", "FORK_R"]:
        try: occ[n].Visible = False
        except Exception: pass
    cam = app.ActiveView.Camera
    target = TG.CreatePoint(25.6, -1.0, 15.4)
    direction = (1.0, -1.25, 0.72)
    nrm = math.sqrt(sum(v * v for v in direction)); dist = 80.0
    cam.Perspective = False
    cam.Target = target
    cam.Eye = TG.CreatePoint(25.6 + direction[0] / nrm * dist, -1.0 + direction[1] / nrm * dist, 15.4 + direction[2] / nrm * dist)
    cam.UpVector = TG.CreateUnitVector(0, 0, 1)
    cam.SetExtents(34.0, 21.25)
    cam.ApplyWithoutTransition()
    time.sleep(0.6)

    def apply(p):
        R = pose_R(p["dx"], p["ytip"])
        m = mat_move(R)
        occ["SHIFT_LEVER"].Transformation = m
        occ["SELECTOR_FINGER"].Transformation = m
        for nm in ("RAIL_1_2", "RAIL_3_4", "RAIL_5", "RAIL_R", "FORK_1_2", "FORK_3_4", "FORK_5", "FORK_R"):
            occ[nm].Transformation = mat_I((p["shifts"].get(nm, 0.0), 0.0, 0.0))
        occ["LOCKOUT_PLUNGER"].Transformation = mat_C((260.0, -80.5 - p["retract"], 245.5), (1, 0, 0), (0, 0, -1), (0, 1, 0))
        doc.Update()

    frames = []
    fi = 0
    prev = None
    for kp in KP:
        if kp["trans"] > 0 and prev is not None:
            n = kp["trans"]
            cap_label = kp["label"] or prev["label"]
            cap_sub = kp["sub"] or prev["sub"]
            cap_kind = kp["kind"] if kp["label"] else prev["kind"]
            for j in range(1, n + 1):
                t = j / float(n)
                # smootherstep ease
                s = t * t * t * (t * (t * 6 - 15) + 10)
                p = {"dx": prev["dx"] + (kp["dx"] - prev["dx"]) * s, "ytip": prev["ytip"] + (kp["ytip"] - prev["ytip"]) * s,
                     "shifts": {k: prev["shifts"].get(k, 0.0) + (kp["shifts"].get(k, 0.0) - prev["shifts"].get(k, 0.0)) * s for k in set(prev["shifts"]) | set(kp["shifts"])},
                     "retract": prev["retract"] + (kp["retract"] - prev["retract"]) * s}
                apply(p)
                out = os.path.join(FRAMES_DIR, "raw_%05d.png" % fi)
                app.ActiveView.SaveAsBitmap(out, W, H)
                frames.append({"i": fi, "label": cap_label, "sub": cap_sub, "kind": cap_kind, "phase": "move", "key": kp["key"]})
                fi += 1
        if kp["hold"] > 0:
            apply(kp)
            out = os.path.join(FRAMES_DIR, "raw_%05d.png" % fi)
            app.ActiveView.SaveAsBitmap(out, W, H)
            for _ in range(kp["hold"]):
                frames.append({"i": fi, "label": kp["label"], "sub": kp["sub"], "kind": kp["kind"], "phase": "hold", "key": kp["key"]})
                fi += 1
        prev = kp
        if fi % 40 < kp["hold"] + kp["trans"]:
            print("rendered frames", fi, flush=True)
    json.dump({"width": W, "height": H, "fps": 24, "frames": frames}, open(META, "w", encoding="utf-8"), indent=1)
    doc.Close(True)
    print("SELECTOR_VIDEO_RENDER_DONE", len(frames), "frames")
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
