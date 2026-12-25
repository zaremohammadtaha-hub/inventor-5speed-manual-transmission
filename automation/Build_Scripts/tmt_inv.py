# -*- coding: utf-8 -*-
"""tmt_inv.py - Inventor CAD construction helpers for the S5M 5-speed transmission.

Runs INSIDE the Inventor Python scope (tools.inventor.execute_python) where `app` exists.
All public functions take `app` explicitly.  Units: mm (converted to cm internally).

Part frame convention for rotational parts: local +Z = shaft axis; local z = global X station.
"""
import os, sys, math, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import tmt_params as P

C = None  # filled by init(app)


def init(app):
    """Return (app_early_bound, constants) and prepare sys.path."""
    import win32com.client, win32com.client.gencache
    global C
    try:
        a = app.Documents
    except Exception:
        a = None
    app = win32com.client.gencache.EnsureDispatch(app)
    from win32com.client import constants as constants
    C = constants
    return app


def mm(v):
    return v / 10.0


def pt2(app, x, y):
    return app.TransientGeometry.CreatePoint2d(mm(x), mm(y))


def close_if_open(app, path):
    path = os.path.abspath(path)
    for i in range(app.Documents.Count, 0, -1):
        d = app.Documents.Item(i)
        try:
            if os.path.normcase(os.path.abspath(d.FullFileName)) == os.path.normcase(path):
                d.Close(True)
        except Exception:
            pass


def close_all(app):
    for i in range(app.Documents.Count, 0, -1):
        try:
            app.Documents.Item(i).Close(True)
        except Exception:
            pass


# --------------------------------------------------------------------------- documents
def new_part(app):
    tpl = app.FileManager.GetTemplateFile(C.kPartDocumentObject)
    doc = app.Documents.Add(C.kPartDocumentObject, tpl, True)
    from inv_helpers import cast
    doc = cast(doc, "PartDocument")
    doc.Activate()
    return doc


def new_asm(app):
    tpl = app.FileManager.GetTemplateFile(C.kAssemblyDocumentObject)
    doc = app.Documents.Add(C.kAssemblyDocumentObject, tpl, True)
    from inv_helpers import cast
    doc = cast(doc, "AssemblyDocument")
    doc.Activate()
    return doc


def hide_work(comp):
    for coll in ("WorkPlanes", "WorkAxes", "WorkPoints", "Sketches"):
        try:
            c = getattr(comp, coll)
            for i in range(c.Count, 0, -1):
                try:
                    c.Item(i).Visible = False
                except Exception:
                    pass
        except Exception:
            pass


def apply_material(doc, spec_key):
    """Assign nearest stock material.  Returns (assigned_name, spec_text)."""
    spec_text, stock = P.MATERIALS.get(spec_key, (spec_key, "Steel, Alloy"))
    names = {}
    try:
        for mat in doc.Materials:
            names[mat.Name.lower()] = mat
    except Exception as e:
        print("  material list warn", str(e)[:80])
    cands = [stock]
    if spec_key == "housing":
        cands = ["Aluminum Cast", "Aluminum 6061", "Aluminum, Cast", "Aluminum"]
    if spec_key == "sync_ring":
        cands = ["Brass", "Brass, Soft", "Bronze, Cast", "Copper Alloy"]
    if spec_key == "gasket":
        cands = ["Cardboard", "Rubber", "Fiber", "Nylon"]
    mat = None
    for cand in cands:
        if cand.lower() in names:
            mat = names[cand.lower()]; break
    if mat is None:
        for cand in cands:
            for low, m in names.items():
                if cand.lower() in low:
                    mat = m; break
            if mat is not None:
                break
    if mat is None:
        # last resort: first steel & aluminium entry
        for low, m in names.items():
            if "steel" in low:
                mat = m; break
    if mat is not None:
        try:
            doc.ComponentDefinition.Material = mat
        except Exception as e:
            print("  material assign warn", str(e)[:80])
        return mat.Name, spec_text
    return "?", spec_text


