# -*- coding: utf-8 -*-
"""Build the split transmission housing: lower casing, upper cover, bearing retainers, covers, gasket, rail plug."""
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
C = T.C
app.SilentOperation = True
ONLY = globals().get("TMT_ONLY", ["lower", "upper", "retainers", "covers", "gasket", "plug"])
RESULTS = {}
RES_PATH = os.path.join(ROOT, "work", "housing_parts_result.json")
if os.path.isfile(RES_PATH):
    try:
        RESULTS = json.load(open(RES_PATH))
    except Exception:
        RESULTS = {}


def save(doc, path, partno, desc, mat, key, title=None):
    info = T.finish_part(app, doc, path, partno, desc, mat, title=title)
    RESULTS[key] = info
    json.dump(RESULTS, open(RES_PATH, "w"), indent=1)
    print("SAVED", os.path.basename(path), "bodies", info["bodies"], "feats", info["feats"], "vol", info["vol_mm3"], "mat", info["material"])
    doc.Close(True)


def yz_plane(comp, x_mm, name=None):
    base = comp.WorkPlanes.Item(1)
    wp = base if abs(x_mm) < 1e-9 else comp.WorkPlanes.AddByPlaneAndOffset(base, T.mm(x_mm), False)
    if name:
        try:
            wp.Name = name
        except Exception:
            pass
    return wp


def poly_x(app, comp, x0, length, pts_yz, name, op="join"):
    wp = yz_plane(comp, x0, name + "_plane")
    sk = comp.Sketches.Add(wp); sk.Name = name + "_sk"
    T.add_polyline(app, sk, pts_yz, close=True)
    return T.extrude(app, comp, sk, length, op=op, direction="positive", name=name)


def circ_x(app, comp, x0, length, cy, cz, dia, name, op="join"):
    wp = yz_plane(comp, x0, name + "_plane")
    sk = comp.Sketches.Add(wp); sk.Name = name + "_sk"
    sk.SketchCircles.AddByCenterRadius(T.pt2(app, cy, cz), T.mm(dia) / 2.0)
    return T.extrude(app, comp, sk, length, op=op, direction="positive", name=name)


def box_z(app, comp, z0, z1, x0, y0, x1, y1, name, op="join"):
    return T.rect_feature(app, comp, z0, z1, x0, y0, x1, y1, op=op, name=name)


def cyl_z(app, comp, cx, cy, z0, z1, dia, name, op="join"):
    sk = T.sketch_z(comp, z0, name + "_sk")
    sk.SketchCircles.AddByCenterRadius(T.pt2(app, cx, cy), T.mm(dia) / 2.0)
    return T.extrude(app, comp, sk, z1 - z0, op=op, direction="positive", name=name)


# common coordinates
X_FRONT_OUT = -30.0
X_REAR_OUT = 522.0
Y_L_OUT = -232.0
Y_R_OUT = 112.0
X_IN_0 = 15.0       # interior front wall face
X_IN_1 = 495.0      # interior rear wall face
Y_IN_0 = -225.0
Y_IN_1 = 105.0
Z_BOT_IN = -102.0
Z_BOT_OUT = -110.0
Z_TOP_IN = 118.0
Z_TOP_OUT = 128.0
AXES = [("main", 0.0, 0.0), ("cs", -P.A_CS, 0.0)]
RAIL_Y = [(-45.0, "1_2"), (-15.0, "3_4"), (15.0, "5"), (45.0, "R")]


def bearing_bores(app, comp):
    # cut full cylinders along X at the four bearing positions (half-bores on split plane)
    circ_x(app, comp, -8.7, 17.4, 0.0, 0.0, 72.6, "Bore_Input_7207_D72", op="cut")
    circ_x(app, comp, -9.3, 18.6, -P.A_CS, 0.0, 72.6, "Bore_CS_Front_30207_D72", op="cut")
    circ_x(app, comp, 495.0, 20.0, 0.0, 0.0, 80.6, "Bore_Output_30208_D80", op="cut")
    circ_x(app, comp, 495.7, 18.6, -P.A_CS, 0.0, 72.6, "Bore_CS_Rear_30207_D72", op="cut")
    circ_x(app, comp, 494.6, 1.2, -P.A_CS, 0.0, 64.0, "Relief_CS_Rear_D64", op="cut")
    # Rev A.1: local D64 relief behind front bearing bores (bearing shoulder annulus D64..D72.6; clears input body D42 / CS core D50 to X=15.55)
    circ_x(app, comp, 8.65, 6.9, 0.0, 0.0, 64.0, "Relief_Input_D64", op="cut")
    circ_x(app, comp, 9.25, 6.3, -P.A_CS, 0.0, 64.0, "Relief_CS_D64", op="cut")


