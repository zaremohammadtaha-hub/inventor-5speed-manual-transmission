# -*- coding: utf-8 -*-
"""Kinematic test of all operating states on the native main assembly.
Run inside Inventor: TMT_STATES=['Neutral','1st'] ; exec(open(...).read(), globals())
Measures actual occurrence rotations while driving the input Angle constraint and records ratios.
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
STATES = globals().get("TMT_STATES", ["Neutral", "1st", "2nd", "3rd", "4th", "5th", "Reverse"])
OUT_JSON = os.path.join(ROOT, "13_Simulation", "kinematic_test_results.json")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
app.SilentOperation = True

if os.path.isfile(OUT_JSON):
    RESULTS = json.load(open(OUT_JSON))
else:
    RESULTS = {"assembly": ASM_PATH, "states": {}}

ANGLE_OCCS = ["INPUT_SHAFT", "COUNTERSHAFT", "GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5", "REV_IDLER", "REV_OUT_GEAR",
              "OUTPUT_SHAFT", "HUB_34", "HUB_12", "HUB_5", "SLEEVE_34", "SLEEVE_12", "SLEEVE_5", "OUTPUT_FLANGE"]
TH_GEAR = {"1st": ("GEAR_1", 1.0 / P.RATIOS["1st"]), "2nd": ("GEAR_2", 1.0 / P.RATIOS["2nd"]),
           "3rd": ("GEAR_3", 1.0 / P.RATIOS["3rd"]), "5th": ("GEAR_5", 1.0 / P.RATIOS["5th"])}


def jlog(*a):
    print(*a)
    try:
        with open(os.path.join(ROOT, "work", "logs", "sim.log"), "a", encoding="utf-8") as f:
            f.write(" ".join(str(x) for x in a) + "\n")
    except Exception:
        pass


def wrap180(a):
    return (a + 180.0) % 360.0 - 180.0


class Asm:
    def __init__(self):
        T.close_all(app)
        self.asm = cast(app.Documents.Open(ASM_PATH, True), "AssemblyDocument")
        self.ac = self.asm.ComponentDefinition

    def occ(self, name):
        for i in range(1, self.ac.Occurrences.Count + 1):
            o = self.ac.Occurrences.Item(i)
            try:
                if o.Name == name:
                    return o
            except Exception:
                pass
        raise KeyError(name)

    def cons(self):
        return {self.ac.Constraints.Item(i).Name: self.ac.Constraints.Item(i) for i in range(1, self.ac.Constraints.Count + 1)}

    def c(self, name):
        return self.cons()[name]

    def up(self):
        return self.ac.Parameters.UserParameters

    def update(self):
        self.asm.Update()

    def rotx(self, name):
        tr = self.occ(name).Transformation; org, x, y, z = tr.GetCoordinateSystem()
        return math.degrees(math.atan2(-x.Y, x.Z))

    def origin(self, name):
        o = self.occ(name).Transformation.Translation
        return (o.X * 10.0, o.Y * 10.0, o.Z * 10.0)

    def drive(self, deg):
        c = self.c("DRIVE_INPUT_ANGLE")
        c.Angle.Expression = "%.4f deg" % deg
        self.update()

    def suppress(self, names, flag):
        C = self.cons()
        for n in names:
            if n in C:
                C[n].Suppressed = flag
        self.update()

    def param(self, name, expr):
        self.up().Item(name).Expression = expr

    def health(self):
        bad = []
        for n, c in self.cons().items():
            try:
                h = int(c.HealthStatus)
            except Exception:
                h = -1
            try:
                sup = bool(c.Suppressed)
            except Exception:
                sup = False
            if h != 11778 and not (sup and h == 11784):
                bad.append((n, h, sup))
        return bad

    def angles(self):
        want = set(ANGLE_OCCS); out = {}
        for i in range(1, self.ac.Occurrences.Count + 1):
            o = self.ac.Occurrences.Item(i)
            try:
                nm = o.Name
            except Exception:
                continue
            if nm in want:
                tr = o.Transformation; org, x, y, z = tr.GetCoordinateSystem()
                out[nm] = math.degrees(math.atan2(-x.Y, x.Z))
        return out


LOCKS = ["LOCK_1", "LOCK_2", "LOCK_3", "LOCK_4", "LOCK_5"]
REVS = ["GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT"]


def neutral_cmd(a):
    a.suppress(LOCKS + REVS, True)
    a.drive(270.0)
    for nm, ex in (("S12_Travel", "0 mm"), ("S34_Travel", "0 mm"), ("S5_Travel", "0 mm"), ("X_Idler", "0 mm"),
                   ("Rail_12_Pos", "0 mm"), ("Rail_34_Pos", "0 mm"), ("Rail_5_Pos", "0 mm"), ("Rail_R_Pos", "0 mm")):
        a.param(nm, ex)
    a.update()


def test_state(a, state, drive_revs=1.0, steps_per_rev=3):
    rec = {"state": state, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}
    t0 = time.time()
    neutral_cmd(a)
    base = a.angles()
    rec["base_angles_deg"] = {k: round(v, 4) for k, v in base.items()}
    if state == "Neutral":
        a.drive(270.0)
        poses = []
        for k in range(1, int(drive_revs * steps_per_rev) + 1):
            deg = 270.0 - 360.0 * drive_revs * k / (drive_revs * steps_per_rev)
            a.drive(deg)
            poses.append((deg, a.angles()))
        rec["poses"] = len(poses)
        # unwrap cumulative
        prev = base; cum = {n: 0.0 for n in ANGLE_OCCS}
        for deg, cur in poses:
            for n in ANGLE_OCCS:
                cum[n] += wrap180(cur[n] - prev[n])
            prev = cur
        rec["delta_deg"] = {n: round(cum[n], 4) for n in ANGLE_OCCS}
        rec["input_delta_deg"] = round(cum["INPUT_SHAFT"], 4)
        rec["output_delta_deg"] = round(cum["OUTPUT_SHAFT"], 4)
        rec["ratio_measured"] = None
        rec["ratio_theoretical"] = None
        cs_expected = -abs(cum["INPUT_SHAFT"]) * 26.0 / 42.0
        rec["verdict"] = "PASS" if (abs(cum["OUTPUT_SHAFT"]) < 0.05 and abs(cum["COUNTERSHAFT"] - cs_expected) < 1.0
                                    and abs(cum["INPUT_SHAFT"] - 360.0 * drive_revs) < 1.0) else "FAIL"
        rec["elapsed_s"] = round(time.time() - t0, 1)
        rec["health_final"] = a.health()[:8]
        return rec

    # ---- choose drive alignment angle so dog slots align with sleeve lugs before engaging
    theta_out = base["OUTPUT_SHAFT"]
    if state in TH_GEAR:
        gname, rg = TH_GEAR[state]
        theta0 = base[gname]
        # target: theta_g + rg*din = theta_out (mod 15)
        m = round(((theta_out - theta0) / 15.0) % (360.0 / 15.0)) if False else None
        # find integer m minimizing |din|
        best = None
        for k in range(-20, 21):
            din = ((theta_out + 15.0 * k) - theta0) / rg
            if best is None or abs(din) < abs(best[1]):
                best = (k, din)
        din = best[1]
        drive_align = 270.0 - din
    elif state == "4th":
        # input dog slots need theta_in = theta_out (mod 15); theta_in = 90 + din
        best = None
        for k in range(-20, 21):
            din = (theta_out + 15.0 * k) - base["INPUT_SHAFT"]
            if best is None or abs(din) < abs(best[1]):
                best = (k, din)
        drive_align = 270.0 - best[1]
    else:
        drive_align = 270.0
    a.drive(drive_align)
    rec["drive_align_constraint_deg"] = round(drive_align, 4)
    rec["angles_at_align"] = {k: round(v, 3) for k, v in a.angles().items()}

    # ---- engage selector (rails + sleeves + reverse idler)
    engage_params = {
        "1st": {"S12_Travel": "8.8 mm", "Rail_12_Pos": "8.8 mm"},
        "2nd": {"S12_Travel": "-8.8 mm", "Rail_12_Pos": "-8.8 mm"},
        "3rd": {"S34_Travel": "8.8 mm", "Rail_34_Pos": "8.8 mm"},
        "4th": {"S34_Travel": "-8.8 mm", "Rail_34_Pos": "-8.8 mm"},
        "5th": {"S5_Travel": "8.8 mm", "Rail_5_Pos": "8.8 mm"},
        "Reverse": {"X_Idler": "-49 mm", "Rail_R_Pos": "-49 mm"},
    }[state]
    for nm, ex in engage_params.items():
        a.param(nm, ex)
    a.update()
    rec["sleeve_positions_mm"] = {
        "SLEEVE_12_X": round(a.origin("SLEEVE_12")[0], 3), "SLEEVE_34_X": round(a.origin("SLEEVE_34")[0], 3),
        "SLEEVE_5_X": round(a.origin("SLEEVE_5")[0], 3), "REV_IDLER_X": round(a.origin("REV_IDLER")[0], 3),
        "RAIL_12_X": round(a.origin("RAIL_1_2")[0], 3), "RAIL_34_X": round(a.origin("RAIL_3_4")[0], 3),
        "RAIL_5_X": round(a.origin("RAIL_5")[0], 3), "RAIL_R_X": round(a.origin("RAIL_R")[0], 3),
    }
    pre_lock = a.angles()
    # ---- activate coupling
    lock_name = {"1st": "LOCK_1", "2nd": "LOCK_2", "3rd": "LOCK_3", "4th": "LOCK_4", "5th": "LOCK_5"}.get(state)
    if lock_name:
        a.suppress([lock_name], False)
    if state == "Reverse":
        a.suppress(REVS, False)
    post_lock = a.angles()
    rec["engagement_jump_deg"] = {k: round(wrap180(post_lock[k] - pre_lock[k]), 4) for k in ANGLE_OCCS}
    rec["health_engaged"] = a.health()[:10]

    # ---- drive input through drive_revs revolutions (constraint angle decreases -> input +360*revs)
    base_drive = drive_align
    nsteps = int(drive_revs * steps_per_rev)
    prev = post_lock; cum = {n: 0.0 for n in ANGLE_OCCS}
    pose_log = []
    for k in range(1, nsteps + 1):
        deg = base_drive - 360.0 * drive_revs * k / nsteps
        a.drive(deg)
        cur = a.angles()
        d = {}
        for n in ANGLE_OCCS:
            dd = wrap180(cur[n] - prev[n]); cum[n] += dd; d[n] = dd
        pose_log.append({"step": k, "constraint_deg": round(deg, 3), "d_INPUT": round(d["INPUT_SHAFT"], 3),
                         "d_COUNTERSHAFT": round(d["COUNTERSHAFT"], 3), "d_OUTPUT": round(d["OUTPUT_SHAFT"], 3),
                         "d_GEAR1": round(d["GEAR_1"], 3), "d_REVIDLER": round(d["REV_IDLER"], 3)})
        prev = cur
    rec["drive_poses"] = pose_log
    rec["input_delta_deg"] = round(cum["INPUT_SHAFT"], 4)
    rec["output_delta_deg"] = round(cum["OUTPUT_SHAFT"], 4)
    rec["countershaft_delta_deg"] = round(cum["COUNTERSHAFT"], 4)
    rec["gear_deltas_deg"] = {k: round(cum[k], 4) for k in ("GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5", "REV_IDLER", "REV_OUT_GEAR")}
    rec["hub_deltas_deg"] = {k: round(cum[k], 4) for k in ("HUB_12", "HUB_34", "HUB_5", "SLEEVE_12", "SLEEVE_34", "SLEEVE_5", "OUTPUT_FLANGE")}
    if abs(cum["OUTPUT_SHAFT"]) > 1e-6:
        i_meas = cum["INPUT_SHAFT"] / cum["OUTPUT_SHAFT"]
    else:
        i_meas = None
    rec["ratio_measured"] = None if i_meas is None else round(i_meas, 5)
    rec["ratio_theoretical"] = round(P.RATIOS[state], 5)
    if i_meas is not None:
        rec["ratio_error_pct"] = round((i_meas - P.RATIOS[state]) / abs(P.RATIOS[state]) * 100.0, 4)
    # free gear speed check vs input
    rec["free_gear_speed_ratio_vs_input"] = {k: round(cum[k] / cum["INPUT_SHAFT"], 5) for k in ("GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5")}
    rec["expected_free_gear_ratio_vs_input"] = {"GEAR_1": round(1 / P.RATIOS["1st"], 5), "GEAR_2": round(1 / P.RATIOS["2nd"], 5),
                                                "GEAR_3": round(1 / P.RATIOS["3rd"], 5), "GEAR_5": round(1 / P.RATIOS["5th"], 5)}
    # verdict
    ok = True
    if rec["ratio_measured"] is None or abs(rec["ratio_measured"] - P.RATIOS[state]) / abs(P.RATIOS[state]) > 0.005:
        ok = False
    if state == "Reverse":
        ok = ok and rec["output_delta_deg"] < 0 and rec["input_delta_deg"] > 0
    else:
        ok = ok and rec["output_delta_deg"] > 0
    # all hubs and sleeves rotate with output shaft
    for k in ("HUB_12", "HUB_34", "HUB_5", "SLEEVE_12", "SLEEVE_34", "SLEEVE_5", "OUTPUT_FLANGE"):
        if abs(cum[k] - cum["OUTPUT_SHAFT"]) > 0.05:
            ok = False
    # free gear speed check
    for k, v in rec["free_gear_speed_ratio_vs_input"].items():
        if abs(v - rec["expected_free_gear_ratio_vs_input"][k]) > 0.002:
            ok = False
    rec["verdict"] = "PASS" if ok else "FAIL"
    rec["elapsed_s"] = round(time.time() - t0, 1)
    rec["health_final"] = a.health()[:10]
    return rec


try:
    a = Asm()
    jlog("opened main assembly, occ", a.ac.Occurrences.Count, "constraints", a.ac.Constraints.Count)
    for st in STATES:
        jlog("=== STATE", st)
        try:
            rec = test_state(a, st)
            RESULTS["states"][st] = rec
            jlog("   measured ratio", rec.get("ratio_measured"), "theoretical", rec.get("ratio_theoretical"),
                 "output delta", rec.get("output_delta_deg"), "verdict", rec.get("verdict"),
                 "health_final", rec.get("health_final"), "health_engaged", rec.get("health_engaged"), "elapsed", rec.get("elapsed_s"))
        except Exception:
            jlog("STATE", st, "EXCEPTION")
            traceback.print_exc()
            RESULTS["states"][st] = {"state": st, "verdict": "ERROR", "traceback": traceback.format_exc()}
        json.dump(RESULTS, open(OUT_JSON, "w"), indent=1)
        # reset to neutral after each state
        try:
            neutral_cmd(a)
            # reset output group to nominal orientations so next state starts from saved neutral pose
            REF = json.load(open(os.path.join(ROOT, "work", "assembly_nominal.json"), encoding="utf-8"))
            tg = app.TransientGeometry
            import tmt_inv as TT
            for nm in ("OUTPUT_SHAFT",):
                o = a.occ(nm); r = REF[nm]
                m = tg.CreateMatrix(); m.SetCoordinateSystem(tg.CreatePoint(TT.mm(r["origin"][0]), TT.mm(r["origin"][1]), TT.mm(r["origin"][2])),
                                                             tg.CreateVector(*r["lx"]), tg.CreateVector(*r["ly"]), tg.CreateVector(*r["lz"]))
                o.Transformation = m
            a.update()
            jlog("   reset -> out angle", round(a.rotx("OUTPUT_SHAFT"), 3), "input", round(a.rotx("INPUT_SHAFT"), 3))
        except Exception:
            traceback.print_exc()
    neutral_cmd(a)
    # canonical reset of rotating occurrences to nominal neutral transforms, then save
    try:
        REF = json.load(open(os.path.join(ROOT, "work", "assembly_nominal.json"), encoding="utf-8"))
        tg = app.TransientGeometry
        import tmt_inv as TT
        om = {a.ac.Occurrences.Item(i).Name: a.ac.Occurrences.Item(i) for i in range(1, a.ac.Occurrences.Count + 1)}
        for nm in ("INPUT_SHAFT", "COUNTERSHAFT", "OUTPUT_SHAFT", "GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5", "REV_IDLER",
                   "REV_OUT_GEAR", "OUTPUT_FLANGE", "HUB_34", "HUB_12", "HUB_5", "SLEEVE_34", "SLEEVE_12", "SLEEVE_5",
                   "RING_34F", "RING_34R", "RING_12F", "RING_12R", "RING_5F", "RING_5R"):
            r = REF[nm]
            m = tg.CreateMatrix()
            m.SetCoordinateSystem(tg.CreatePoint(TT.mm(r["origin"][0]), TT.mm(r["origin"][1]), TT.mm(r["origin"][2])),
                                 tg.CreateVector(*r["lx"]), tg.CreateVector(*r["ly"]), tg.CreateVector(*r["lz"]))
            om[nm].Transformation = m
        a.update()
        jlog("canonical reset: input", round(a.rotx("INPUT_SHAFT"), 3), "cs", round(a.rotx("COUNTERSHAFT"), 3),
             "out", round(a.rotx("OUTPUT_SHAFT"), 3), "health", a.health()[:4])
    except Exception:
        traceback.print_exc()
    a.asm.Update2(True)
    a.asm.Save()
    a.asm.Close(True)
    jlog("SIM_DONE", list(RESULTS["states"].keys()))
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False
