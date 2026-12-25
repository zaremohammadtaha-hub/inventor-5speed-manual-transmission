# -*- coding: utf-8 -*-
"""Build reverse-mechanism support parts, shift selector system, and output flange.
Selector parts are built in GLOBAL frame (X along shafts, Y lateral, Z up) at neutral positions.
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
C = T.C
app.SilentOperation = True
ONLY = globals().get("TMT_ONLY", ["rev", "rails", "forks", "lever", "misc", "flange"])
RESULTS = {}
RES_PATH = os.path.join(ROOT, "work", "selector_parts_result.json")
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
    base = comp.WorkPlanes.Item(1)  # YZ, normal +X
    if abs(x_mm) < 1e-9:
        wp = base
    else:
        wp = comp.WorkPlanes.AddByPlaneAndOffset(base, T.mm(x_mm), False)
    if name:
        try:
            wp.Name = name
        except Exception:
            pass
    return wp


def poly_x(app, comp, x0, length, pts_yz, name, op="join"):
    """Closed polygon in YZ plane (sketch coords = (Y,Z)) extruded along +X."""
    wp = yz_plane(comp, x0, name + "_plane")
    sk = comp.Sketches.Add(wp); sk.Name = name + "_sk"
    T.add_polyline(app, sk, pts_yz, close=True)
    return T.extrude(app, comp, sk, length, op=op, direction="positive", name=name)


def circ_x(app, comp, x0, length, cy, cz, dia, name, op="join"):
    wp = yz_plane(comp, x0, name + "_plane")
    sk = comp.Sketches.Add(wp); sk.Name = name + "_sk"
    sk.SketchCircles.AddByCenterRadius(T.pt2(app, cy, cz), T.mm(dia) / 2.0)
    return T.extrude(app, comp, sk, length, op=op, direction="positive", name=name)


def circ_y(app, comp, y0, length, cx, cz, dia, name, op="cut"):
    """Cylinder along +Y: circle on XZ plane offset to y0 (XZ sketch X is mirrored -> sketch x = -cx)."""
    base = comp.WorkPlanes.Item(2)  # XZ, normal +Y
    wp = comp.WorkPlanes.AddByPlaneAndOffset(base, T.mm(y0), False)
    sk = comp.Sketches.Add(wp); sk.Name = name + "_sk"
    sk.SketchCircles.AddByCenterRadius(T.pt2(app, -cx, cz), T.mm(dia) / 2.0)
    return T.extrude(app, comp, sk, length, op=op, direction="positive", name=name)


def cyl_z(app, comp, cx, cy, z0, z1, dia, name, op="join"):
    sk = T.sketch_z(comp, z0, name + "_sk")
    sk.SketchCircles.AddByCenterRadius(T.pt2(app, cx, cy), T.mm(dia) / 2.0)
    return T.extrude(app, comp, sk, z1 - z0, op=op, direction="positive", name=name)


def rect_z(app, comp, z0, z1, x0, y0, x1, y1, name, op="join"):
    return T.rect_feature(app, comp, z0, z1, x0, y0, x1, y1, op=op, name=name)


def arc_pts(cx, cy, r, a0_deg, a1_deg, n):
    return [(cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / (n - 1.0))),
             cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / (n - 1.0)))) for i in range(n)]


# ---------------------------------------------------------------- reverse support parts
def build_rev():
    # pin S5M-122: D25 main [415,528], retained ends D20 [408,415] & [528,535] built along local Z
    path = os.path.join(ROOT, "06_Reverse_Mechanism", "S5M-122_Reverse_Idler_Shaft.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 415.0, 522.0, 25.0, op="join", name="Pin_Body_D25")
    T.circle_feature(app, comp, 522.0, 535.0, 20.0, op="join", name="Pin_End_Rear_D20")
    save(doc, path, "S5M-122", "Reverse idler support pin (Rev A.3): D25 ground body X 415..522 (107 mm), D20 retained shank X 522..535 in the upper-cover rear pad/boss (cantilever, front stub removed); 42CrMo4 hardened & ground. NOTE: cantilever pin stress/deflection FAILS at 525 N.m (RevA3_Analysis_Closure.md) - front support redesign required.", "shafts", "rev_pin", "Reverse Idler Shaft S5M-122")

    # thrust washer S5M-123: OD45 ID25.4 t1.5
    path = os.path.join(ROOT, "06_Reverse_Mechanism", "S5M-123_Idler_Thrust_Washer.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 1.5, 45.0, op="join", name="Washer_OD45")
    T.circle_feature(app, comp, -0.2, 1.7, 25.4, op="cut", name="Washer_ID25.4")
    save(doc, path, "S5M-123", "Reverse idler thrust washer OD45 x ID25.4 x 1.5, hardened steel.", "shafts", "rev_washer", "Idler Thrust Washer S5M-123")


# ---------------------------------------------------------------- rails
def build_rails():
    specs = [
        ("1_2", "S5M-131_Rail_1_2.ipt", -45.0, 15.0, 515.0, "1st/2nd shift rail"),
        ("3_4", "S5M-133_Rail_3_4.ipt", -15.0, 15.0, 515.0, "3rd/4th shift rail"),
        ("5", "S5M-135_Rail_5.ipt", 15.0, 15.0, 515.0, "5th shift rail"),
        ("R", "S5M-137_Rail_Reverse.ipt", 45.0, 55.0, 555.0, "Reverse shift rail"),
    ]
    for key, fname, yr, x0, x1, desc in specs:
        path = os.path.join(ROOT, "07_Shift_Selector", fname)
        T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
        circ_x(app, comp, x0, x1 - x0, yr, P.RAIL_Z, P.RAIL_D, "Rail_Body_D12")
        # Rev A.4: two selector lugs (X 231..247 and 273..289, Z 104..126) forming a 26 mm finger pocket X 247..273; finger clearance flat under the pocket
        if key not in ("1_2", "R"):
            rect_z(app, comp, 104.0, 126.0, 231.0, yr - 8.0, 247.0, yr + 8.0, "SelectorLug_Front", op="join")
            rect_z(app, comp, 104.0, 126.0, 273.0, yr - 8.0, 289.0, yr + 8.0, "SelectorLug_Rear", op="join")
            rect_z(app, comp, 104.5, 106.5, 246.0, yr - 7.2, 274.0, yr + 7.2, "FingerClearFlat", op="cut")
        # 1/2 rail: selector lugs are part of fork S5M-132 (rail boss at X=246..274); reverse rail R: driven by the reverse relay input (relay not modelled in Rev A.4), no direct lugs
        # Rev A.3: detent notches (R4 cylindrical seats, depth 1.2) under the detent balls at X=170 and X=350
        if key == "R":
            notch_x = (170.0, 350.0, 219.0, 399.0)   # neutral: 170/350; reverse (rail -49): 219-49=170, 399-49=350
        elif key == "5":
            notch_x = (170.0 - 8.8, 170.0, 170.0 + 8.8, 330.0 - 8.8, 330.0)   # 5th rail detent balls at X=170 and 330 (fork boss at 339..367), +8.8 engages
        else:
            notch_x = (170.0 - 8.8, 170.0, 170.0 + 8.8, 350.0 - 8.8, 350.0, 350.0 + 8.8)
        for k, xd in enumerate(notch_x):
            circ_y(app, comp, yr - 7.0, 14.0, xd, P.RAIL_Z + 6.0 + 4.0 - 1.2, 8.0, "DetentNotch_%d_R4" % (k + 1), op="cut")
        for nm, ex, unit in [("Shift_Rail_Diameter", "12 mm", "mm"), ("Shift_Rail_Travel", "8.8 mm" if key != "R" else "49 mm", "mm")]:
            try:
                comp.Parameters.UserParameters.AddByExpression(nm, ex, unit)
            except Exception:
                pass
        save(doc, path, "S5M-13%d" % (1 if key == "1_2" else 3 if key == "3_4" else 5 if key == "5" else 7),
             "%s: D12 ground steel rail, length %.0f; Rev A.4 two selector lugs X 231..247 & 273..289 Z 104..126 with 26 mm finger pocket (X 247..273) and finger clearance flat Z 104.5%s; travel %s; detent notches R4 x 1.2 at X = %s (%d notches)." % (
                 desc, x1 - x0, (" (lugs on fork S5M-132 for the 1/2 rail)" if key == "1_2" else (" (no direct lugs; reverse relay drive - relay not modelled)" if key == "R" else "")),
                 ("8.8 mm realized in CAD (design 9.5; reverse plane travel -49 mm)" if key != "R" else "49 mm (reverse)"),
                 ", ".join("%.1f" % v for v in notch_x), len(notch_x)),
             "forks", "rail_" + key, desc + " S5M")


# ---------------------------------------------------------------- forks
def build_fork(app, comp, fork_x, rail_y, head_y, head_z, r_in, r_out, thk, arm_poly_yz, name="Fork"):
    # C-shaped fork head around sleeve/idler groove, 300 deg capture (opening toward arm)
    ang_arm = math.degrees(math.atan2(P.RAIL_Z - head_z, rail_y - head_y)) if (abs(rail_y - head_y) + abs(P.RAIL_Z - head_z)) > 0.01 else 90.0
    a_start = ang_arm + 35.0
    a_end = ang_arm + 325.0
    outer = arc_pts(head_y, head_z, r_out, a_start, a_end, 24)
    inner = list(reversed(arc_pts(head_y, head_z, r_in, a_start, a_end, 24)))
    poly_x(app, comp, fork_x - thk / 2.0, thk, outer + inner, name + "_Head_Yoke", op="new")
    # arm connecting rail boss to head
    poly_x(app, comp, fork_x - thk / 2.0, thk, arm_poly_yz, name + "_Arm", op="join")
    # rail boss OD24 length 28 with bore D12.2
    circ_x(app, comp, fork_x - 14.0, 28.0, rail_y, P.RAIL_Z, 24.0, name + "_RailBoss", op="join")
    circ_x(app, comp, fork_x - 14.2, 28.4, rail_y, P.RAIL_Z, 12.2, name + "_RailBore", op="cut")


def build_forks():
    specs = [
        ("1_2", "S5M-132_Fork_1_2.ipt", "S5M-132", P.RAILS["1_2"], -45.0, 260.0, 7.6, 43.0, 52.0, "1st/2nd fork", [(-52.0, 49.0), (10.0, 49.0), (10.0, 96.0), (-52.0, 96.0)]),
        ("3_4", "S5M-134_Fork_3_4.ipt", "S5M-134", P.RAILS["3_4"], -15.0, 110.0, 7.6, 43.0, 52.0, "3rd/4th fork", [(-25.0, 49.0), (10.0, 49.0), (10.0, 96.0), (-25.0, 96.0)]),
        ("5", "S5M-136_Fork_5.ipt", "S5M-136", P.RAILS["5"], 15.0, 353.0, 7.6, 43.0, 52.0, "5th fork", [(-10.0, 49.0), (25.0, 49.0), (25.0, 96.0), (-10.0, 96.0)]),
    ]
    for key, fname, pn, rail, ry, fx, thk, rin, rout, desc, arm in specs:
        path = os.path.join(ROOT, "07_Shift_Selector", fname)
        T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
        build_fork(app, comp, fx, ry, 0.0, 0.0, rin, rout, thk, arm, name="Fork_" + key.replace("/", "_"))
        if key == "1_2":
            # Rev A.4: saddle-relieve the rail boss top in the finger pocket and add the 1/2 selector lugs on the fork (rail lugs omitted to avoid overlapping parts)
            rect_z(app, comp, 103.5, 113.0, 247.0, ry - 12.5, 273.0, ry + 12.5, "RailBossTopRelief", op="cut")
            rect_z(app, comp, 106.2, 126.0, 231.0, ry - 8.0, 247.0, ry + 8.0, "SelectorLug_Front", op="join")
            rect_z(app, comp, 106.2, 126.0, 273.0, ry - 8.0, 289.0, ry + 8.0, "SelectorLug_Rear", op="join")
            rect_z(app, comp, 104.5, 106.5, 247.0, ry - 7.0, 273.0, ry + 7.0, "FingerClearFlat", op="cut")
        save(doc, path, pn, "%s: C-yoke engages sleeve groove D84x8 (yoke ID %.1f, OD %.0f, width %.1f, 300deg capture), D12.2 rail bore, arm to rail at Y=%.0f Z=%.0f. 42CrMo4." % (desc, 2 * rin, 2 * rout, thk, ry, P.RAIL_Z), "forks", "fork_" + key, desc + " S5M")
    # reverse fork: idler groove center at neutral X=472, Y=-93.85, Z=57.855, groove D45
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-138_Fork_Reverse.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    hy, hz = P.IDLER_Y, P.IDLER_Z
    ry = 45.0
    # Rev A.2: two-segment arm routed ABOVE reverse output gear tip circle (R82.25 around Y=0,Z=0)
    def bar(p1, p2, hw=6.5):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy); nx, ny = -dy / L * hw, dx / L * hw
        return [(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny), (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)]
    pA, pB, pC = (-74.5, 79.5), (-35.0, 96.0), (ry, P.RAIL_Z)
    build_fork(app, comp, 472.0, ry, hy, hz, 22.8, 27.8, 7.6, bar(pA, pB), name="Fork_R")
    poly_x(app, comp, 472.0 - 3.8, 7.6, bar(pB, pC), "Fork_R_Arm2", op="join")
    circ_x(app, comp, 472.0 - 14.2, 28.4, ry, P.RAIL_Z, 12.2, "Fork_R_RailBore2", op="cut")
    save(doc, path, "S5M-138", "Reverse idler shift fork: C-yoke ID45.6/OD68 x 7.6 wide engages idler D45x8 groove at neutral X=472, Y=-93.85, Z=57.86; D12.2 bore on reverse rail at Y=45 Z=100; arm 152 mm to clear 5th/reverse planes; travel -49 mm. 42CrMo4.", "forks", "fork_R", "Reverse Shift Fork S5M-138")


# ---------------------------------------------------------------- lever / housing / gate / misc
def build_lever():
    # Shift lever S5M-139: global frame, neutral vertical at X=260, Y=0; pivot ball z=180, knob top z=330, tip z=104
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-139_Shift_Lever.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    cyl_z(app, comp, 260.0, 0.0, 111.0, 169.5, 9.0, "Lever_LowerRod_D9", op="new")  # Rev A.4: D9 lower rod ends in the pivot sphere and on top of the separate selector finger block (clears D26 pivot seat lip when tilted)
    # Rev A.4: 32-slice spherical envelope R14 centred (260,0,181) (replaces cylindrical D28 envelope; seats on tower D25.6 shoulder)
    NS = 32; hz = 28.0 / NS
    for k in range(NS):
        z0 = 167.0 + k * hz; z1 = z0 + hz; zm = 0.5 * (z0 + z1)
        rr = math.sqrt(max(0.0, 14.0 ** 2 - (zm - 181.0) ** 2))
        cyl_z(app, comp, 260.0, 0.0, z0 - (0.005 if k > 0 else 0.0), z1 + (0.005 if k < NS - 1 else 0.0), 2.0 * rr, "PivotBall_Slice_%02d" % (k + 1), op="join")
    cyl_z(app, comp, 260.0, 0.0, 194.0, 316.0, 14.0, "Lever_UpperRod_D14", op="join")
    cyl_z(app, comp, 260.0, 0.0, 316.0, 346.0, 36.0, "Lever_Knob_D36", op="join")
    save(doc, path, "S5M-139", "Gear shift lever (Rev A.4): D9 lower rod Z 111.0..169.5 (top merges into pivot sphere, bottom ends on selector finger top face at neutral), spherical pivot ball R14 centred (260,0,181) (32-slice envelope) seated over tower D26 seat lip at Z=175.3, upper rod D14 to knob D36 Z 316..346; 42CrMo4.", "forks", "shift_lever", "Shift Lever S5M-139")

    # Shift lever housing S5M-140: tower on upper cover, X 200..320, Y -70..70, Z 122..242, bore/pocket, gate plate seat
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-140_Shift_Lever_Housing.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    rect_z(app, comp, 128.0, 242.0, 200.0, -70.0, 320.0, 70.0, "Housing_Tower_Block", op="new")
    # Rev A.4: hollow selector tower: lower chamber for lever finger sweep, integral pivot diaphragm with D25.6 seat lip + D52 relief, D44 pivot pocket above
    rect_z(app, comp, 128.0, 170.0, 221.0, -62.0, 299.0, 62.0, "Selector_LowerChamber", op="cut")
    cyl_z(app, comp, 260.0, 0.0, 160.0, 172.6, 52.0, "Pivot_Relief_D52", op="cut")
    cyl_z(app, comp, 260.0, 0.0, 172.5, 175.4, 26.0, "Pivot_SeatLip_D26", op="cut")
    rect_z(app, comp, 175.3, 242.5, 221.0, -62.0, 299.0, 62.0, "Selector_UpperChamber", op="cut")
    for i, (bx, by) in enumerate([(208, -62), (312, -62), (312, 62), (208, 62)]):
        cyl_z(app, comp, bx, by, 127.5, 242.5, 9.0, "MountBoltHole_%d_D9" % (i + 1), op="cut")
    save(doc, path, "S5M-140", "Shift lever housing tower (Rev A.4): 120x140x114 (Z 128..242) seated on upper cover; hollow two-level selector chamber X 221..299 Y -62..62 (lower sweep Z 128..170, upper swing Z 175.3..242.5) separated by an integral pivot diaphragm Z 170..175.3 with D26 seat lip at Z 175.3 (nominal contact circle, 0.2 mm modeled clearance to the R14 ball envelope) (ball D28 centre Z 181 rests on the shoulder) and D52 relief below; 4x D9 through mounting holes (M8x140 S5M-420 into tapped cover bosses); AlSi10Mg.", "housing", "lever_housing", "Shift Lever Housing S5M-140")

    # Gate plate S5M-141: X 190..330, Y -75..75, Z 242..248 with 4 H-gate slots
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-141_Gate_Plate.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    rect_z(app, comp, 242.0, 248.0, 190.0, -75.0, 330.0, 75.0, "GatePlate_140x150x6", op="new")
    # Rev A.4: slots computed from lever pivot (260,0,181), lower arm 72.5, gate plane Z 245 (slot Y = -Y_tip*64/(72.5*u_z), X = 260 + dX*64/(72.5*u_z))
    for gname, yc, xa, xb, yh in [("1_2", 51.0, 241.5, 278.5, 12.0), ("3_4", 13.6, 243.5, 276.5, 8.5), ("5", -13.6, 243.5, 276.5, 8.5), ("R", -51.3, 251.5, 283.0, 12.5)]:
        rect_z(app, comp, 241.5, 248.5, xa, yc - yh, xb, yc + yh, "GateSlot_" + gname, op="cut")
    rect_z(app, comp, 241.5, 248.5, 252.0, -62.0, 268.0, 62.0, "GateSlot_NeutralCross", op="cut")
    circ_y(app, comp, -75.2, 11.6, 260.0, 245.5, 12.4, "LockoutBore_D12.4", op="cut")
    for i, (bx, by) in enumerate([(208, -62), (312, -62), (312, 62), (208, 62)]):
        cyl_z(app, comp, bx, by, 241.5, 248.5, 9.0, "GateBoltHole_%d_D9" % (i + 1), op="cut")
    save(doc, path, "S5M-141", "H-pattern gate plate 140x150x6 (Rev A.4): slots in lever kinematics - 1/2 gate Y=+51.0 half-width 12.0 X 241.5..278.5, 3/4 Y=+13.6 half-width 8.5 X 243.5..276.5, 5th Y=-13.6 half-width 8.5 X 243.5..276.5, Reverse input gate Y=-51.3 half-width 12.5 X 251.5..283.0 (12.3 mm relay input stroke); widths cover rod projection through the 6 mm plate thickness; neutral cross channel X 252..268 Y -62..62; D12.4 lockout plunger bore at X=260, Z=245.5 from Y=-75 into reverse gate; 4x D9 mounting holes on 208/312 x +/-62; 40Cr steel plate.", "forks", "gate_plate", "Gate Plate S5M-141")

    # Selector finger S5M-142: block at lever tip (tip shoe)
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-142_Selector_Finger.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    rect_z(app, comp, 106.0, 111.0, 247.2, -6.0, 272.8, 6.0, "Finger_Shoe_25.6x12x5", op="new")
    save(doc, path, "S5M-142", "Selector finger block (Rev A.4): 25.6 x 12 x 5 (X 247.2..272.8, Y +/-6, Z 106.0..111.0, centre at radial 72.5 below pivot = Z 108.5) attached under lever lower rod end; 0.2 mm clearance to selector lug pocket faces (X 247/273), 2 mm to lug sides (Y +/-8), corner clearance to rail top flat verified by rig sweep; engages two-lug yokes for +/-8.8 mm rail travel; 42CrMo4 hardened.", "forks", "selector_finger", "Selector Finger S5M-142")

    # Detent ball S5M-143: D8x7.2 cylindrical equivalent with chamfers (simplified sphere)
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-143_Detent_Ball.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 7.2, 8.0, op="join", name="DetentBall_D8_Envelope")
    save(doc, path, "S5M-143", "Detent ball D8, GCr15 hardened (simplified envelope: D8 x 7.2 cylinder, 2x 45deg ends; NOT FOR MANUFACTURE drawing envelope).", "fasteners", "detent_ball", "Detent Ball S5M-143")

    # Detent spring S5M-144: simplified coil envelope D6 x 12
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-144_Detent_Spring.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 12.0, 6.0, op="join", name="DetentSpring_Envelope_D6x12")
    T.circle_feature(app, comp, -0.1, 12.1, 4.4, op="cut", name="Spring_Bore_Envelope")  # modeled tube envelope
    doc.Close(True)
    # rebuild hollow tube by keeping simple cylinder (cut through a solid cylinder along full length leaves a thin tube)
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 12.0, 6.0, op="join", name="DetentSpring_Envelope_D6x12")
    save(doc, path, "S5M-144", "Detent compression spring D6 x 12 free length, spring steel (SIMPLIFIED ENVELOPE; actual coil not modelled).", "fasteners", "detent_spring", "Detent Spring S5M-144")

    # Interlock pin S5M-145: D6 x 22
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-145_Interlock_Pin.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 22.0, 6.0, op="join", name="InterlockPin_D6x22")
    save(doc, path, "S5M-145", "Shift rail interlock pin D6 x 22, hardened steel (prevents simultaneous engagement of two rails).", "fasteners", "interlock_pin", "Interlock Pin S5M-145")

    # Reverse lockout plunger S5M-146: D8 x 26 body + D12 x 5 head
    path = os.path.join(ROOT, "07_Shift_Selector", "S5M-146_Reverse_Lockout_Plunger.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 5.0, 12.0, op="join", name="Lockout_Head_D12x5")
    T.circle_feature(app, comp, 5.0, 31.0, 8.0, op="join", name="Lockout_Plunger_D8x26")
    save(doc, path, "S5M-146", "Reverse lockout spring plunger: head D12x5 + body D8x26, hardened steel; must be pushed against its spring to enter reverse gate.", "fasteners", "lockout_plunger", "Reverse Lockout Plunger S5M-146")


def build_flange():
    # Output flange S5M-177: plate D110 x 12 with 4x D10.5 holes on PCD 75, spigot D60 x 10, hub D50 with D35 bore + 8 lugs
    path = os.path.join(ROOT, "09_Housing", "S5M-177_Output_Flange.ipt")
    T.close_if_open(app, path); doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, 0.0, 12.0, 110.0, op="join", name="Flange_Plate_D110x12")
    T.circle_feature(app, comp, 12.0, 22.0, 60.0, op="join", name="Flange_Spigot_D60x10")
    # 4 bolt holes on PCD 75 at 45,135,225,315 deg: individual cuts
    for i, ang in enumerate((45.0, 135.0, 225.0, 315.0)):
        a = math.radians(ang); cx, cy = 37.5 * math.cos(a), 37.5 * math.sin(a)
        cyl_z(app, comp, cx, cy, -0.5, 22.5, 10.5, "Flange_BoltHole_%d_D10.5" % (i + 1), op="cut")
    # central bore D35 through + spline lugs 8x
    T.circle_feature(app, comp, -0.5, 22.5, 35.0, op="cut", name="Flange_Bore_D35")
    # lugs built in local XY centered origin (pattern around Z)
    # lugs r 14.8..18.0, width 5.6, angle0 22.5 (match shaft slots at 22.5 deg)
    sk = T.sketch_z(comp, 0.0, "FlangeSplineLugs_sk")
    a = math.radians(22.5); ca, sa = math.cos(a), math.sin(a)
    pts0 = [(14.8, -2.8), (18.5, -2.8), (18.5, 2.8), (14.8, 2.8)]
    pts = [(x * ca - y * sa, x * sa + y * ca) for x, y in pts0]
    f = sk.SketchLines.AddByTwoPoints(T.pt2(app, *pts[0]), T.pt2(app, *pts[1]))
    l2 = sk.SketchLines.AddByTwoPoints(f.EndSketchPoint, T.pt2(app, *pts[2]))
    l3 = sk.SketchLines.AddByTwoPoints(l2.EndSketchPoint, T.pt2(app, *pts[3]))
    sk.SketchLines.AddByTwoPoints(l3.EndSketchPoint, f.StartSketchPoint)
    feat = T.extrude(app, comp, sk, 22.0, op="join", direction="positive", name="Flange_SplineLug_1")
    T.circ_pattern(app, comp, feat, 8, name="Flange_SplineLugs_8x")
    save(doc, path, "S5M-177", "Output companion flange: D110 x12 plate, 4x D10.5 holes on PCD75 (driveline interface), D60 spigot, D35 bore with 8 spline lugs + M10x35 retaining bolts. 42CrMo4.", "shafts", "output_flange", "Output Flange S5M-177")


try:
    if "rev" in ONLY:
        build_rev()
    if "rails" in ONLY:
        build_rails()
    if "forks" in ONLY:
        build_forks()
    if "lever" in ONLY:
        build_lever()
    if "flange" in ONLY:
        build_flange()
    print("SELECTOR_PARTS_OK", list(RESULTS.keys()))
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False

