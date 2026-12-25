# -*- coding: utf-8 -*-
"""Build the 10 module subassemblies (component breakdown, exact nominal placements) into 10_Subassemblies."""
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
from inv_helpers import cast, mm
app.SilentOperation = True
A = P.A_CS; IDY, IDZ = P.IDLER_Y, P.IDLER_Z
SUB = os.path.join(ROOT, "10_Subassemblies"); os.makedirs(SUB, exist_ok=True)
ONLY = globals().get("TMT_SUBS", None)


def fp(folder, name):
    return os.path.join(ROOT, folder, name)


def mat_R(origin, angle=0.0):
    th = math.radians(angle); c, s = math.cos(th), math.sin(th)
    m = app.TransientGeometry.CreateMatrix()
    m.SetCoordinateSystem(app.TransientGeometry.CreatePoint(mm(origin[0]), mm(origin[1]), mm(origin[2])),
                          app.TransientGeometry.CreateVector(0, -s, c), app.TransientGeometry.CreateVector(0, -c, -s),
                          app.TransientGeometry.CreateVector(1, 0, 0))
    return m


def mat_I(origin=(0, 0, 0)):
    m = app.TransientGeometry.CreateMatrix()
    m.SetCoordinateSystem(app.TransientGeometry.CreatePoint(mm(origin[0]), mm(origin[1]), mm(origin[2])),
                          app.TransientGeometry.CreateVector(1, 0, 0), app.TransientGeometry.CreateVector(0, 1, 0),
                          app.TransientGeometry.CreateVector(0, 0, 1))
    return m


def mat_C(origin, xc, yc, zc):
    m = app.TransientGeometry.CreateMatrix()
    m.SetCoordinateSystem(app.TransientGeometry.CreatePoint(mm(origin[0]), mm(origin[1]), mm(origin[2])),
                          app.TransientGeometry.CreateVector(*xc), app.TransientGeometry.CreateVector(*yc), app.TransientGeometry.CreateVector(*zc))
    return m


def R(origin, angle=0.0):
    return ("R", origin, angle)


def I(origin=(0, 0, 0)):
    return ("I", origin, 0.0)


def C(origin, xc, yc, zc):
    return ("C", origin, (xc, yc, zc))


def build(name, partno, title, items, ground_first=True):
    path = os.path.join(SUB, name)
    T.close_if_open(app, path)
    asm = T.new_asm(app); ac = asm.ComponentDefinition
    for i, (folder, fn, pl, oname) in enumerate(items):
        k = pl[0]
        if k == "R": m = mat_R(pl[1], pl[2])
        elif k == "C": m = mat_C(pl[1], *pl[2])
        else: m = mat_I(pl[1])
        o = ac.Occurrences.Add(fp(folder, fn), m)
        try: o.Name = oname
        except Exception:
            pass
        if i == 0 and ground_first:
            o.Grounded = True
    try:
        asm.PropertySets.Item("Inventor Summary Information").Item("Title").Value = title
        asm.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = partno
        asm.PropertySets.Item("Design Tracking Properties").Item("Description").Value = title + " (module breakdown subassembly; nominal placements; kinematic master = 11_Main_Assembly/5Speed_Manual_Transmission.iam)"
    except Exception:
        pass
    asm.Update2(True); asm.SaveAs(path, False)
    print("SAVED", name, "occ", ac.Occurrences.Count)
    asm.Close(True)


SYNC_ITEMS_BASE = None


def sync_items(prefix=""):
    items = []
    items.append(("05_Synchronizers", "S5M-161_Sync_Hub.ipt", R((0, 0, 0), 0.0), "Sync_Hub"))
    items.append(("05_Synchronizers", "S5M-162_Sync_Sleeve.ipt", R((0, 0, 0), 0.0), "Sync_Sleeve"))
    items.append(("05_Synchronizers", "S5M-163_Blocking_Ring.ipt", R((-13.5, 0, 0), 0.0), "Blocking_Ring_Front"))
    items.append(("05_Synchronizers", "S5M-163_Blocking_Ring.ipt", R((13.5, 0, 0), 0.0), "Blocking_Ring_Rear"))
    for k, ang in enumerate((7.5, 127.5, 247.5)):
        items.append(("05_Synchronizers", "S5M-164_Sync_Strut.ipt", R((0, 0, 0), ang), "Sync_Strut_%d" % (k + 1)))
    items.append(("05_Synchronizers", "S5M-165_Sync_Spring.ipt", R((-13.5, 0, 0), 0.0), "Sync_Spring_Front"))
    items.append(("05_Synchronizers", "S5M-165_Sync_Spring.ipt", R((13.5, 0, 0), 0.0), "Sync_Spring_Rear"))
    return items


