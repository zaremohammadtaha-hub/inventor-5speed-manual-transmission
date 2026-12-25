# -*- coding: utf-8 -*-
"""Main assembly builder (flat kinematic master) for S5M 5-speed transmission.
Phases: A place occurrences, B stationary/rotating constraints, C sync/selector, D gear relations & drive.
Run inside Inventor: TMT_PHASE='A'; exec(open(...).read(), globals())
"""
import os, sys, math, time, json, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
HERE = os.path.join(ROOT, "14_Automation", "Build_Scripts")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_params as P
import tmt_inv as T
T.init(app)
from inv_helpers import cast, mm
C = T.C
ASM_PATH = os.path.join(ROOT, "11_Main_Assembly", "5Speed_Manual_Transmission.iam")
PHASE = globals().get("TMT_PHASE", "A")
LOG = []
app.SilentOperation = True

A_CS = P.A_CS
IDY, IDZ = P.IDLER_Y, P.IDLER_Z


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)
    try:
        with open(os.path.join(ROOT, "work", "logs", "main_%s.log" % PHASE), "a", encoding="utf-8") as f:
            f.write(s + "\n")
    except Exception:
        pass


def fp(folder, name):
    return os.path.join(ROOT, folder, name)


# ------------------------------------------------------------------ mesh phase calculations
def local_phi(dy, dz):
    return math.degrees(math.atan2(-dy, dz)) % 360.0


def mesh_angles():
    phi_main = 90.0
    phi_cs = 270.0
    th_in = phi_main
    th_cs = (phi_cs + 180.0 / 42.0) % 360.0   # 274.285714 (frac 0.5 for z42)
    res = {"input": th_in, "cs": th_cs}

    def frac(theta, phi, z):
        return (((theta - phi) % 360.0) / (360.0 / z)) % 1.0

    def out_angle(z_cs, z_out):
        fc = frac(th_cs, phi_cs, z_cs)
        fo = (0.5 - fc) % 1.0
        return phi_main + fo * (360.0 / z_out)

    res["out_1"] = out_angle(21, 47)
    res["out_2"] = out_angle(30, 38)
    res["out_3"] = out_angle(37, 31)
    res["out_5"] = out_45_23 = out_angle(45, 23)
    # reverse chain
    phi_cs_to_id = local_phi(P.REV_RX, P.REV_RY)
    phi_id_to_cs = local_phi(-P.REV_RX, -P.REV_RY)
    fc = frac(th_cs, phi_cs_to_id, 20)
    fi = (0.5 - fc) % 1.0
    th_id = (phi_id_to_cs + fi * (360.0 / 18.0)) % 360.0
    phi_id_to_out = local_phi(-IDY, -IDZ)
    phi_out_to_id = local_phi(IDY, IDZ)
    fi2 = frac(th_id, phi_id_to_out, 18)
    fo = (0.5 - fi2) % 1.0
    th_outrev = (phi_out_to_id + fo * (360.0 / 45.0)) % 360.0
    res["idler"] = th_id
    res["rev_out"] = th_outrev
    res["rev_phi"] = dict(phi_cs_to_id=phi_cs_to_id, th_id=th_id, th_outrev=th_outrev, phi_out_to_id=phi_out_to_id)
    return res


PHI = mesh_angles()


# ------------------------------------------------------------------ placement matrices
def mat_R(origin_mm, angle_deg=0.0):
    """Rotational part placement: local Z -> global +X, local X -> global +Z, local Y -> global -Y, then Rz(angle)."""
    th = math.radians(angle_deg); c, s = math.cos(th), math.sin(th)
    m = app.TransientGeometry.CreateMatrix()
    m.SetCoordinateSystem(app.TransientGeometry.CreatePoint(mm(origin_mm[0]), mm(origin_mm[1]), mm(origin_mm[2])),
                          app.TransientGeometry.CreateVector(0, -s, c),
                          app.TransientGeometry.CreateVector(0, -c, -s),
                          app.TransientGeometry.CreateVector(1, 0, 0))
    return m