def set_iprops(doc, partno, desc, title=None, material_spec="", rev="A", comments="S5M 5-Speed Manual Transmission"):
    sets = {
        "Inventor Summary Information": {
            "Title": title or desc, "Author": "S5M Engineering / Autodesk Inventor 2027",
            "Revision Number": rev, "Comments": comments},
        "Design Tracking Properties": {
            "Part Number": partno, "Description": desc, "Designer": "OpenCode Inventor Automation",
            "Revision": rev},
    }
    for sn, pairs in sets.items():
        try:
            ps = doc.PropertySets.Item(sn)
            for k, v in pairs.items():
                try:
                    ps.Item(k).Value = v
                except Exception as e:
                    pass
        except Exception as e:
            print("  iprops warn", sn, str(e)[:70])
    if material_spec:
        try:
            doc.PropertySets.Item("Design Tracking Properties").Item("Material").Value = material_spec
        except Exception:
            pass


def finish_part(app, doc, path, partno, desc, material_key, title=None, rev="A", comments=None):
    """Hide work geometry, apply material + iProps, save, return info dict."""
    comp = doc.ComponentDefinition
    hide_work(comp)
    if material_key:
        mat_name, spec = apply_material(doc, material_key)
        desc_full = desc if not spec else desc
    else:
        mat_name, spec = "(none)", ""
    set_iprops(doc, partno, desc_full, title=title, material_spec=spec or desc, rev=rev,
               comments=comments or "S5M 5-Speed Manual Transmission")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.SaveAs(path, False)
    info = status(comp)
    info["material"] = mat_name
    info["spec"] = spec
    return info


# --------------------------------------------------------------------------- info
def status(comp, tag=""):
    rb = comp.RangeBox
    info = {
        "bodies": comp.SurfaceBodies.Count,
        "feats": comp.Features.Count,
        "bbox": [[round(rb.MinPoint.X * 10, 2), round(rb.MinPoint.Y * 10, 2), round(rb.MinPoint.Z * 10, 2)],
                 [round(rb.MaxPoint.X * 10, 2), round(rb.MaxPoint.Y * 10, 2), round(rb.MaxPoint.Z * 10, 2)]],
        "vol_mm3": round(comp.MassProperties.Volume * 1000.0, 1) if comp.SurfaceBodies.Count > 0 else 0.0,
    }
    try:
        info["mass_kg"] = round(comp.MassProperties.Mass, 4)
    except Exception:
        pass
    if tag:
        print("  [%s] bodies=%s feats=%s vol=%.1f mm3 bbox=%s" % (tag, info["bodies"], info["feats"], info["vol_mm3"], info["bbox"]))
    return info


# --------------------------------------------------------------------------- sketch primitives
def plane_at(comp, z_mm, name=None):
    """Work plane parallel to XY at local z=z_mm (returns WorkPlane). For z=0 returns origin XY plane."""
    if name:
        comp.WorkPlanes.Item(3).Name = name if abs(z_mm) < 1e-9 else comp.WorkPlanes.Item(3).Name
    if abs(z_mm) < 1e-9:
        return comp.WorkPlanes.Item(3)
    wp = comp.WorkPlanes.AddByPlaneAndOffset(comp.WorkPlanes.Item(3), mm(z_mm), False)
    if name:
        try:
            wp.Name = name
        except Exception:
            pass
    return wp


def sketch_z(comp, z_mm, name):
    wp = plane_at(comp, z_mm, name + "_plane")
    sk = comp.Sketches.Add(wp)
    sk.Name = name
    return sk


def sketch_xy(comp, name, z_mm=0.0):
    return sketch_z(comp, z_mm, name)


def add_circle(sk, cx, cy, dia):
    return sk.SketchCircles.AddByCenterRadius(pt2(sk.Application, cx, cy), mm(dia) / 2.0)


def add_polyline(app, sk, pts, close=True):
    """Closed connected polyline with shared sketch points."""
    if close:
        pts = list(pts) + [pts[0]]
    first = sk.SketchLines.AddByTwoPoints(pt2(app, *pts[0]), pt2(app, *pts[1]))
    prev = first
    for p in pts[2:]:
        prev = sk.SketchLines.AddByTwoPoints(prev.EndSketchPoint, pt2(app, *p))
    if close:
        # merge last endpoint with first start point (already at same coords but ensure shared point)
        try:
            prev.EndSketchPoint.Merge(first.StartSketchPoint)
        except Exception:
            pass
    return first