def main():
    if ONLY is None or "301" in ONLY:
        build("S5M-301_Input_Shaft_Assembly.iam", "S5M-301", "Input Shaft Assembly", [
            ("01_Input_Shaft", "S5M-101_Input_Shaft.ipt", R((0, 0, 0), 90.0), "Input_Shaft"),
            ("08_Bearings_And_Fasteners", "S5M-401_Bearing_7207.ipt", R((-8.5, 0, 0), 0.0), "Bearing_7207"),
            ("08_Bearings_And_Fasteners", "S5M-407_Seal_35x52x7.ipt", R((-23.5, 0, 0), 0.0), "Seal_35x52x7"),
        ])
    if ONLY is None or "302" in ONLY:
        build("S5M-302_Countershaft_Assembly.iam", "S5M-302", "Countershaft Assembly", [
            ("02_Countershaft", "S5M-102_Countershaft_Cluster.ipt", R((0, -A, 0), 274.2857), "Countershaft_Cluster"),
            ("08_Bearings_And_Fasteners", "S5M-402_Bearing_30207.ipt", R((-9.125, -A, 0), 0.0), "Bearing_30207_Front"),
            ("08_Bearings_And_Fasteners", "S5M-402_Bearing_30207.ipt", R((495.875, -A, 0), 0.0), "Bearing_30207_Rear"),
        ])
    if ONLY is None or "303" in ONLY:
        items = [
            ("03_Output_Shaft", "S5M-103_Output_Shaft.ipt", R((0, 0, 0), 0.0), "Output_Shaft"),
            ("04_Gear_Sets", "S5M-111_Gear_3rd_Output.ipt", R((0, 0, 0), 90.691), "Gear_3rd"),
            ("04_Gear_Sets", "S5M-112_Gear_2nd_Output.ipt", R((0, 0, 0), 91.353), "Gear_2nd"),
            ("04_Gear_Sets", "S5M-113_Gear_1st_Output.ipt", R((0, 0, 0), 91.915), "Gear_1st"),
            ("04_Gear_Sets", "S5M-114_Gear_5th_Output.ipt", R((0, 0, 0), 105.093), "Gear_5th"),
            ("04_Gear_Sets", "S5M-115_Gear_Reverse_Output.ipt", R((0, 0, 0), 60.537), "Gear_Reverse_Output"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((143.0, 0, 0), 0.0), "Needle_3rd"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((205.0, 0, 0), 0.0), "Needle_2nd"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((297.5, 0, 0), 0.0), "Needle_1st"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((385.0, 0, 0), 0.0), "Needle_5th"),
            ("08_Bearings_And_Fasteners", "S5M-403_Bearing_30208.ipt", R((495.125, 0, 0), 0.0), "Bearing_30208"),
            ("08_Bearings_And_Fasteners", "S5M-408_Seal_38x62x8.ipt", R((517.0, 0, 0), 0.0), "Seal_38x62x8"),
            ("09_Housing", "S5M-177_Output_Flange.ipt", R((563.0, 0, 0), 0.0), "Output_Flange"),
        ]
        for st, tag in ((110.0, "3_4"), (260.0, "1_2"), (353.0, "5")):
            items.append(("05_Synchronizers", "S5M-161_Sync_Hub.ipt", R((st, 0, 0), 0.0), "Hub_" + tag))
            items.append(("05_Synchronizers", "S5M-162_Sync_Sleeve.ipt", R((st, 0, 0), 0.0), "Sleeve_" + tag))
            items.append(("05_Synchronizers", "S5M-163_Blocking_Ring.ipt", R((st - 13.5, 0, 0), 0.0), "Ring_%s_F" % tag))
            items.append(("05_Synchronizers", "S5M-163_Blocking_Ring.ipt", R((st + 13.5, 0, 0), 0.0), "Ring_%s_R" % tag))
            items.append(("05_Synchronizers", "S5M-165_Sync_Spring.ipt", R((st - 13.5, 0, 0), 0.0), "Spring_%s_F" % tag))
            items.append(("05_Synchronizers", "S5M-165_Sync_Spring.ipt", R((st + 13.5, 0, 0), 0.0), "Spring_%s_R" % tag))
            for k, ang in enumerate((7.5, 127.5, 247.5)):
                items.append(("05_Synchronizers", "S5M-164_Sync_Strut.ipt", R((st, 0, 0), ang), "Strut_%s_%d" % (tag, k + 1)))
        build("S5M-303_Output_Shaft_Assembly.iam", "S5M-303", "Output Shaft Assembly", items)
    if ONLY is None or "304" in ONLY:
        build("S5M-304_Sync_1_2.iam", "S5M-304", "1st/2nd Synchronizer Assembly", sync_items())
    if ONLY is None or "305" in ONLY:
        build("S5M-305_Sync_3_4.iam", "S5M-305", "3rd/4th Synchronizer Assembly", sync_items())
    if ONLY is None or "306" in ONLY:
        build("S5M-306_Sync_5.iam", "S5M-306", "5th Synchronizer Assembly", sync_items())
    if ONLY is None or "307" in ONLY:
        build("S5M-307_Reverse_Idler_Assembly.iam", "S5M-307", "Reverse Idler Assembly", [
            ("06_Reverse_Mechanism", "S5M-122_Reverse_Idler_Shaft.ipt", R((0, IDY, IDZ), 0.0), "Reverse_Idler_Pin"),
            ("06_Reverse_Mechanism", "S5M-121_Reverse_Idler.ipt", R((0, IDY, IDZ), 162.875), "Reverse_Idler_Gear"),
            ("08_Bearings_And_Fasteners", "S5M-405_Needle_K25x33x20.ipt", R((491.0, IDY, IDZ), 0.0), "Needle_K25x33x20"),
            ("06_Reverse_Mechanism", "S5M-123_Idler_Thrust_Washer.ipt", R((522.3, IDY, IDZ), 0.0), "Thrust_Washer_Front"),
            ("06_Reverse_Mechanism", "S5M-123_Idler_Thrust_Washer.ipt", R((524.0, IDY, IDZ), 0.0), "Thrust_Washer_Rear"),
        ])
    if ONLY is None or "308" in ONLY:
        items = [
            ("07_Shift_Selector", "S5M-131_Rail_1_2.ipt", I(), "Rail_1_2"),
            ("07_Shift_Selector", "S5M-133_Rail_3_4.ipt", I(), "Rail_3_4"),
            ("07_Shift_Selector", "S5M-135_Rail_5.ipt", I(), "Rail_5"),
            ("07_Shift_Selector", "S5M-137_Rail_Reverse.ipt", I(), "Rail_Reverse"),
            ("07_Shift_Selector", "S5M-132_Fork_1_2.ipt", I(), "Fork_1_2"),
            ("07_Shift_Selector", "S5M-134_Fork_3_4.ipt", I(), "Fork_3_4"),
            ("07_Shift_Selector", "S5M-136_Fork_5.ipt", I(), "Fork_5"),
            ("07_Shift_Selector", "S5M-138_Fork_Reverse.ipt", I(), "Fork_Reverse"),
            ("07_Shift_Selector", "S5M-139_Shift_Lever.ipt", I(), "Shift_Lever"),
            ("07_Shift_Selector", "S5M-140_Shift_Lever_Housing.ipt", I(), "Shift_Lever_Housing"),
            ("07_Shift_Selector", "S5M-141_Gate_Plate.ipt", I(), "Gate_Plate"),
            ("07_Shift_Selector", "S5M-142_Selector_Finger.ipt", I(), "Selector_Finger"),
            ("07_Shift_Selector", "S5M-146_Reverse_Lockout_Plunger.ipt", C((260.0, -80.5, 245.5), (1, 0, 0), (0, 0, -1), (0, 1, 0)), "Reverse_Lockout_Plunger"),
        ]
        for yi, y in enumerate((-45.0, -15.0, 15.0, 45.0)):
            for xi, x in enumerate(((170.0, 330.0) if y == 15.0 else (170.0, 350.0))):
                # Rev A.3: detent ball envelope (D8 x 7.2 cylinder) laid along Y inside the R4 cylindrical rail notch, centred at notch axis height z=108.8
                items.append(("07_Shift_Selector", "S5M-143_Detent_Ball.ipt", C((x, y - 3.6, 108.8), (1, 0, 0), (0, 0, -1), (0, 1, 0)), "Detent_Ball_%d_%d" % (yi + 1, xi + 1)))
                items.append(("07_Shift_Selector", "S5M-144_Detent_Spring.ipt", I((x, y, 112.8)), "Detent_Spring_%d_%d" % (yi + 1, xi + 1)))
        for k, (y, z) in enumerate(((-30.0, 88.0), (0.0, 88.0), (30.0, 88.0))):
            items.append(("07_Shift_Selector", "S5M-145_Interlock_Pin.ipt", C((260.0, y, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), "Interlock_Pin_%d" % (k + 1)))
        for k, y in enumerate((-45.0, -15.0, 15.0, 45.0)):
            items.append(("09_Housing", "S5M-178_Fork_Rail_Plug.ipt", C((540.0, y, 100.0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), "Rail_Plug_%d" % (k + 1)))
        build("S5M-308_Shift_Selector_Assembly.iam", "S5M-308", "Shift Selector Assembly", items)
    if ONLY is None or "309" in ONLY:
        items = [
            ("08_Bearings_And_Fasteners", "S5M-401_Bearing_7207.ipt", R((-8.5, 0, 0), 0.0), "Bearing_7207"),
            ("08_Bearings_And_Fasteners", "S5M-402_Bearing_30207.ipt", R((-9.125, -A, 0), 0.0), "Bearing_30207_CS_Front"),
            ("08_Bearings_And_Fasteners", "S5M-402_Bearing_30207.ipt", R((495.875, -A, 0), 0.0), "Bearing_30207_CS_Rear"),
            ("08_Bearings_And_Fasteners", "S5M-403_Bearing_30208.ipt", R((495.125, 0, 0), 0.0), "Bearing_30208"),
            ("08_Bearings_And_Fasteners", "S5M-404_Needle_K20x26x17.ipt", R((71.5, 0, 0), 0.0), "Needle_Pilot_K20"),
            ("08_Bearings_And_Fasteners", "S5M-405_Needle_K25x33x20.ipt", R((491.0, IDY, IDZ), 0.0), "Needle_Idler_K25"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((143.0, 0, 0), 0.0), "Needle_3rd"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((205.0, 0, 0), 0.0), "Needle_2nd"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((297.5, 0, 0), 0.0), "Needle_1st"),
            ("08_Bearings_And_Fasteners", "S5M-406_Needle_K40x48x20.ipt", R((385.0, 0, 0), 0.0), "Needle_5th"),
            ("08_Bearings_And_Fasteners", "S5M-407_Seal_35x52x7.ipt", R((-23.5, 0, 0), 0.0), "Seal_Input"),
            ("08_Bearings_And_Fasteners", "S5M-408_Seal_38x62x8.ipt", R((517.0, 0, 0), 0.0), "Seal_Output"),
            ("09_Housing", "S5M-173_Front_Bearing_Retainer.ipt", I(), "Front_Bearing_Retainer"),
            ("09_Housing", "S5M-174_Rear_Bearing_Cover.ipt", I(), "Rear_Bearing_Cover"),
        ]
        build("S5M-309_Bearing_Support_Assembly.iam", "S5M-309", "Bearing and Support Assembly", items)
    if ONLY is None or "310" in ONLY:
        items = [
            ("09_Housing", "S5M-171_Lower_Casing.ipt", I(), "Lower_Casing"),
            ("09_Housing", "S5M-172_Upper_Cover.ipt", I(), "Upper_Cover"),
            ("09_Housing", "S5M-176_Housing_Gasket.ipt", I(), "Housing_Gasket"),
            ("09_Housing", "S5M-173_Front_Bearing_Retainer.ipt", I(), "Front_Bearing_Retainer"),
            ("09_Housing", "S5M-174_Rear_Bearing_Cover.ipt", I(), "Rear_Bearing_Cover"),
            ("09_Housing", "S5M-175_Inspection_Cover.ipt", I(), "Inspection_Cover"),
            ("08_Bearings_And_Fasteners", "S5M-415_Plug_M18x1.5.ipt", I((470.0, 60.0, -124.0)), "Plug_Drain"),
            ("08_Bearings_And_Fasteners", "S5M-415_Plug_M18x1.5.ipt", C((542.5, 78.0, -45.0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), "Plug_Level"),
            ("08_Bearings_And_Fasteners", "S5M-415_Plug_M18x1.5.ipt", C((150.0, 65.0, 136.0), (1, 0, 0), (0, -1, 0), (0, 0, -1)), "Plug_Fill"),
            ("08_Bearings_And_Fasteners", "S5M-416_Breather_M12x1.5.ipt", I((60.0, 60.0, 118.0)), "Breather_M12"),
            ("07_Shift_Selector", "S5M-140_Shift_Lever_Housing.ipt", I(), "Shift_Lever_Housing"),
            ("07_Shift_Selector", "S5M-141_Gate_Plate.ipt", I(), "Gate_Plate"),
        ]
        # flange bolts M8x30 + washers (Rev A.2: 8 x-positions on side lands = 16, + 4 y-positions front/rear lands = 8 -> 24 bolts)
        bolt_xy = []
        for x in (5.0, 75.0, 145.0, 215.0, 285.0, 355.0, 425.0, 495.0):
            bolt_xy += [(x, -239.5), (x, 119.5)]
        for y in (-205.0, -175.0, -150.0, 80.0):  # Rev A.3
            bolt_xy += [(-37.5, y), (529.5, y)]
        for i, (x, y) in enumerate(bolt_xy):
            items.append(("08_Bearings_And_Fasteners", "S5M-409_Bolt_M8x30.ipt", C((x, y, 21.6), (1, 0, 0), (0, -1, 0), (0, 0, -1)), "Flange_Bolt_%02d" % (i + 1)))
            items.append(("08_Bearings_And_Fasteners", "S5M-413_Washer_M8.ipt", I((x, y, 12.0)), "Flange_Washer_%02d" % (i + 1)))
        # front retainer bolts 6x M8x30
        for i in range(6):
            ang = math.radians(30.0 + 60.0 * i)
            items.append(("08_Bearings_And_Fasteners", "S5M-409_Bolt_M8x30.ipt", C((-50.0, 55.0 * math.cos(ang), 55.0 * math.sin(ang)), (0, 0, 1), (0, 1, 0), (1, 0, 0)), "Front_Retainer_Bolt_%d" % (i + 1)))
        # rear cover bolts 6x M8x30 at angles 30+60i (Rev A.3 aligned with housing taps)
        for i in range(6):
            ang = math.radians(30.0 + 60.0 * i)
            items.append(("08_Bearings_And_Fasteners", "S5M-409_Bolt_M8x30.ipt", C((542.0, 58.0 * math.cos(ang), 58.0 * math.sin(ang)), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), "Rear_Cover_Bolt_%d" % (i + 1)))
        # inspection cover bolts 6x M8x25 (Rev A.3: S5M-411 redefined M8x25, into tapped bosses 19 mm engagement)
        for i, (x, y) in enumerate([(25.0, -108.0), (145.0, -108.0), (25.0, -22.0), (145.0, -22.0), (85.0, -108.0), (65.0, -22.0)]):
            items.append(("08_Bearings_And_Fasteners", "S5M-411_Bolt_M8x25.ipt", C((x, y, 142.0), (1, 0, 0), (0, -1, 0), (0, 0, -1)), "Inspection_Bolt_%d" % (i + 1)))
        # lever housing bolts 4x M8x140 (new S5M-420, Rev A.3) + washers under head on gate plate top Z=248; clamp gate plate + tower into tapped cover bosses
        for i, (x, y) in enumerate([(208.0, -62.0), (312.0, -62.0), (312.0, 62.0), (208.0, 62.0)]):
            items.append(("08_Bearings_And_Fasteners", "S5M-420_Bolt_M8x140.ipt", C((x, y, 257.6), (1, 0, 0), (0, -1, 0), (0, 0, -1)), "Lever_Housing_Bolt_%d" % (i + 1)))
            items.append(("08_Bearings_And_Fasteners", "S5M-413_Washer_M8.ipt", I((x, y, 248.0)), "Lever_Housing_Washer_%d" % (i + 1)))
        # dowel pins 4x 8x24 spanning Z -12..12 (Rev A.3 flush both faces, lower holes added)
        for i, (x, y) in enumerate([(225.0, -236.0), (300.0, -236.0), (225.0, 116.0), (300.0, 116.0)]):
            items.append(("08_Bearings_And_Fasteners", "S5M-417_Dowel_Pin_8x24.ipt", I((x, y, -12.0)), "Dowel_Pin_%d" % (i + 1)))
        # rail plugs at rear wall + front? 4 rear
        for i, y in enumerate((-45.0, -15.0, 15.0, 45.0)):
            items.append(("09_Housing", "S5M-178_Fork_Rail_Plug.ipt", C((540.0, y, 100.0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), "Rail_Plug_%d" % (i + 1)))
        build("S5M-310_Housing_Assembly.iam", "S5M-310", "Housing Assembly", items)
    print("SUBS_DONE")


try:
    main()
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False