def rail_bores(app, comp, x_front, x_rear, tag, front_through=True):
    for y, nm in RAIL_Y:
        circ_x(app, comp, x_front[0], x_front[1] - x_front[0], y, P.RAIL_Z, 12.3, "RailBore_Front_%s_%s" % (nm, tag), op="cut")
        circ_x(app, comp, x_rear[0], x_rear[1] - x_rear[0], y, P.RAIL_Z, 12.3, "RailBore_Rear_%s_%s" % (nm, tag), op="cut")


def build_lower():
    path = os.path.join(ROOT, "09_Housing", "S5M-171_Lower_Casing.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    # 1 outer block
    box_z(app, comp, Z_BOT_OUT, 0.0, X_FRONT_OUT, Y_L_OUT, X_REAR_OUT, Y_R_OUT, "Lower_Outer_Block", op="new")
    # 2 flange rim (16 wide, 12 thick)
    box_z(app, comp, -12.0, 0.0, -45.0, -247.0, -30.0, -75.0, "Flange_Front_Left", op="join")
    box_z(app, comp, -12.0, 0.0, -45.0, 75.0, -30.0, 127.0, "Flange_Front_Right", op="join")
    box_z(app, comp, -12.0, 0.0, 522.0, -247.0, 537.0, -75.0, "Flange_Rear_Left", op="join")
    box_z(app, comp, -12.0, 0.0, 522.0, 75.0, 537.0, 127.0, "Flange_Rear_Right", op="join")
    box_z(app, comp, -12.0, 0.0, -45.0, -247.0, 537.0, -232.0, "Flange_Left", op="join")
    box_z(app, comp, -12.0, 0.0, -45.0, 112.0, 537.0, 127.0, "Flange_Right", op="join")
    # Rev A.3: local cast bosses under the 24 flange bolt positions (tapped M8 engagement 16.4 mm = 2.05 d in AlSi10Mg)
    bolt_xy = []
    for x in (5.0, 75.0, 145.0, 215.0, 285.0, 355.0, 425.0, 495.0):
        bolt_xy += [(x, -239.5), (x, 119.5)]
    for y in (-205.0, -175.0, -150.0, 80.0):  # Rev A.3: y=-80 moved to -150 (clear idler support pad / rear cover)
        bolt_xy += [(-37.5, y), (529.5, y)]
    for i, (bx, by) in enumerate(bolt_xy):
        cyl_z(app, comp, bx, by, -20.0, -11.5, 16.0, "FlangeBoltBoss_%02d_D16" % (i + 1), op="join")
    # 3 Rev A.2: internal idler rib removed - it obstructed the 49 mm sliding-idler travel; pin now supported in upper cover rear support pad
    ry = P.IDLER_Y
    # 4 external stiffening ribs
    for i, xr in enumerate((80.0, 200.0, 320.0, 440.0)):
        box_z(app, comp, -100.0, -12.0, xr, Y_L_OUT - 10.0, xr + 7.0, Y_L_OUT, "Rib_Left_%d" % (i + 1), op="join")
        box_z(app, comp, -100.0, -12.0, xr, Y_R_OUT, xr + 7.0, Y_R_OUT + 10.0, "Rib_Right_%d" % (i + 1), op="join")
    # 5 drain boss pad on bottom
    box_z(app, comp, Z_BOT_OUT - 6.0, Z_BOT_OUT + 2.0, 448.0, 38.0, 492.0, 82.0, "Drain_Boss_Pad", op="join")
    # 6 main cavity
    box_z(app, comp, Z_BOT_IN, 1.0, X_IN_0, Y_IN_0, X_IN_1, Y_IN_1, "Main_Cavity", op="cut")
    # 7 bearing half-bores, seal bore, rail bores, idler pin bore
    bearing_bores(app, comp)
    circ_x(app, comp, -30.6, 14.6, 0.0, 0.0, 52.3, "Bore_Front_Seal_D52", op="cut")
    circ_x(app, comp, -16.2, 7.75, 0.0, 0.0, 44.0, "Relief_Input_Through_D44", op="cut")
    circ_x(app, comp, 515.0, 8.0, 0.0, 0.0, 62.2, "Bore_Rear_Seal_D62", op="cut")
    rail_bores(app, comp, (-31.0, 16.0), (494.0, 540.0), "L")
    circ_x(app, comp, 410.0, 130.0, ry, P.IDLER_Z, 20.2, "Bore_IdlerPin_D20.2", op="cut")
    # 8 drain hole D18.2 vertical + level plug hole on rear wall
    # Rev A.3: inner drain boss (D30, Z -103..-82) and outer level boss (D30, X 522..534.5) for 30 mm thread engagement (1.67 d)
    cyl_z(app, comp, 470.0, 60.0, -103.0, -82.0, 30.0, "Drain_InnerBoss_D30", op="join")
    circ_x(app, comp, 522.0, 12.5, 78.0, -45.0, 30.0, "Level_Boss_D30", op="join")
    cyl_z(app, comp, 470.0, 60.0, Z_BOT_OUT - 7.0, -81.0, 18.2, "DrainHole_M18", op="cut")
    circ_x(app, comp, 502.0, 33.5, 78.0, -45.0, 18.2, "LevelHole_M18", op="cut")
    # 9 Rev A.3: flange bolt holes nominal M8 (D8.05) cut through flange + boss -> tapped engagement 16.4 mm
    for i, (bx, by) in enumerate(bolt_xy):
        cyl_z(app, comp, bx, by, -20.5, 0.5, 8.05, "FlangeBoltHole_%02d_M8" % (i + 1), op="cut")
    # 9b Rev A.3: front bearing retainer tapped holes in lower half (angles 210/270/330, R55, depth 19) and rear cover tapped holes (angles 210/270/330, R58)
    for i, ang_deg in enumerate((210.0, 270.0, 330.0)):
        ang = math.radians(ang_deg)
        circ_x(app, comp, -30.5, 19.0, 55.0 * math.cos(ang), 55.0 * math.sin(ang), 8.05, "FrontRetainerTap_%d_M8" % (i + 1), op="cut")
    for i, ang_deg in enumerate((210.0, 270.0, 330.0)):
        ang = math.radians(ang_deg)
        circ_x(app, comp, 503.0, 19.5, 58.0 * math.cos(ang), 58.0 * math.sin(ang), 8.05, "RearCoverTap_%d_M8" % (i + 1), op="cut")
    # 9c Rev A.3: dowel pin holes 4x D8.05 in lower flange (dowels now span Z -12..12 flush)
    for i, (bx, by) in enumerate([(225.0, -236.0), (300.0, -236.0), (225.0, 116.0), (300.0, 116.0)]):
        cyl_z(app, comp, bx, by, -12.5, 0.5, 8.05, "DowelHole_%d_D8" % (i + 1), op="cut")
    # 10 mounting feet pads (external bosses)
    box_z(app, comp, -110.0, -84.0, 40.0, Y_L_OUT - 18.0, 110.0, Y_L_OUT, "MountFoot_Left_Front", op="join")
    box_z(app, comp, -110.0, -84.0, 360.0, Y_L_OUT - 18.0, 440.0, Y_L_OUT, "MountFoot_Left_Rear", op="join")
    for nm, ex, unit in [("Housing_Wall_Thickness", "%g mm" % 7.0, "mm"), ("Main_Center_Distance", "126.637 mm", "mm")]:
        try:
            comp.Parameters.UserParameters.AddByExpression(nm, ex, unit)
        except Exception:
            pass
    save(doc, path, "S5M-171",
         "Lower gearbox casing (AlSi10Mg cast), Rev A.3: split at shaft-centre plane Z=0, 7 mm walls, 12x16 flange lands split left/right around shaft axes, 24 tapped M8 flange holes (nominal D8.05) through flange + D16 cast bosses under flange (thread engagement 16.4 mm = 2.05 d), 4 dowel holes D8.05, front retainer and rear cover tapped holes (M8 nominal D8.05, 18 mm), D30 drain inner boss + D30 outer level boss, D64 reliefs/D44 through-relief, 4 rail bores front/rear, drain/level M18, ribs, mount feet. Rev A.2: internal idler support rib removed.",
         "housing", "lower_casing", "Lower Casing S5M-171")
    print("lower casing %.1fs" % (time.time() - t0))


def build_upper():
    path = os.path.join(ROOT, "09_Housing", "S5M-172_Upper_Cover.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    box_z(app, comp, 0.0, Z_TOP_OUT, X_FRONT_OUT, Y_L_OUT, X_REAR_OUT, Y_R_OUT, "Upper_Outer_Block", op="new")
    # flange rim (matches lower)
    box_z(app, comp, 0.0, 12.0, -45.0, -247.0, -30.0, -75.0, "Flange_Front_Left", op="join")
    box_z(app, comp, 0.0, 12.0, -45.0, 75.0, -30.0, 127.0, "Flange_Front_Right", op="join")
    box_z(app, comp, 0.0, 12.0, 522.0, -247.0, 537.0, -75.0, "Flange_Rear_Left", op="join")
    box_z(app, comp, 0.0, 12.0, 522.0, 75.0, 537.0, 127.0, "Flange_Rear_Right", op="join")
    box_z(app, comp, 0.0, 12.0, -45.0, -247.0, 537.0, -232.0, "Flange_Left", op="join")
    box_z(app, comp, 0.0, 12.0, -45.0, 112.0, 537.0, 127.0, "Flange_Right", op="join")
    # external top ribs (Rev A.3: middle rib starts at X=166 to clear the enlarged inspection cover)
    for i, (yr, xr0) in enumerate(((-200.0, 60.0), (-90.0, 166.0), (80.0, 60.0))):
        box_z(app, comp, Z_TOP_OUT, Z_TOP_OUT + 7.0, xr0, yr, 480.0, yr + 7.0, "Top_Rib_%d" % (i + 1), op="join")
    # internal cavity
    box_z(app, comp, -1.0, Z_TOP_IN, X_IN_0, Y_IN_0, X_IN_1, Y_IN_1, "Main_Cavity", op="cut")
    bearing_bores(app, comp)
    circ_x(app, comp, -30.6, 14.6, 0.0, 0.0, 52.3, "Bore_Front_Seal_D52", op="cut")
    circ_x(app, comp, -16.2, 7.75, 0.0, 0.0, 44.0, "Relief_Input_Through_D44", op="cut")
    circ_x(app, comp, 515.0, 8.0, 0.0, 0.0, 62.2, "Bore_Rear_Seal_D62", op="cut")
    rail_bores(app, comp, (-31.0, 16.0), (494.0, 540.0), "U")
    # Rev A.2: reverse idler rear support pad + boss (outside rear cover footprint Y<-78) and neutral parking pocket D74
    poly_x(app, comp, 522.0, 15.0, [(-140.0, 15.0), (-78.0, 15.0), (-78.0, 100.0), (-140.0, 100.0)], "Idler_Support_Pad", op="join")
    circ_x(app, comp, 522.0, 15.0, P.IDLER_Y, P.IDLER_Z, 40.0, "Idler_Pin_RearBoss", op="join")
    circ_x(app, comp, 410.0, 130.0, P.IDLER_Y, P.IDLER_Z, 20.2, "Bore_IdlerPin_D20.2", op="cut")
    circ_x(app, comp, 494.0, 27.2, P.IDLER_Y, P.IDLER_Z, 74.0, "Idler_Park_Pocket_D74", op="cut")
    # Rev A.3: D46.2 washer recess X 520.9..525.8 in rear support pad/boss to seat the two reverse thrust washers (OD45 at X 522.3..523.8 and 524.0..525.5)
    circ_x(app, comp, 520.9, 4.9, P.IDLER_Y, P.IDLER_Z, 46.2, "Washer_Recess_D46", op="cut")
    # Rev A.3: local cast bosses for inspection cover bolts (6x D16 below top wall), lever housing bolts (4x D16), fill plug (D30 inside), breather (D22 outside)
    INSP_XY = [(25.0, -108.0), (145.0, -108.0), (25.0, -22.0), (145.0, -22.0), (85.0, -108.0), (65.0, -22.0)]  # Rev A.4: (85,-22)->(65,-22) clears fork 3/4 rail boss sweep
    for i, (bx, by) in enumerate(INSP_XY):
        cyl_z(app, comp, bx, by, 108.0, 118.5, 16.0, "InspectionBoltBoss_%d_D16" % (i + 1), op="join")
    LEVER_XY = [(208.0, -62.0), (312.0, -62.0), (312.0, 62.0), (208.0, 62.0)]
    for i, (bx, by) in enumerate(LEVER_XY):
        cyl_z(app, comp, bx, by, 104.0, 118.5, 16.0, "LeverBoltBoss_%d_D16" % (i + 1), op="join")
    cyl_z(app, comp, 150.0, 65.0, 98.0, 118.5, 26.0, "Fill_InnerBoss_D26", op="join")
    cyl_z(app, comp, 60.0, 60.0, Z_TOP_OUT - 0.5, 136.0, 22.0, "Breather_Boss_D22", op="join")
    # breather hole on top, fill plug hole on top, inspection opening 100x70 through top
    cyl_z(app, comp, 60.0, 60.0, 117.5, 137.0, 12.3, "BreatherHole_M12", op="cut")
    cyl_z(app, comp, 150.0, 65.0, 98.0, 132.0, 18.2, "FillHole_M18", op="cut")
    box_z(app, comp, 112.0, 132.0, 35.0, -100.0, 135.0, -30.0, "Inspection_Opening_100x70", op="cut")
    # Rev A.4: selector window through the top wall under the hollow lever tower (clearance for selector finger sweep and tall rail lugs)
    box_z(app, comp, 116.5, 128.5, 221.0, -62.0, 299.0, 62.0, "Selector_Window_78x124", op="cut")
    # Rev A.4: 8 detent spring pockets D10.5 in the top wall above the seated detent balls (springs Z 112.8..124.8)
    for yy in (-45.0, -15.0, 15.0, 45.0):
        for xx in ((170.0, 330.0) if yy == 15.0 else (170.0, 350.0)):
            cyl_z(app, comp, xx, yy, 117.5, 125.5, 10.5, "DetentSpringPocket_%d_%d" % (int(xx), int(yy)), op="cut")
    # inspection cover bolt holes: Rev A.3 nominal M8 tapped D8.05 through top wall + D16 boss (engagement 19 mm with M8x25)
    for i, (bx, by) in enumerate(INSP_XY):
        cyl_z(app, comp, bx, by, 108.5, 129.0, 8.05, "InspectionBoltHole_%d_M8" % (i + 1), op="cut")
    # lever housing mounting holes 4 x M8 (nominal D8.05, engagement 14.4 mm = 1.8 d with M8x130 through tower)
    for i, (bx, by) in enumerate(LEVER_XY):
        cyl_z(app, comp, bx, by, 104.5, Z_TOP_OUT + 0.5, 8.05, "LeverHousingTap_%d_M8" % (i + 1), op="cut")
    # rear cover bolt holes (6 x M8 nominal D8.05) in rear wall around output axis R58 at angles 30+60i (matches rear cover holes)
    for i in range(6):
        ang = math.radians(30.0 + 60.0 * i)
        by, bz = 58.0 * math.cos(ang), 58.0 * math.sin(ang)
        if abs(bz) > 6.0:  # only holes in upper half (lower half is in lower casing)
            circ_x(app, comp, 503.0, 19.5, by, bz, 8.05, "RearCoverTap_%d_M8" % (i + 1), op="cut")
    # Rev A.3: front bearing retainer tapped holes in upper half (angles 30/90/150, R55, depth 19)
    for i, ang_deg in enumerate((30.0, 90.0, 150.0)):
        ang = math.radians(ang_deg)
        circ_x(app, comp, -30.5, 19.0, 55.0 * math.cos(ang), 55.0 * math.sin(ang), 8.05, "FrontRetainerTap_%d_M8" % (i + 1), op="cut")
    # flange bolt holes (16, matching lower)
    bolt_xy = []
    for x in (5.0, 75.0, 145.0, 215.0, 285.0, 355.0, 425.0, 495.0):
        bolt_xy += [(x, -239.5), (x, 119.5)]
    for y in (-205.0, -175.0, -150.0, 80.0):  # Rev A.3: y=-80 moved to -150 (clear idler support pad / rear cover)
        bolt_xy += [(-37.5, y), (529.5, y)]
    for i, (bx, by) in enumerate(bolt_xy):
        cyl_z(app, comp, bx, by, -0.5, 12.5, 9.0, "FlangeBoltHole_%02d_D9" % (i + 1), op="cut")
    # Rev A.3: D16.4 washer spot-faces (Z 12.0..13.8) at all 24 flange bolt positions (side-land wall corners and front/rear wall corners)
    for i, (bx, by) in enumerate(bolt_xy):
        cyl_z(app, comp, bx, by, 12.0, 13.8, 16.4, "FlangeWasherSpotFace_%02d_D16" % (i + 1), op="cut")
    for i, (bx, by) in enumerate([(225.0, -236.0), (300.0, -236.0), (225.0, 116.0), (300.0, 116.0)]):
        cyl_z(app, comp, bx, by, -0.5, 12.5, 8.05, "DowelHole_%d_D8" % (i + 1), op="cut")
    save(doc, path, "S5M-172",
         "Upper cover (AlSi10Mg cast), Rev A.3: matches lower casing split face, 7 mm walls, 12x16 flange lands split left/right with 24x D9 flange bolt holes + 4x D8.05 dowel holes, 4 bearing half-bores with local D64 reliefs, 4 rail bores, rear idler support pad + D40 boss with D20.2 pin bore, D74 idler parking pocket, 100x70 inspection opening with 6 tapped M8 holes (nominal D8.05, 19 mm engagement through D16 bosses), breather M12 in D22 boss, oil fill M18 in D30 inner boss, lever housing 4x tapped M8 (nominal D8.05, 14 mm through D16 bosses), front retainer (3) and rear cover (3) tapped M8 holes (nominal D8.05), external ribs.",
         "housing", "upper_cover", "Upper Cover S5M-172")
    print("upper cover %.1fs" % (time.time() - t0))


def build_retainers():
    # front bearing retainer S5M-173: YZ plate at X -42..-30, Y -70..70, Z -65..65, hole D62, 6 bolt holes D9 r55
    path = os.path.join(ROOT, "09_Housing", "S5M-173_Front_Bearing_Retainer.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    poly_x(app, comp, -42.0, 12.0, [(-70.0, -65.0), (70.0, -65.0), (70.0, 65.0), (-70.0, 65.0)], "Retainer_Plate", op="new")
    circ_x(app, comp, -42.5, 13.0, 0.0, 0.0, 62.0, "Retainer_CenterHole_D62", op="cut")
    for i in range(6):
        ang = math.radians(30.0 + 60.0 * i)
        circ_x(app, comp, -42.5, 13.0, 55.0 * math.cos(ang), 55.0 * math.sin(ang), 9.0, "Retainer_BoltHole_%d_D9" % (i + 1), op="cut")
    save(doc, path, "S5M-173", "Front bearing retainer plate 140x130x12: D62 bore exposing input seal/bearing, 6x D9 bolt holes on R55 PCD, AlSi10Mg or steel.", "housing", "front_retainer", "Front Bearing Retainer S5M-173")

    # rear bearing cover S5M-174: plate X 522..534, Y -60..60 (Rev A.3 narrowed to clear the level-plug boss at Y 63..93), Z -75..75, center D62, 6 bolt holes D9 r58 at 30+60i (aligned with housing taps)
    path = os.path.join(ROOT, "09_Housing", "S5M-174_Rear_Bearing_Cover.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    poly_x(app, comp, 522.0, 12.0, [(-60.0, -75.0), (60.0, -75.0), (60.0, 75.0), (-60.0, 75.0)], "RearCover_Plate", op="new")
    circ_x(app, comp, 521.5, 13.0, 0.0, 0.0, 62.0, "RearCover_CenterHole_D62", op="cut")
    for i in range(6):
        ang = math.radians(30.0 + 60.0 * i)
        circ_x(app, comp, 521.5, 13.0, 58.0 * math.cos(ang), 58.0 * math.sin(ang), 9.0, "RearCover_BoltHole_%d_D9" % (i + 1), op="cut")
    save(doc, path, "S5M-174", "Rear bearing cover plate 120x150x12 (Y +/-60, Rev A.3): D62 bore for output seal, 6x D9 bolt holes on R58 PCD at 30+60i (aligned with casing taps), AlSi10Mg.", "housing", "rear_cover", "Rear Bearing Cover S5M-174")


def build_covers():
    # inspection cover S5M-175: plate X 14..156, Y -121..-9, Z 128..134, 6 bolt holes D9 (Rev A.3 enlarged to clear bolts/washers)
    path = os.path.join(ROOT, "09_Housing", "S5M-175_Inspection_Cover.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    box_z(app, comp, 128.0, 134.0, 14.0, -121.0, 156.0, -9.0, "Inspection_Cover_142x112x6", op="new")
    for i, (bx, by) in enumerate([(25.0, -108.0), (145.0, -108.0), (25.0, -22.0), (145.0, -22.0), (85.0, -108.0), (65.0, -22.0)]):
        cyl_z(app, comp, bx, by, 127.5, 134.5, 9.0, "CoverBoltHole_%d_D9" % (i + 1), op="cut")
    save(doc, path, "S5M-175", "Inspection cover 142x112x6 (X 14..156, Y -121..-9) with 6x D9 M8 bolt holes on 10/11 mm borders, AlSi10Mg, seals 100x70 top opening; fastened with 6x M8x25 into tapped bosses (Rev A.3).", "housing", "inspection_cover", "Inspection Cover S5M-175")


def build_gasket():
    path = os.path.join(ROOT, "09_Housing", "S5M-176_Housing_Gasket.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    box_z(app, comp, 0.0, 0.8, -45.0, -247.0, 537.0, 127.0, "Gasket_Frame_Blank", op="new")
    box_z(app, comp, -0.5, 1.5, X_IN_0, Y_IN_0, X_IN_1, Y_IN_1, "Gasket_Cavity_Cut", op="cut")
    # Rev A.3: clearance holes for 24 flange bolts, 4 dowels, 3 front retainer + 6 rear cover bolts
    gxy = []
    for x in (5.0, 75.0, 145.0, 215.0, 285.0, 355.0, 425.0, 495.0):
        gxy += [(x, -239.5), (x, 119.5)]
    for y in (-205.0, -175.0, -150.0, 80.0):  # Rev A.3: y=-80 moved to -150 (clear idler support pad / rear cover)
        gxy += [(-37.5, y), (529.5, y)]
    for i, (bx, by) in enumerate(gxy):
        cyl_z(app, comp, bx, by, -0.5, 1.3, 9.0, "Gasket_BoltHole_%02d_D9" % (i + 1), op="cut")
    for i, (bx, by) in enumerate([(225.0, -236.0), (300.0, -236.0), (225.0, 116.0), (300.0, 116.0)]):
        cyl_z(app, comp, bx, by, -0.5, 1.3, 8.05, "Gasket_DowelHole_%d_D8" % (i + 1), op="cut")
    save(doc, path, "S5M-176", "Lower-upper casing flange gasket 0.8 mm (nominal 0.5 fibre compressed to 0.8 in model envelope; intended compressed contact), 24x D9 bolt holes + 4x D8.05 dowel holes (Rev A.3), Al/aramid fibre.", "gasket", "gasket", "Housing Gasket S5M-176")


def build_plug():
    path = os.path.join(ROOT, "09_Housing", "S5M-178_Fork_Rail_Plug.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 6.0, 16.0, op="join", name="RailPlug_D16x6")
    T.circle_feature(app, comp, 6.0, 8.0, 12.0, op="join", name="RailPlug_Boss_D12x2")
    save(doc, path, "S5M-178", "Shift rail bore end plug D16 x 6 with D12 boss, steel with O-ring (O-ring simplified).", "fasteners", "rail_plug", "Fork Rail Plug S5M-178")


try:
    if "lower" in ONLY: build_lower()
    if "upper" in ONLY: build_upper()
    if "retainers" in ONLY: build_retainers()
    if "covers" in ONLY: build_covers()
    if "gasket" in ONLY: build_gasket()
    if "plug" in ONLY: build_plug()
    print("HOUSING_PARTS_OK", list(RESULTS.keys()))
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False