def extrude(app, comp, sk_or_profile, dist_mm, op="join", direction="positive", name=None, taper_deg=0.0, through_all=False):
    ops = {"join": C.kJoinOperation, "cut": C.kCutOperation, "new": C.kNewBodyOperation,
           "intersect": C.kIntersectOperation, "surface": C.kSurfaceOperation}
    dirs = {"positive": C.kPositiveExtentDirection, "negative": C.kNegativeExtentDirection,
            "symmetric": C.kSymmetricExtentDirection}
    prof = sk_or_profile.Profiles.AddForSolid() if hasattr(sk_or_profile, "Profiles") else sk_or_profile
    ed = comp.Features.ExtrudeFeatures.CreateExtrudeDefinition(prof, ops[op])
    if through_all:
        ed.SetThroughAllExtent(dirs[direction])
    else:
        ed.SetDistanceExtent(mm(dist_mm), dirs[direction])
        if taper_deg:
            try:
                ed.TaperAngle = math.radians(taper_deg)
            except Exception as e:
                print("  taper warn", str(e)[:60])
    feat = comp.Features.ExtrudeFeatures.Add(ed)
    if name:
        feat.Name = name
    return feat


def circle_feature(app, comp, z0, z1, dia, op="join", name="Cyl"):
    """Cylinder/cut from z0 to z1 (z1>z0) along +Z."""
    sk = sketch_z(comp, z0, name + "_sk")
    add_circle(sk, 0, 0, dia)
    return extrude(app, comp, sk, z1 - z0, op=op, direction="positive", name=name)


def rect_feature(app, comp, z0, z1, x0, y0, x1, y1, op="cut", name="Rect"):
    sk = sketch_z(comp, z0, name + "_sk")
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    first = sk.SketchLines.AddByTwoPoints(pt2(app, *pts[0]), pt2(app, *pts[1]))
    p1 = first.EndSketchPoint
    l2 = sk.SketchLines.AddByTwoPoints(p1, pt2(app, *pts[2])); p2 = l2.EndSketchPoint
    l3 = sk.SketchLines.AddByTwoPoints(p2, pt2(app, *pts[3])); p3 = l3.EndSketchPoint
    l4 = sk.SketchLines.AddByTwoPoints(p3, first.StartSketchPoint)
    return extrude(app, comp, sk, z1 - z0, op=op, direction="positive", name=name)


def circ_pattern(app, comp, feat, count, angle_rad=2 * math.pi, fit=True, name=None):
    pc = app.TransientObjects.CreateObjectCollection()
    pc.Add(feat)
    cd = comp.Features.CircularPatternFeatures.CreateDefinition(pc, comp.WorkAxes.Item(3), True, int(count), angle_rad, fit)
    pf = comp.Features.CircularPatternFeatures.AddByDefinition(cd)
    if name:
        pf.Name = name
    return pf