def mat_I(origin_mm):
    m = app.TransientGeometry.CreateMatrix()
    m.SetCoordinateSystem(app.TransientGeometry.CreatePoint(mm(origin_mm[0]), mm(origin_mm[1]), mm(origin_mm[2])),
                          app.TransientGeometry.CreateVector(1, 0, 0),
                          app.TransientGeometry.CreateVector(0, 1, 0),
                          app.TransientGeometry.CreateVector(0, 0, 1))
    return m


def mat_custom(origin_mm, xc, yc, zc):
    m = app.TransientGeometry.CreateMatrix()
    m.SetCoordinateSystem(app.TransientGeometry.CreatePoint(mm(origin_mm[0]), mm(origin_mm[1]), mm(origin_mm[2])),
                          app.TransientGeometry.CreateVector(*xc), app.TransientGeometry.CreateVector(*yc), app.TransientGeometry.CreateVector(*zc))
    return m


# name -> (path, kind, origin_mm, angle)
def occ_specs():
    S = {}
    def add(name, folder, fn, kind="I", origin=(0, 0, 0), angle=0.0):
        S[name] = dict(path=fp(folder, fn), kind=kind, origin=origin, angle=angle)
    # housing / stationary global-frame
    add("LOWER_CASING", "09_Housing", "S5M-171_Lower_Casing.ipt")
    add("UPPER_COVER", "09_Housing", "S5M-172_Upper_Cover.ipt")
    add("HOUSING_GASKET", "09_Housing", "S5M-176_Housing_Gasket.ipt")
    add("FRONT_RETAINER", "09_Housing", "S5M-173_Front_Bearing_Retainer.ipt")
    add("REAR_COVER", "09_Housing", "S5M-174_Rear_Bearing_Cover.ipt")
    add("INSPECTION_COVER", "09_Housing", "S5M-175_Inspection_Cover.ipt")
    add("LEVER_HOUSING", "07_Shift_Selector", "S5M-140_Shift_Lever_Housing.ipt")
    add("GATE_PLATE", "07_Shift_Selector", "S5M-141_Gate_Plate.ipt")
    add("SHIFT_LEVER", "07_Shift_Selector", "S5M-139_Shift_Lever.ipt")
    add("SELECTOR_FINGER", "07_Shift_Selector", "S5M-142_Selector_Finger.ipt")
    add("LOCKOUT_PLUNGER", "07_Shift_Selector", "S5M-146_Reverse_Lockout_Plunger.ipt", kind="C", origin=(260.0, -80.5, 245.5),  # Rev A.4 functional lockout at reverse gate (gate plate Y -51.3)
        angle=0.0)  # custom handled below
    add("PLUG_DRAIN", "08_Bearings_And_Fasteners", "S5M-415_Plug_M18x1.5.ipt", origin=(470.0, 60.0, -122.0))
    add("PLUG_LEVEL", "08_Bearings_And_Fasteners", "S5M-415_Plug_M18x1.5.ipt", kind="C", origin=(546.0, 78.0, -45.0))
    add("PLUG_FILL", "08_Bearings_And_Fasteners", "S5M-415_Plug_M18x1.5.ipt", kind="C", origin=(150.0, 70.0, 141.0))
    add("BREATHER", "08_Bearings_And_Fasteners", "S5M-416_Breather_M12x1.5.ipt", origin=(60.0, 60.0, 128.0))
    # rails & forks (global frame)
    add("RAIL_1_2", "07_Shift_Selector", "S5M-131_Rail_1_2.ipt")
    add("RAIL_3_4", "07_Shift_Selector", "S5M-133_Rail_3_4.ipt")
    add("RAIL_5", "07_Shift_Selector", "S5M-135_Rail_5.ipt")
    add("RAIL_R", "07_Shift_Selector", "S5M-137_Rail_Reverse.ipt")
    add("FORK_1_2", "07_Shift_Selector", "S5M-132_Fork_1_2.ipt")
    add("FORK_3_4", "07_Shift_Selector", "S5M-134_Fork_3_4.ipt")
    add("FORK_5", "07_Shift_Selector", "S5M-136_Fork_5.ipt")
    add("FORK_R", "07_Shift_Selector", "S5M-138_Fork_Reverse.ipt")
    # bearings / seals (R at local z=0 origin)
    add("BRG_IN_7207", "08_Bearings_And_Fasteners", "S5M-401_Bearing_7207.ipt", "R", (-8.5, 0, 0))
    add("BRG_CS_F", "08_Bearings_And_Fasteners", "S5M-402_Bearing_30207.ipt", "R", (-9.125, -A_CS, 0))
    add("BRG_CS_R", "08_Bearings_And_Fasteners", "S5M-402_Bearing_30207.ipt", "R", (495.875, -A_CS, 0))
    add("BRG_OUT_30208", "08_Bearings_And_Fasteners", "S5M-403_Bearing_30208.ipt", "R", (495.125, 0, 0))
    add("SEAL_IN", "08_Bearings_And_Fasteners", "S5M-407_Seal_35x52x7.ipt", "R", (-23.5, 0, 0))
    add("SEAL_OUT", "08_Bearings_And_Fasteners", "S5M-408_Seal_38x62x8.ipt", "R", (517.0, 0, 0))
    add("NEEDLE_PILOT", "08_Bearings_And_Fasteners", "S5M-404_Needle_K20x26x17.ipt", "R", (71.5, 0, 0))
    add("NEEDLE_3", "08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", "R", (143.0, 0, 0))
    add("NEEDLE_2", "08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", "R", (205.0, 0, 0))
    add("NEEDLE_1", "08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", "R", (297.5, 0, 0))
    add("NEEDLE_5", "08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", "R", (385.0, 0, 0))
    add("NEEDLE_IDLER", "08_Bearings_And_Fasteners", "S5M-405_Needle_K25x33x20.ipt", "R", (491.0, IDY, IDZ))
    # shafts & gears (R)
    add("INPUT_SHAFT", "01_Input_Shaft", "S5M-101_Input_Shaft.ipt", "R", (0, 0, 0), PHI["input"])
    add("COUNTERSHAFT", "02_Countershaft", "S5M-102_Countershaft_Cluster.ipt", "R", (0, -A_CS, 0), PHI["cs"])
    add("OUTPUT_SHAFT", "03_Output_Shaft", "S5M-103_Output_Shaft.ipt", "R", (0, 0, 0), 0.0)
    add("GEAR_3", "04_Gear_Sets", "S5M-111_Gear_3rd_Output.ipt", "R", (0, 0, 0), PHI["out_3"])
    add("GEAR_2", "04_Gear_Sets", "S5M-112_Gear_2nd_Output.ipt", "R", (0, 0, 0), PHI["out_2"])
    add("GEAR_1", "04_Gear_Sets", "S5M-113_Gear_1st_Output.ipt", "R", (0, 0, 0), PHI["out_1"])
    add("GEAR_5", "04_Gear_Sets", "S5M-114_Gear_5th_Output.ipt", "R", (0, 0, 0), PHI["out_5"])
    add("REV_OUT_GEAR", "04_Gear_Sets", "S5M-115_Gear_Reverse_Output.ipt", "R", (0, 0, 0), PHI["rev_out"])
    add("REV_IDLER", "06_Reverse_Mechanism", "S5M-121_Reverse_Idler.ipt", "R", (0, IDY, IDZ), PHI["idler"])
    add("REV_PIN", "06_Reverse_Mechanism", "S5M-122_Reverse_Idler_Shaft.ipt", "R", (0, IDY, IDZ), 0.0)
    add("REV_WASHER_F", "06_Reverse_Mechanism", "S5M-123_Idler_Thrust_Washer.ipt", "R", (522.3, IDY, IDZ), 0.0)  # Rev A.2: rear of neutral idler
    add("REV_WASHER_R", "06_Reverse_Mechanism", "S5M-123_Idler_Thrust_Washer.ipt", "R", (524.0, IDY, IDZ), 0.0)
    # synchronizers (R, centered parts placed at hub station / ring stations)
    for nm, st in (("HUB_34", 110.0), ("HUB_12", 260.0), ("HUB_5", 353.0)):
        add(nm, "05_Synchronizers", "S5M-161_Sync_Hub.ipt", "R", (st, 0, 0), 0.0)
    for nm, st in (("SLEEVE_34", 110.0), ("SLEEVE_12", 260.0), ("SLEEVE_5", 353.0)):
        add(nm, "05_Synchronizers", "S5M-162_Sync_Sleeve.ipt", "R", (st, 0, 0), 0.0)
    for nm, st in (("RING_34F", 96.5), ("RING_34R", 123.5), ("RING_12F", 246.5), ("RING_12R", 273.5), ("RING_5F", 339.5), ("RING_5R", 366.5)):
        add(nm, "05_Synchronizers", "S5M-163_Blocking_Ring.ipt", "R", (st, 0, 0), 0.0)
    add("OUTPUT_FLANGE", "09_Housing", "S5M-177_Output_Flange.ipt", "R", (563.0, 0, 0), 0.0)
    return S


