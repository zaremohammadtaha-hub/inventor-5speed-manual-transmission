# -*- coding: utf-8 -*-
"""Generate the S5M drawing package (IDW + PDF + check manifest) from live Inventor models.
Run inside Inventor: TMT_DRAW_KEYS=['D05'] ; exec(open(...).read(), globals())
Views are true Inventor projections; overall dimensions are added from real drawing curves and checked.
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
from inv_helpers import cast, new_drawing, export_file
C = T.C
DRAW_DIR = os.path.join(ROOT, "12_Drawings"); os.makedirs(DRAW_DIR, exist_ok=True)
TEMPLATE = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\en-US\Metric\ISO.idw"
ONLY = globals().get("TMT_DRAW_KEYS", None)
app.SilentOperation = True

HL = C.kHiddenLineDrawingViewStyle
HLR = C.kHiddenLineRemovedDrawingViewStyle
SH = C.kShadedDrawingViewStyle
ORI = {"top": C.kTopViewOrientation, "right": C.kRightViewOrientation, "front": C.kDefaultViewOrientation,
       "iso": C.kIsoTopRightViewOrientation, "iso2": C.kIsoTopLeftViewOrientation}


def fp(folder, name):
    return os.path.join(ROOT, folder, name)


def part_bbox(mdoc):
    rb = mdoc.ComponentDefinition.RangeBox
    return ((rb.MaxPoint.X - rb.MinPoint.X) * 10, (rb.MaxPoint.Y - rb.MinPoint.Y) * 10, (rb.MaxPoint.Z - rb.MinPoint.Z) * 10)


def part_info(mdoc):
    comp = mdoc.ComponentDefinition
    bb = part_bbox(mdoc)
    try:
        vol = comp.MassProperties.Volume
    except Exception:
        vol = 0
    try:
        mass = comp.MassProperties.Mass
    except Exception:
        mass = 0
    return bb, vol, mass


def note(sheet, x, y, text, size=None):
    gn = sheet.DrawingNotes.GeneralNotes
    if size:
        gn.AddFitted(app.TransientGeometry.CreatePoint2d(x, y), "<StyleOverride FontSize='%s'>%s</StyleOverride>" % (size, text))
    else:
        gn.AddFitted(app.TransientGeometry.CreatePoint2d(x, y), text)


def add_view(sheet, mdoc, cx, cy, scale, orient, style, settle=0.7):
    try:
        v = sheet.DrawingViews.AddBaseView(mdoc, app.TransientGeometry.CreatePoint2d(cx, cy), scale, ORI[orient], style, "", None, None)
        time.sleep(settle)
        return v
    except Exception as e:
        print("  VIEW FAIL", orient, str(e)[:120])
        return None


def dims_overall(sheet, view, tag_prefix, manifest, exp_lr=None, exp_v=None):
    """Add real horizontal + vertical overall dimensions from the view curves; verify against expected model extents."""
    try:
        recs = []
        for c in view.DrawingCurves:
            try:
                sp, ep = c.StartPoint, c.EndPoint
                if sp is not None and ep is not None:
                    recs.append((c, sp, ep))
            except Exception:
                pass
        if not recs:
            return []
        scale = view.Scale
        # horizontal
        mn = min(recs, key=lambda t: min(t[1].X, t[2].X)); mx = max(recs, key=lambda t: max(t[1].X, t[2].X))
        def intent_at(rec, use_max_x):
            c, sp, ep = rec
            if (sp.X >= ep.X) == use_max_x and abs(sp.X - ep.X) > 1e-6:
                return sheet.CreateGeometryIntent(c, C.kStartPointIntent)
            if (ep.X >= sp.X) == use_max_x and abs(sp.X - ep.X) > 1e-6:
                return sheet.CreateGeometryIntent(c, C.kEndPointIntent)
            return sheet.CreateGeometryIntent(c, C.kStartPointIntent)
        ymin = min(min(t[1].Y, t[2].Y) for t in recs); ymax = max(max(t[1].Y, t[2].Y) for t in recs)
        xmin = min(min(t[1].X, t[2].X) for t in recs); xmax = max(max(t[1].X, t[2].X) for t in recs)
        gd = sheet.DrawingDimensions.GeneralDimensions
        made = []
        try:
            i1 = intent_at(mn, False); i2 = intent_at(mx, True)
            dm = gd.AddLinear(app.TransientGeometry.CreatePoint2d((xmin + xmax) / 2.0, ymin - 1.1), i1, i2, 60162)
            try: dm.Precision = 41729
            except Exception: pass
            val = dm.ModelValue * 10.0
            exp = float(exp_lr) if exp_lr is not None else view.Width * 10.0 / scale
            ok = abs(val - exp) <= max(0.5, 0.025 * exp)
            rec = {"tag": tag_prefix + "_L", "kind": "horizontal", "model_mm": round(val, 3), "expected_mm": round(exp, 2), "ok": bool(ok)}
            manifest.append(rec); made.append(rec)
        except Exception as e:
            manifest.append({"tag": tag_prefix + "_L", "ok": False, "note": str(e)[:90]})
        # vertical
        try:
            mnv = min(recs, key=lambda t: min(t[1].Y, t[2].Y)); mxv = max(recs, key=lambda t: max(t[1].Y, t[2].Y))
            def intent_y(rec, use_max_y):
                c, sp, ep = rec
                if (sp.Y >= ep.Y) == use_max_y and abs(sp.Y - ep.Y) > 1e-6:
                    return sheet.CreateGeometryIntent(c, C.kStartPointIntent)
                if (ep.Y >= sp.Y) == use_max_y and abs(sp.Y - ep.Y) > 1e-6:
                    return sheet.CreateGeometryIntent(c, C.kEndPointIntent)
                return sheet.CreateGeometryIntent(c, C.kStartPointIntent)
            i1 = intent_y(mnv, False); i2 = intent_y(mxv, True)
            dm = gd.AddLinear(app.TransientGeometry.CreatePoint2d(xmax + 1.0, (ymin + ymax) / 2.0), i1, i2, 60163)
            try: dm.Precision = 41729
            except Exception: pass
            val = dm.ModelValue * 10.0
            exp = float(exp_v) if exp_v is not None else view.Height * 10.0 / scale
            ok = abs(val - exp) <= max(0.5, 0.025 * exp)
            rec = {"tag": tag_prefix + "_H", "kind": "vertical", "model_mm": round(val, 3), "expected_mm": round(exp, 2), "ok": bool(ok)}
            manifest.append(rec); made.append(rec)
        except Exception as e:
            manifest.append({"tag": tag_prefix + "_H", "ok": False, "note": str(e)[:90]})
        return made
    except Exception as e:
        manifest.append({"tag": tag_prefix, "ok": False, "note": "dims err " + str(e)[:90]})
        return []


def gear_note_lines(key):
    g = P.GEARS[key]
    d = GMD[key] if key in GMD else None
    if d is None:
        return []
    return ["z = %d, mn = %.2f, mt = %.4f, alpha_n = %.0f deg, beta = %.0f deg, hand = %s" % (g["z"], g["mn"], d["mt"], g["alpha_n_deg"], g["beta_deg"], g["hand"]),
            "d = %.2f, da = %.2f, df = %.2f, db = %.2f, b = %.0f, x = %.2f, jn = %.2f mm" % (d["d"], d["da"], d["df"], d["db"], g["b"], g.get("x", 0.0), P.BACKLASH_NORMAL)]


def tmt_gear_dims():
    out = {}
    for k, g in P.GEARS.items():
        mn = g["mn"]; z = g["z"]; be = math.radians(g["beta_deg"]); an = math.radians(g["alpha_n_deg"]); x = g.get("x", 0.0)
        mt = mn / math.cos(be); at = math.atan(math.tan(an) / math.cos(be)); dd = mt * z
        out[k] = dict(mt=mt, d=dd, da=dd + 2 * mn * (1 + x), df=dd - 2 * mn * (1.25 - x), db=dd * math.cos(at))
    return out


GMD = tmt_gear_dims()


def build_drawing(spec):
    key = spec["key"]; base = "S5M-%s_%s" % (key, spec["name"])
    idw = os.path.join(DRAW_DIR, base + ".idw"); pdf = os.path.join(DRAW_DIR, base + ".pdf"); man_path = os.path.join(DRAW_DIR, base + ".dims.json")
    manifest = {"drawing": base, "views": [], "dims": []}
    docs = {}
    try:
        T.close_all(app)
        # open models
        for dk, (folder, fn) in spec["docs"].items():
            path = fp(folder, fn)
            d = app.Documents.Open(path, True)
            docs[dk] = cast(d, "AssemblyDocument" if fn.lower().endswith(".iam") else "PartDocument")
        d = new_drawing(app, TEMPLATE)
        d.Activate()
        s = d.Sheets.Item(1)
        # iProps
        for psn, pairs in (("Inventor Summary Information", {"Title": spec["title"], "Author": "S5M Engineering / Autodesk Inventor 2027", "Revision Number": "A", "Comments": spec.get("desc", "")}),
                           ("Design Tracking Properties", {"Part Number": spec.get("partno", "S5M-" + key), "Description": spec.get("desc", "")})):
            try:
                ps = d.PropertySets.Item(psn)
                for k, v in pairs.items():
                    try: ps.Item(k).Value = v
                    except Exception: pass
            except Exception:
                pass
        time.sleep(0.4)
        # header
        try:
            note(s, 2.2, 28.35, spec["title"], 0.46)
            note(s, 2.2, 27.75, spec.get("subtitle", spec.get("desc", "")), 0.25)
        except Exception as e:
            print("  header warn", str(e)[:80])
        # views
        for vs in spec["views"]:
            mdoc = docs[vs["doc"]]
            v = add_view(s, mdoc, vs["cx"], vs["cy"], vs["scale"], vs["orient"], vs.get("style", HLR))
            if v is None:
                continue
            rec = {"doc": vs["doc"], "orient": vs["orient"], "scale": vs["scale"], "width_cm": round(v.Width, 2), "height_cm": round(v.Height, 2)}
            manifest["views"].append(rec)
            if vs.get("dims"):
                dims_overall(s, v, vs.get("tag", vs["orient"]), manifest["dims"], vs.get("exp_lr"), vs.get("exp_v"))
        # notes
        y = spec.get("notes_y", 9.2)
        for line in spec.get("notes", []):
            try:
                note(s, spec.get("notes_x", 2.2), y, line, spec.get("note_size", 0.25))
            except Exception as e:
                print("  note warn", str(e)[:80])
            nl = line.count("\n") + 1
            y -= spec.get("line_step", 0.42) * nl
        time.sleep(0.4)
        d.SaveAs(idw, False)
        try:
            export_file(app, d, pdf)
        except Exception as e:
            print("  PDF export warn", str(e)[:100])
        manifest["idw"] = idw; manifest["pdf"] = pdf
        manifest["dims_ok"] = all(x.get("ok") for x in manifest["dims"]) if manifest["dims"] else None
        json.dump(manifest, open(man_path, "w"), indent=1)
        print("DRAWING", base, "views", len(manifest["views"]), "dims", [(x["tag"], x.get("model_mm"), x.get("ok")) for x in manifest["dims"]])
        d.Close(True)
        for dk, md in docs.items():
            try: md.Close(True)
            except Exception: pass
    except Exception:
        traceback.print_exc()
        try: json.dump(manifest, open(man_path, "w"), indent=1)
        except Exception: pass
        try: T.close_all(app)
        except Exception: pass


def std_part_spec(key, name, title, partno, desc, folder, fn, material_line, gear_keys=None, extra_notes=None, orient="shaft"):
    """Create a standard 1-part drawing spec with 3 views + dims."""
    # We need bbox from file? compute scale in a pre-step with known dimensions via tmt docs -> open? Use nominal heuristic from filename after open; here use fixed views with scale computed at build time.
    return dict(key=key, name=name, title=title, partno=partno, desc=desc, docs={"main": (folder, fn)},
                views="AUTO", material_line=material_line, gear_keys=gear_keys or [], extra_notes=extra_notes or [], orient=orient)


# ------------------------------------------------------------------ specs builder (needs model bbox -> compute in builder)
def make_specs():
    specs = []

    def auto_part(key, name, title, partno, desc, folder, fn, mat_line, gear_keys=None, extra=None, assembly=False, orient_mode="shaft", shaded=False):
        specs.append(dict(kind="auto", key=key, name=name, title=title, partno=partno, desc=desc, docs={"main": (folder, fn)},
                          material_line=mat_line, gear_keys=gear_keys or [], extra_notes=extra or [], assembly=assembly, orient_mode=orient_mode, shaded=shaded))

    auto_part("D05", "Input_Shaft", "INPUT SHAFT - S5M-101", "S5M-101", "Input shaft with integral z26 RH helical gear, clutch spline, D35 journals, 4th-direct dog ring", "01_Input_Shaft", "S5M-101_Input_Shaft.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC, journals ground", ["input_26"])
    auto_part("D06", "Countershaft", "COUNTERSHAFT GEAR CLUSTER - S5M-102", "S5M-102", "Integral countershaft: z42 input-driven, z37 3rd, z30 2nd, z21 1st, z45 5th (LH helical), z20 reverse pinion (spur)", "02_Countershaft", "S5M-102_Countershaft_Cluster.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC", ["cs_42", "cs_3", "cs_2", "cs_1", "cs_5", "rev_cs"], shaded=True)
    auto_part("D07", "Output_Shaft", "OUTPUT SHAFT - S5M-103", "S5M-103", "Output shaft: D20 pilot, D40 gear seats, 3x D46 8-lug sync hub seats, D40 rear bearing journal, D38 seal journal, D35 8-spline output", "03_Output_Shaft", "S5M-103_Output_Shaft.ipt", "42CrMo4 quenched & tempered 28-32 HRC, journals ground", None)
    auto_part("D08", "Gear_Pair_1st", "1ST GEAR PAIR - OUTPUT GEAR z47 / CS GEAR z21 (S5M-113)", "S5M-113", "1st gear free on output shaft: z47 RH helical, 24-tooth dog ring, cone neck, bore D48", "04_Gear_Sets", "S5M-113_Gear_1st_Output.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC", ["out_1", "cs_1"], shaded=True)
    auto_part("D09", "Gear_Pair_2nd", "2ND GEAR PAIR - OUTPUT GEAR z38 / CS GEAR z30 (S5M-112)", "S5M-112", "2nd gear free on output shaft: z38 RH helical, 24-tooth dog ring, cone neck, bore D48", "04_Gear_Sets", "S5M-112_Gear_2nd_Output.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC", ["out_2", "cs_2"], shaded=True)
    auto_part("D10", "Gear_Pair_3rd", "3RD GEAR PAIR - OUTPUT GEAR z31 / CS GEAR z37 (S5M-111)", "S5M-111", "3rd gear free on output shaft: z31 RH helical, 24-tooth dog ring, cone neck, bore D48", "04_Gear_Sets", "S5M-111_Gear_3rd_Output.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC", ["out_3", "cs_3"], shaded=True)
    auto_part("D11", "Gear_Pair_5th", "5TH GEAR PAIR - OUTPUT GEAR z23 / CS GEAR z45 (S5M-114)", "S5M-114", "5th gear free on output shaft: z23 RH helical, 24-tooth dog ring, cone neck, bore D48", "04_Gear_Sets", "S5M-114_Gear_5th_Output.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC", ["out_5", "cs_5"], shaded=True)
    auto_part("D12", "Reverse_Gear_Train", "REVERSE GEAR TRAIN - OUTPUT GEAR z45 / CS z20 / IDLER z18 (S5M-115)", "S5M-115", "Reverse driven gear z45 spur m3.5 alpha25 fixed to output shaft (8 spline lugs); mating CS pinion z20 and idler z18 on triangle centres 66.5/110.25; ratio -3.6346", "04_Gear_Sets", "S5M-115_Gear_Reverse_Output.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC (intermittent duty)", ["rev_out", "rev_cs", "rev_idler"], shaded=True)
    auto_part("D13", "Reverse_Idler", "REVERSE IDLER GEAR z18 - S5M-121", "S5M-121", "Reverse idler gear z18 spur m3.5 alpha25, bore D33 for needle K25x33x20, D56 hub with D45x8 fork groove, axial sliding travel 49 mm", "06_Reverse_Mechanism", "S5M-121_Reverse_Idler.ipt", "18CrNiMo7-6 case-carburized, 58-62 HRC", ["rev_idler"], shaded=True)
    auto_part("D14", "Sync_Hub", "SYNCHRONIZER HUB - S5M-161 (QTY 3)", "S5M-161", "Synchronizer hub: 24-tooth dog hub OD80 / root 72, D46 bore with 8 spline lugs, 3 widened strut slots, axial width 22", "05_Synchronizers", "S5M-161_Sync_Hub.ipt", "16MnCr5 case-carburized 58-62 HRC", None)
    auto_part("D15", "Sync_Sleeve", "SYNCHRONIZER SLIDING SLEEVE - S5M-162 (QTY 3)", "S5M-162", "Synchronizer sliding sleeve: OD92, fork groove D84x8, bore D80.8, 24 internal dog lugs (width 5.1), axial width 32, travel +/-8.8", "05_Synchronizers", "S5M-162_Sync_Sleeve.ipt", "16MnCr5 case-carburized 58-62 HRC", None)
    auto_part("D16", "Shift_Forks", "SHIFT FORK 1/2 - S5M-132", "S5M-132", "1st/2nd shift fork: C-yoke ID84.6 / OD104 x 7.6 engages sleeve groove, D12.2 rail bore, arm to rail at Y=-45 Z=100", "07_Shift_Selector", "S5M-132_Fork_1_2.ipt", "42CrMo4 quenched & tempered, contact pads 50-55 HRC", None, orient_mode="global")
    auto_part("D17", "Selector_Rails", "SHIFT RAIL 1/2 - S5M-131", "S5M-131", "1st/2nd shift rail: D12 ground rail L=500, shift lug 26x16x9 at X=260, travel +/-8.8; 4-rail H-pattern (1/2, 3/4, 5th, Reverse w/ lockout)", "07_Shift_Selector", "S5M-131_Rail_1_2.ipt", "42CrMo4 induction hardened 55 HRC, ground", None, orient_mode="global")
    auto_part("D03", "Lower_Casing", "LOWER GEARBOX CASING - S5M-171", "S5M-171", "Lower casing (Rev A.3): split at shaft-centre plane, 7 mm walls, flange 12x16, 24 tapped M8 flange holes in D16 cast bosses (16.4 mm engagement), 4 dowel holes, front retainer and rear cover tapped holes (3+3), bearing half-bores 7207/30207/30208 with local relief, rail bores, sump, D30 drain inner boss + D30 level outer boss, drain/level M18; idler rib removed (Rev A.2)", "09_Housing", "S5M-171_Lower_Casing.ipt", "AlSi10Mg cast aluminium, T6, machined sealing face", None, orient_mode="global")
    auto_part("D04", "Upper_Cover", "UPPER COVER - S5M-172", "S5M-172", "Upper cover (Rev A.3): bearing half-bores with local relief, 4 rail bores, reverse idler rear support pad/boss + D74 parking pocket + D46.2 washer recess, 24 flange holes with D16.4 washer spot-faces, 100x70 inspection opening with 6 tapped M8 holes in D16 bosses (M8x25), breather M12 in D22 boss, oil fill M18 in D26 boss, lever housing 4x tapped M8 in D16 bosses (M8x140), front/rear retainer taps, external ribs", "09_Housing", "S5M-172_Upper_Cover.ipt", "AlSi10Mg cast aluminium, T6, machined sealing face", None, orient_mode="global")

    # special: assembly GA drawing
    specs.append(dict(kind="assembly_ga", key="D01", name="Transmission_Assembly", title="5-SPEED MANUAL TRANSMISSION - GENERAL ASSEMBLY", partno="S5M-000",
                      desc="Complete three-shaft 5-speed + reverse manual transmission assembly (60 occurrences, 167 constraints); ratios 3.615/2.046/1.353/1.000/0.826/-3.635",
                      docs={"main": ("11_Main_Assembly", "5Speed_Manual_Transmission.iam")}))
    # special: selector assembly 308
    auto_part("D18", "Gear_Selector_Assembly", "GEAR SELECTOR ASSEMBLY - S5M-308", "S5M-308", "Shift selector assembly: 4 rails, 4 forks, shift lever + tower, H-gate plate, selector finger, detent balls/springs, interlock pins, reverse lockout plunger", "10_Subassemblies", "S5M-308_Shift_Selector_Assembly.iam", "Steel 42CrMo4 / 16MnCr5, AlSi10Mg tower, hardened pins", None, assembly=True, orient_mode="global")
    # special: bearing support details
    auto_part("D19", "Bearing_Support_Details", "BEARING SUPPORT & RETAINERS - S5M-309 / S5M-173 / S5M-174", "S5M-309", "Bearing & support assembly plus front bearing retainer S5M-173 and rear bearing cover S5M-174; bearings 7207, 30207x2, 30208, needle cages, seals 35x52x7 / 38x62x8", "10_Subassemblies", "S5M-309_Bearing_Support_Assembly.iam", "Bearings: 100Cr6 (purchased envelopes); retainers: AlSi10Mg; seals: NBR", None, assembly=True, orient_mode="global")
    # special: exploded / internal layout display drawing (uses work display assembly if exists)
    specs.append(dict(kind="exploded", key="D02", name="Exploded_Internal_Layout", title="INTERNAL LAYOUT & EXPLODED VIEW", partno="S5M-000",
                      desc="Internal layout of the 3-shaft 5-speed + reverse transmission (presentation assembly with upper cover & selector tower hidden) and exploded key components layout",
                      docs={"main": ("work", "Internal_Display.iam")} if os.path.isfile(fp("work", "Internal_Display.iam")) else {"main": ("11_Main_Assembly", "5Speed_Manual_Transmission.iam")}))
    return specs


def build_auto(spec):
    # first pass: compute bbox to choose layout/scale; we need the model open - open inside build_drawing; here compute scale heuristics by opening a temp doc? Simpler: open doc, measure, close, create spec views, call build_drawing.
    folder, fn = spec["docs"]["main"]
    path = fp(folder, fn)
    T.close_all(app)
    md = app.Documents.Open(path, True)
    if fn.lower().endswith(".iam"):
        mdl = cast(md, "AssemblyDocument")
        bb = part_bbox(mdl); vol = 0; mass = 0
    else:
        mdl = cast(md, "PartDocument"); bb, vol, mass = part_info(mdl)
    # gather sub-doc info for notes
    extra_docs = spec.get("extra_docs", [])
    md.Close(True)
    T.close_all(app)
    mode = spec.get("orient_mode", "shaft")
    shaded = bool(spec.get("shaded", False))
    if mode == "shaft":
        L, D = bb[2], max(bb[0], bb[1])   # axis = local Z (length), diameter = X/Y
        s = min(1.0, 14.0 / (L / 10.0), 8.2 / (D / 10.0))
        s = max(0.1, min(1.0, math.floor(s * 20) / 20.0))  # round down to 0.05
        if shaded:
            views = [
                dict(doc="main", cx=10.5, cy=20.5, scale=s, orient="right", style=SH, dims=False, tag="SIDE", exp_lr=L, exp_v=D),
                dict(doc="main", cx=30.5, cy=21.5, scale=s, orient="front", style=SH, dims=False, tag="END"),
                dict(doc="main", cx=32.5, cy=10.0, scale=min(s, 0.5), orient="iso", style=SH, dims=False, tag="ISO"),
            ]
            notes_y = 9.6
        else:
            views = [
                dict(doc="main", cx=11.5, cy=20.5, scale=s, orient="right", style=HLR, dims=True, tag="SIDE", exp_lr=L, exp_v=D),
                dict(doc="main", cx=33.0, cy=21.5, scale=s, orient="front", style=HL, dims=False, tag="END"),
                dict(doc="main", cx=33.0, cy=11.0, scale=min(s, 0.55), orient="iso", style=SH, dims=False, tag="ISO"),
            ]
            notes_y = 9.8
        right_block_x = 24.0
    else:
        X, Y, Z = bb
        s = min(1.0, 14.5 / (X / 10.0), 8.0 / (Z / 10.0), 9.5 / (Y / 10.0))
        s = max(0.08, min(1.0, math.floor(s * 25) / 25.0))
        views = [
            dict(doc="main", cx=9.5, cy=22.2, scale=s, orient="top", style=HLR, dims=True, tag="FRONT_XZ", exp_lr=X, exp_v=Z),
            dict(doc="main", cx=9.5, cy=13.0, scale=s, orient="front", style=HLR, dims=True, tag="TOP_XY", exp_lr=X, exp_v=Y),
            dict(doc="main", cx=21.8, cy=21.5, scale=s, orient="right", style=HLR, dims=False, tag="SIDE_YZ"),
            dict(doc="main", cx=33.0, cy=20.5, scale=min(s * 1.1, 0.5), orient="iso", style=SH, dims=False, tag="ISO"),
        ]
        notes_y = 7.1
        right_block_x = 23.5
    # notes text
    mat = spec.get("material_line", "")
    notes = []
    notes.append("PART NO: %s   |   MATERIAL: %s" % (spec.get("partno", "S5M"), mat))
    notes.append("MODEL BBOX (L x W x H): %.1f x %.1f x %.1f mm   |   VOLUME: %.0f cm3" % (bb[0], bb[1], bb[2], vol))
    if mass:
        notes.append("MODEL MASS: %.2f kg (library material mapping; spec grade per note above)" % mass)
    if spec.get("gear_keys"):
        notes.append("GEAR DATA (INVOLUTE, ISO 21771 / ISO 53):")
        for gk in spec["gear_keys"]:
            notes += gear_note_lines(gk)
    notes.append("GENERAL NOTES:")
    notes.append("1. ALL DIMENSIONS IN mm. DO NOT SCALE DRAWING. PROJECTION: ISO FIRST ANGLE (per template).\n2. UNSPECIFIED TOLERANCES ISO 2768-mK; MACHINED SURFACES Ra 1.6; BEARING SEATS H7 / SHAFTS h6.\n3. CASE HARDEN DEPTH 0.6-0.9 mm (gears) / 0.3-0.6 mm (dog rings); ROOT FILLET 0.38 mn; BACKLASH 0.10 mm NORMAL.\n4. MODEL GENERATED IN AUTODESK INVENTOR 2027 - GEOMETRY AND DIMENSIONS EXTRACTED FROM THE NATIVE MODEL (DIMS MANIFEST ADJACENT).")
    notes.append("KEY INTERFACES: " + spec.get("desc", ""))
    if spec.get("extra_notes"):
        notes += spec["extra_notes"]
    s2 = dict(key=spec["key"], name=spec["name"], title=spec["title"], partno=spec.get("partno"), desc=spec.get("desc"), subtitle=spec.get("subtitle", ""),
              docs=spec["docs"], views=views, notes=notes, notes_x=spec.get("notes_x", 2.2), notes_y=notes_y, line_step=0.4, note_size=0.235)
    build_drawing(s2)


def build_assembly_ga(spec):
    # open main assembly to get bbox
    T.close_all(app)
    md = app.Documents.Open(fp(*spec["docs"]["main"]), True); mdl = cast(md, "AssemblyDocument")
    bb = part_bbox(mdl)
    try: mass = mdl.ComponentDefinition.MassProperties.Mass
    except Exception: mass = 0
    md.Close(True)
    views = [
        dict(doc="main", cx=9.5, cy=22.8, scale=0.2, orient="top", style=HLR, dims=True, tag="GA_FRONT", exp_lr=bb[0], exp_v=bb[2]),
        dict(doc="main", cx=9.5, cy=13.6, scale=0.2, orient="front", style=HLR, dims=True, tag="GA_TOP", exp_lr=bb[0], exp_v=bb[1]),
        dict(doc="main", cx=22.6, cy=22.3, scale=0.2, orient="right", style=HLR, dims=False, tag="GA_SIDE"),
        dict(doc="main", cx=33.5, cy=21.0, scale=0.2, orient="iso", style=SH, dims=False, tag="GA_ISO"),
    ]
    bom = ["TOP-LEVEL BOM SUMMARY (full 71-item BOM: 00_Design_Basis/BOM.csv):",
           "S5M-101 Input shaft | S5M-102 Countershaft cluster | S5M-103 Output shaft | S5M-111..115 Gears 3rd/2nd/1st/5th/Reverse",
           "S5M-121/122/123 Reverse idler / pin / thrust washer | S5M-161..165 Sync hubs/sleeves/rings/struts/springs (3/3/6/9/6)",
           "S5M-131..146 Rails, forks, lever, tower, gate plate, detent balls/springs, interlock pins, reverse lockout (16 p/n)",
           "S5M-171..178 Lower casing, upper cover, retainers, inspection cover, gasket, output flange, rail plugs",
           "S5M-401..419 Bearings 7207 / 30207x2 / 30208 / needle K20, K25, K40x4; seals; M8/M10 fasteners; M18 plugs; breather; dowels; snap rings"]
    notes = ["T_in 350 N.m x K_A 1.5 = T_des 525 N.m, n_max 6500 rpm (238.2 kW nom.) | 3-shaft RWD, coaxial in/out, CS at a = 126.637 mm",
             "FORWARD: true involute helical mn 3.5, alpha_n 20 deg, beta 20 deg (RH input/output, LH CS); 4th = DIRECT DOG COUPLING 1:1",
             "REVERSE: separate spur m3.5 alpha25 z20/18/45, triangle centres 66.5/110.25 mm, sliding idler travel 49 mm, ratio -3.6346",
             "SYNCHRONIZERS: 3x (1/2, 3/4, 5th) cone 7 deg, sleeve travel +/-8.8 mm, 24 dog teeth; 4 rails, H-gate + reverse lockout",
             "LUBRICATION: splash 75W-90 GL-4 (~1.6 L), M18 drain/fill/level, M12 breather | KINEMATICS: 6 gears + Neutral PASS (13_Simulation)",
             "ASSEMBLY: 60 occurrences, 167 constraints, lower casing grounded; module subassemblies S5M-301..310 in 10_Subassemblies"] + bom
    s2 = dict(key=spec["key"], name=spec["name"], title="5-SPEED MANUAL TRANSMISSION - GA", partno=spec.get("partno"), desc=spec.get("desc"), subtitle="GENERAL ASSEMBLY - SCALE 1:5 (0.2) - MODEL bbox %.0f x %.0f x %.0f mm" % (bb[0], bb[1], bb[2]),
              docs=spec["docs"], views=views, notes=notes, notes_x=2.2, notes_y=8.4, line_step=0.36, note_size=0.205)
    build_drawing(s2)


def build_internal_layout(spec):
    # open main assembly (or Internal_Display if exists), show cutaway-ish iso + notes + BOM (reuse GA style)
    path = fp(*spec["docs"]["main"])
    T.close_all(app)
    md = app.Documents.Open(path, True); mdl = cast(md, "AssemblyDocument")
    bb = part_bbox(mdl)
    md.Close(True)
    views = [
        dict(doc="main", cx=12.0, cy=19.5, scale=0.28, orient="iso", style=SH, dims=False, tag="ISO_A"),
        dict(doc="main", cx=31.0, cy=18.5, scale=0.28, orient="iso2", style=SH, dims=False, tag="ISO_B"),
    ]
    notes = ["INTERNAL LAYOUT: gears, shafts, synchronizers and selector rails inside split casing (see Screenshots 02/03 for cutaway render).",
             "POWER FLOW: input z26 -> CS z42 -> CS gear -> output free gear -> synchronizer dog lock -> output shaft.",
             "4th: 3/4 sleeve locks output shaft directly to input shaft dog ring (1:1). Reverse: sliding idler engages CS z20 & output z45.",
             "ASSEMBLY SEQUENCE: 1) countershaft cluster + bearings in lower casing; 2) output shaft group with sync hubs/gears; 3) input shaft; 4) reverse idler pin/gear; 5) rails+forks; 6) gasket + upper cover; 7) retainers, seals, lever tower, plugs, flange.",
             "TORQUE (ISO 4762 class 8.8 modelled, K=0.20 dry): M8 = 28 N.m, M10 = 56 N.m; M18 plugs = 35 N.m; output flange M10x35 = 56 N.m."]
    bom = ["KEY COMPONENT TABLE:",
           "Pos  Part No   Description                          Qty  Material",
           "1    S5M-101   Input shaft + z26 gear               1    18CrNiMo7-6",
           "2    S5M-102   Countershaft cluster (6 gears)       1    18CrNiMo7-6",
           "3    S5M-103   Output shaft                         1    42CrMo4",
           "4    S5M-111/112/113/114  Output gears 3/2/1/5          4    18CrNiMo7-6",
           "5    S5M-115   Reverse output gear z45              1    18CrNiMo7-6",
           "6    S5M-121   Reverse idler z18                    1    18CrNiMo7-6",
           "7    S5M-161/162/163  Sync hub/sleeve/blocking ring    3/3/6 16MnCr5 / CuSn6",
           "8    S5M-171/172 Lower casing / upper cover           1/1  AlSi10Mg",
           "9    S5M-401..408 Bearings & seals                    12   100Cr6 / NBR",
           "10   S5M-131..146 Selector rails, forks, lever, gate   16   Steel"]
    s2 = dict(key=spec["key"], name=spec["name"], title=spec["title"], partno="S5M-000", desc=spec.get("desc"), subtitle="PRESENTATION / EXPLODED INTERNAL LAYOUT - SCALE 0.28",
              docs=spec["docs"], views=views, notes=notes + bom, notes_x=2.2, notes_y=9.4, line_step=0.4, note_size=0.235)
    build_drawing(s2)


try:
    ALL = make_specs()
    by_key = {s["key"]: s for s in ALL}
    keys = ONLY or [s["key"] for s in ALL]
    print("drawings requested:", keys)
    for k in keys:
        sp = by_key[k]
        print("=== DRAWING", k, sp["name"])
        try:
            if sp["kind"] == "assembly_ga":
                build_assembly_ga(sp)
            elif sp["kind"] == "exploded":
                build_internal_layout(sp)
            else:
                build_auto(sp)
        except Exception:
            traceback.print_exc()
    print("DRAWINGS_DONE", keys)
except Exception:
    traceback.print_exc()
finally:
    try: T.close_all(app)
    except Exception: pass
    app.SilentOperation = False