def rect_cut_pattern(app, comp, z0, z1, r_in, r_out, width, count, angle0_deg=0.0, name="Slots", join=False):
    """Radial rectangular cuts/joins around local Z, starting at angle angle0_deg."""
    sk = sketch_z(comp, z0, name + "_sk")
    a = math.radians(angle0_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts0 = [(r_in, -width / 2.0), (r_out, -width / 2.0), (r_out, width / 2.0), (r_in, width / 2.0)]
    pts = [(x * ca - y * sa, x * sa + y * ca) for x, y in pts0]
    first = sk.SketchLines.AddByTwoPoints(pt2(app, *pts[0]), pt2(app, *pts[1]))
    l2 = sk.SketchLines.AddByTwoPoints(first.EndSketchPoint, pt2(app, *pts[2]))
    l3 = sk.SketchLines.AddByTwoPoints(l2.EndSketchPoint, pt2(app, *pts[3]))
    sk.SketchLines.AddByTwoPoints(l3.EndSketchPoint, first.StartSketchPoint)
    feat = extrude(app, comp, sk, z1 - z0, op="join" if join else "cut", direction="positive", name=name + "_1")
    if count > 1:
        pf = circ_pattern(app, comp, feat, count, name=name + "_pattern")
        return pf
    return feat


def tmt_run_script(app, rel_path, extra_globals=None, timeout_s=900):
    """Execute a build script file inside the Inventor MCP python scope."""
    p = os.path.join(ROOT, rel_path)
    g = globals()
    for k, v in (extra_globals or {}).items():
        g[k] = v
    src = open(p, encoding="utf-8").read()
    exec(compile(src, p, "exec"), g)


def chamfer_circle_edges(app, comp, z_list, radius_mm, dist_mm, tol=0.6):
    """Chamfer circular edges lying at given z planes and radius."""
    edges = []
    body = comp.SurfaceBodies.Item(1)
    for i in range(1, body.Edges.Count + 1):
        e = body.Edges.Item(i)
        try:
            p1, p2 = e.StartVertex.Point, e.StopVertex.Point
            z1, z2 = p1.Z * 10, p2.Z * 10
            r1 = math.hypot(p1.X * 10, p1.Y * 10)
            r2 = math.hypot(p2.X * 10, p2.Y * 10)
            if abs(z1 - z2) < 0.05 and abs(r1 - radius_mm) < tol and abs(r2 - radius_mm) < tol:
                if any(abs(z1 - z) < 0.08 for z in z_list):
                    edges.append(e)
        except Exception:
            pass
    if not edges:
        return None
    from inv_helpers import edge_collection
    ec = edge_collection(comp, edges)
    return comp.Features.ChamferFeatures.AddUsingDistance(ec, mm(dist_mm))


# --------------------------------------------------------------------------- gear geometry
def _cache_key(spec):
    return "%d|%.4f|%.3f|%.3f|%.4f|%.3f|%s" % (spec["z"], spec["mn"], spec["alpha_n_deg"], spec["beta_deg"],
                                                spec.get("x", 0.0), spec["b"], spec.get("hand", "R"))


_LOOP_CACHE = None


def _tooth_loop(spec, n_flank=12, n_fillet=4):
    """Return closed single-tooth loop points (mm): precomputed cache -> tmt_gear_math -> fallback."""
    global _LOOP_CACHE
    import json
    if _LOOP_CACHE is None:
        p = os.path.join(P.PROJECT_ROOT, "work", "gear_loops.json")
        _LOOP_CACHE = {}
        if os.path.isfile(p):
            try:
                _LOOP_CACHE = json.load(open(p, "r", encoding="utf-8"))
            except Exception as e:
                print("gear loop cache warn", e)
    k = _cache_key(spec)
    if k in _LOOP_CACHE:
        return [tuple(p) for p in _LOOP_CACHE[k]["pts"]]
    try:
        import tmt_gear_math as GM
        pts = GM.tooth_loop(spec, tooth_index=0, n_flank=n_flank, n_fillet=n_fillet)
        return pts
    except Exception as e:
        print("gear math unavailable, fallback loop:", str(e)[:80])
    # ---- fallback built-in profile
    import math as m
    z = spec["z"]; mn = spec["mn"]; beta = m.radians(spec.get("beta_deg", 0.0)); an = m.radians(spec["alpha_n_deg"])
    x = spec.get("x", 0.0)
    mt = mn / m.cos(beta); at = m.atan(m.tan(an) / m.cos(beta))
    r = mt * z / 2.0; rb = r * m.cos(at); ra = r + mn * (1.0 + x); rf = r - 1.25 * mn + mn * x
    jt = P.BACKLASH_NORMAL / m.cos(beta)
    st = mt * m.pi / 2.0 - jt / 2.0
    dp = st / (2.0 * r)
    inv_at = m.tan(at) - at
    def delta(rho):
        if rho <= rb:
            return dp + inv_at
        ar = m.acos(min(1.0, rb / rho))
        return dp + inv_at - (m.tan(ar) - ar)
    r0 = max(rb * 1.0005, rf + 0.55 * mn)
    rs = [r0 + (ra - r0) * (i / float(n_flank - 1)) for i in range(n_flank)]
    dl = [delta(rho) for rho in rs]
    rr = rf - 0.45
    ang_root = dl[0] + 0.10 * (2.0 * m.pi / z)
    pts = [(rr * m.cos(-ang_root), rr * m.sin(-ang_root))]
    for rho, d in zip(rs, dl):
        pts.append((rho * m.cos(-d), rho * m.sin(-d)))
    dt = dl[-1]
    for k in (-0.33, 0.33):
        a = dt * k * 2
        pts.append((ra * m.cos(a), ra * m.sin(a)))
    for rho, d in zip(reversed(rs), reversed(dl)):
        pts.append((rho * m.cos(d), rho * m.sin(d)))
    pts.append((rr * m.cos(ang_root), rr * m.sin(ang_root)))
    for i in range(1, 3):
        a = ang_root - 2.0 * ang_root * i / 3.0
        pts.append((rr * m.cos(a), rr * m.sin(a)))
    return pts


def gear_twist_rad(spec, b=None):
    """Total profile twist over face width (rad): RH +, LH -, spur 0."""
    b = spec["b"] if b is None else b
    beta = math.radians(spec.get("beta_deg", 0.0))
    if abs(beta) < 1e-9:
        return 0.0
    r = spec["mn"] * spec["z"] / (2.0 * math.cos(beta))
    s = 1.0 if spec.get("hand", "R") == "R" else -1.0
    return s * b * math.tan(beta) / r


def add_gear_teeth(app, comp, spec, z_start=None, z_end=None, phase_deg=0.0, n_sections=3, root_cyl=True,
                   n_flank=12, n_fillet=4, addendum_override=None, name_prefix=None):
    """Build root cylinder + one tooth loft + circular pattern (z teeth) on the local Z axis.

    spec keys: z, mn, alpha_n_deg, beta_deg, hand, b (face width), x (profile shift), station (centre z).
    Tooth 0 is centred on +X at z_start, twisted by gear_twist_rad over the face width.
    Returns (root_feat, loft_feat, pattern_feat, info dict).
    """
    z = int(spec["z"]); b = float(spec["b"]); st = float(spec.get("station", 0.0))
    z0 = st - b / 2.0 if z_start is None else float(z_start)
    z1 = st + b / 2.0 if z_end is None else float(z_end)
    b = z1 - z0
    dd = _gear_dims(spec)
    rf = dd["rf"]; ra = dd["ra"]
    tag = name_prefix or ("Gear_z%d" % z)
    root_feat = None
    if root_cyl:
        root_feat = circle_feature(app, comp, z0, z1, 2.0 * rf + 0.0, op="join", name="%s_RootCyl_rf%.1f" % (tag, rf))
    pts = _tooth_loop(spec, n_flank=n_flank, n_fillet=n_fillet)
    # optional addendum trimming (not used by default)
    twist = gear_twist_rad(spec, b)
    phase = math.radians(phase_deg)
    sections = app.TransientObjects.CreateObjectCollection()
    for i in range(n_sections):
        t = i / float(n_sections - 1)
        zz = z0 + b * t
        rot = phase + twist * t
        sk = sketch_z(comp, zz, "%s_Sec%d_z%.1f" % (tag, i + 1, zz))
        ca, sa = math.cos(rot), math.sin(rot)
        P2 = [(x * ca - y * sa, x * sa + y * ca) for x, y in pts]
        add_polyline(app, sk, P2, close=True)
        sections.Add(sk.Profiles.AddForSolid())
    ldef = comp.Features.LoftFeatures.CreateLoftDefinition(sections, C.kJoinOperation)
    loft = comp.Features.LoftFeatures.Add(ldef)
    loft.Name = "%s_ToothLoft_%s" % (tag, spec.get("hand", "R"))
    pf = circ_pattern(app, comp, loft, z, name="%s_Teeth_Pattern_z%d" % (tag, z))
    info = dict(z=z, rf=rf, ra=ra, b=b, z0=z0, z1=z1, twist_deg=math.degrees(twist))
    return root_feat, loft, pf, info


def _gear_dims(spec):
    mn = spec["mn"]; z = spec["z"]; beta = math.radians(spec.get("beta_deg", 0.0))
    an = math.radians(spec["alpha_n_deg"]); x = spec.get("x", 0.0)
    mt = mn / math.cos(beta)
    at = math.atan(math.tan(an) / math.cos(beta))
    d = mt * z
    return dict(z=z, r=d / 2.0, rb=d / 2.0 * math.cos(at), ra=d / 2.0 + mn * (1.0 + x),
                rf=d / 2.0 - mn * (1.25 - x), mt=mt, alpha_t=at, beta=beta)


def plate_with_holes(app, comp, z0, z1, shape="rect", rect=None, circle_d=None, name="Plate"):
    """Simple extrude of rectangle or circle (join/new)."""
    sk = sketch_z(comp, z0, name + "_sk")
    if shape == "rect":
        x0, y0, x1, y1 = rect
        first = sk.SketchLines.AddByTwoPoints(pt2(app, x0, y0), pt2(app, x1, y0))
        l2 = sk.SketchLines.AddByTwoPoints(first.EndSketchPoint, pt2(app, x1, y1))
        l3 = sk.SketchLines.AddByTwoPoints(l2.EndSketchPoint, pt2(app, x0, y1))
        sk.SketchLines.AddByTwoPoints(l3.EndSketchPoint, first.StartSketchPoint)
    else:
        add_circle(sk, 0, 0, circle_d)
    return extrude(app, comp, sk, z1 - z0, op="join", direction="positive", name=name)