def occ_map(ac):
    d = {}
    for i in range(1, ac.Occurrences.Count + 1):
        o = ac.Occurrences.Item(i)
        try:
            d[o.Name] = o
        except Exception:
            pass
    return d


def con_map(ac):
    d = {}
    for i in range(1, ac.Constraints.Count + 1):
        try:
            c = ac.Constraints.Item(i); d[c.Name] = c
        except Exception:
            pass
    return d


def pdef(occ):
    return cast(occ.Definition, "PartComponentDefinition")


def wp(occ, idx):
    return occ.CreateGeometryProxy(pdef(occ).WorkPlanes.Item(idx))


def wax(occ, idx):
    return occ.CreateGeometryProxy(pdef(occ).WorkAxes.Item(idx))


def save(asm):
    asm.Update2(True)
    try:
        fn = asm.FullFileName
    except Exception:
        fn = ""
    if not fn:
        asm.SaveAs(ASM_PATH, False)
    else:
        asm.Save()
    log("SAVED", ASM_PATH, "constraints", asm.ComponentDefinition.Constraints.Count, "occ", asm.ComponentDefinition.Occurrences.Count)


# ------------------------------------------------------------------ PHASE A: place occurrences
def phase_a():
    T.close_all(app)
    asm = T.new_asm(app)
    ac = asm.ComponentDefinition
    S = occ_specs()
    mats = {}
    for name, sp in S.items():
        k = sp["kind"]
        if k == "R":
            m = mat_R(sp["origin"], sp["angle"])
        elif k == "C":
            if name == "LOCKOUT_PLUNGER":
                m = mat_custom(sp["origin"], (1, 0, 0), (0, 0, -1), (0, 1, 0))
            elif name == "PLUG_LEVEL":
                m = mat_custom(sp["origin"], (0, 0, 1), (0, 1, 0), (-1, 0, 0))
            elif name == "PLUG_FILL":
                m = mat_custom(sp["origin"], (1, 0, 0), (0, -1, 0), (0, 0, -1))
            else:
                m = mat_I(sp["origin"])
        else:
            m = mat_I(sp["origin"])
        mats[name] = m
        occ = ac.Occurrences.Add(sp["path"], m)
        try:
            occ.Name = name
        except Exception as e:
            log("rename warn", name, str(e)[:60])
        log("  +", name, "->", occ.Name)
    occ_map(ac)["LOWER_CASING"].Grounded = True
    save(asm)
    log("PHASE_A_DONE", len(S), "phases", PHI)
    asm.Close(True)


try:
    if PHASE == "A":
        phase_a()
    else:
        import tmt_main_build_bc as BC
        BC.run(app, PHASE, globals())
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False
