"""Reusable parametric solid primitives for Autodesk Inventor (mm, +Z stacking).

Built on inv_helpers; every function takes the early-bound ``app`` object first
so it can be used both from inventor_bridge scripts and inside other modules.
"""
import math
from inv_helpers import *


# --------------------------------------------------------------------------- small utils
def _pt(app, x_mm, y_mm):
    return app.TransientGeometry.CreatePoint2d(mm(x_mm), mm(y_mm))


def status(comp, tag=""):
    """Print & return body count, feature count, range box (mm) and volume (mm3)."""
    rb = comp.RangeBox
    info = {
        "bodies": comp.SurfaceBodies.Count, "feats": comp.Features.Count,
        "x": (rb.MinPoint.X * 10, rb.MaxPoint.X * 10),
        "y": (rb.MinPoint.Y * 10, rb.MaxPoint.Y * 10),
        "z": (rb.MinPoint.Z * 10, rb.MaxPoint.Z * 10),
        "vol_mm3": comp.MassProperties.Volume * 1000.0,
    }
    if tag:
        print("  [%s] bodies=%d feats=%d X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f vol=%.1f mm3" % (
            tag, info["bodies"], info["feats"], info["x"][0], info["x"][1], info["y"][0], info["y"][1],
            info["z"][0], info["z"][1], info["vol_mm3"]))
    return info


def find_edges(comp, pred, body_index=1):
    body = comp.SurfaceBodies.Item(body_index)
    out = []
    for i in range(1, body.Edges.Count + 1):
        e = body.Edges.Item(i)
        try:
            if pred(e):
                out.append(e)
        except Exception:
            pass
    return out


def fillet_edges(comp, pred, r, tag="fillet"):
    try:
        hits = find_edges(comp, pred)
        print("    fillet %s: %d edges" % (tag, len(hits)))
        if hits:
            fillet_constant_mm(comp, hits, r)
            return True
    except Exception as e:
        print("    fillet %s: FAIL %s" % (tag, str(e)[:120]))
    return False


def chamfer_edges(comp, pred, d, tag="chamfer"):
    try:
        hits = find_edges(comp, pred)
        print("    chamfer %s: %d edges" % (tag, len(hits)))
        if hits:
            chamfer_mm(comp, hits, d)
            return True
    except Exception as e:
        print("    chamfer %s: FAIL %s" % (tag, str(e)[:120]))
    return False


def hide_work(comp):
    for i in range(1, comp.WorkPlanes.Count + 1):
        try:
            comp.WorkPlanes.Item(i).Visible = False
        except Exception:
            pass
    for i in range(1, comp.Sketches.Count + 1):
        try:
            comp.Sketches.Item(i).Visible = False
        except Exception:
            pass


def part_props(doc, title, partno, desc):
    try:
        doc.PropertySets.Item("Inventor Summary Information").Item("Title").Value = title
        doc.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = partno
        doc.PropertySets.Item("Design Tracking Properties").Item("Description").Value = desc
    except Exception as e:
        print("    iProps warn", str(e)[:80])


# --------------------------------------------------------------------------- sketch loops
def sketch_polygon(app, sk, pts):
    """Closed polygon through pts (mm) with coincident vertices."""
    first = sk.SketchLines.AddByTwoPoints(_pt(app, *pts[0]), _pt(app, *pts[1]))
    prev = first
    for p in pts[2:]:
        prev = sk.SketchLines.AddByTwoPoints(prev.EndSketchPoint, _pt(app, *p))
    sk.SketchLines.AddByTwoPoints(prev.EndSketchPoint, first.StartSketchPoint)
    return first


def _gp(sp):
    g = sp.Geometry
    return (g.X * 10.0, g.Y * 10.0)


def _merge_loop(app, ents, tol_print=0.05):
    n = len(ents)
    for i in range(n):
        e1, e2 = ents[i], ents[(i + 1) % n]
        best = None
        for a in (e1.StartSketchPoint, e1.EndSketchPoint):
            ga = _gp(a)
            for b in (e2.StartSketchPoint, e2.EndSketchPoint):
                gb = _gp(b)
                d = math.hypot(ga[0] - gb[0], ga[1] - gb[1])
                if best is None or d < best[0]:
                    best = (d, a, b)
        best[1].Merge(best[2])
        if best[0] > tol_print:
            print("    loop gap", round(best[0], 3))


def sketch_pieces(app, sk, pieces):
    """Connected line/arc loop. pieces: ('L', p0, p1) | ('A', centre, r, a0_deg, sweep_deg)."""
    ents = []
    for pc in pieces:
        if pc[0] == "L":
            _, p0, p1 = pc
            e = sk.SketchLines.AddByTwoPoints(_pt(app, *p0), _pt(app, *p1))
        else:
            _, c, r, a0, sw = pc
            e = sk.SketchArcs.AddByCenterStartSweepAngle(_pt(app, *c), mm(r), math.radians(a0), math.radians(sw))
        ents.append(e)
    _merge_loop(app, ents)
    return ents


# --------------------------------------------------------------------------- primitives
def hex_prism(app, comp, af, h, z0=0.0, chamfer=None, name="Hex"):
    """Regular hexagonal prism on XY plane (across flats af, height h from z0).
    Chamfer (equal distance) applied to all 12 perimeter edges of both end faces."""
    R = af / math.sqrt(3.0)
    if abs(z0) > 1e-9:
        wp = offset_workplane(comp, "XY", z0, name=name + "_plane")
        sk = add_sketch_on_plane(comp, wp, name)
    else:
        sk = add_sketch(comp, "XY", name)
    pts = [(R * math.cos(math.radians(60 * k)), R * math.sin(math.radians(60 * k))) for k in range(6)]
    sketch_polygon(app, sk, pts)
    extrude_mm(comp, sk, h, "join", "positive")
    if chamfer:
        lo, hi = z0, z0 + h

        def perim(e):
            if e.CurveType not in (5122, 5123):
                return False
            a, b = e.StartVertex.Point, e.StopVertex.Point
            za, zb = a.Z * 10.0, b.Z * 10.0
            if abs(za - zb) > 0.05:
                return False
            if not ((abs(za - lo) < 0.15 and abs(zb - lo) < 0.15) or
                    (abs(za - hi) < 0.15 and abs(zb - hi) < 0.15)):
                return False
            return (abs(math.hypot(a.X * 10, a.Y * 10) - R) < 0.25 and
                    abs(math.hypot(b.X * 10, b.Y * 10) - R) < 0.25)

        chamfer_edges(comp, perim, chamfer, "hex chamfer")


def cylinder(app, comp, d, z0, z1, name="Cyl"):
    """Solid cylinder D d from z0 to z1 (join)."""
    if abs(z0) > 1e-9:
        wp = offset_workplane(comp, "XY", z0, name=name + "_plane")
        sk = add_sketch_on_plane(comp, wp, name)
    else:
        sk = add_sketch(comp, "XY", name)
    circle_mm(app, sk, 0, 0, d)
    extrude_mm(comp, sk, z1 - z0, "join", "positive")


def cut_circle(app, comp, d, z_from, name="Bore", through=True, depth=None):
    """Cut a coaxial circular hole D d starting at plane z=z_from (positive direction)."""
    if abs(z_from) > 1e-9:
        wp = offset_workplane(comp, "XY", z_from, name=name + "_plane")
        sk = add_sketch_on_plane(comp, wp, name)
    else:
        sk = add_sketch(comp, "XY", name)
    circle_mm(app, sk, 0, 0, d)
    if through:
        extrude_mm(comp, sk, 100.0, "cut", "positive", through_all=True)
    else:
        extrude_mm(comp, sk, depth if depth is not None else 10.0, "cut", "positive")


def torus_y(app, comp, mean_r, tube_r, y_off=0.0, name="Torus"):
    """Torus lying in the XZ plane (axis = Y), centred at (0, y_off, 0)."""
    sk = add_sketch(comp, "XY", name)
    sk.SketchCircles.AddByCenterRadius(_pt(app, mean_r, y_off), mm(tube_r))
    axis = line_mm(app, sk, 0, y_off - tube_r - 2, 0, y_off + tube_r + 2)
    axis.Construction = True
    prof = sk.Profiles.AddForSolid()
    comp.Features.RevolveFeatures.AddFull(prof, axis, C.kJoinOperation)


def spherical_dome(app, comp, base_d, z_base, radius, r0=0.05, name="Dome"):
    """Spherical cap (sphere radius `radius`) on plane z=z_base, base circle D base_d."""
    rb = base_d / 2.0
    R = radius
    h_dome = math.sqrt(R * R - rb * rb)
    zc = z_base - h_dome
    a_start = math.degrees(math.atan2(h_dome, rb))
    a_end = math.degrees(math.atan2(math.sqrt(R * R - r0 * r0), r0))
    z_top = zc + math.sqrt(R * R - r0 * r0)
    sk = add_sketch(comp, "XZ", name)
    sketch_pieces(app, sk, [
        ("L", (r0, z_base), (rb, z_base)),
        ("A", (0.0, zc), R, a_start, a_end - a_start),
        ("L", (r0, z_top), (r0, z_base)),
    ])
    axis = line_mm(app, sk, 0, zc - 5, 0, z_base + 5)
    axis.Construction = True
    prof = sk.Profiles.AddForSolid()
    comp.Features.RevolveFeatures.AddFull(prof, axis, C.kJoinOperation)


def washer_solid(app, comp, od, id_, t, z0=0.0, name="Washer"):
    """Flat washer OD x ID x thickness t from z0..z0+t."""
    cylinder(app, comp, od, z0, z0 + t, name + "_od")
    cut_circle(app, comp, id_, (z0 - 1.0) if z0 > 0 else 0.0, name + "_id", through=True)


def hex_nut_solid(app, comp, af, h, bore, chamfer=1.2, name="Nut"):
    """Hex nut (style 1): across flats af, height h, bore, perimeter chamfers both ends."""
    hex_prism(app, comp, af, h, z0=0.0, chamfer=chamfer, name=name + "_hex")
    cut_circle(app, comp, bore, 0.0, name + "_bore", through=True)


def simple_bolt(app, comp, af, head_t, shank_d, shank_l, tip_d=None, tip_l=0.0,
                chamfer_head=1.2, chamfer_tip=1.0, groove_at=None, groove_len=0.6,
                groove_d=None, name="Bolt"):
    """Simplified hex-head bolt along +Z (head z 0..head_t).

    * stepper mode (tip_d < shank_d): shank to head_t+shank_l, reduced tip to
      head_t+shank_l+tip_l (thread zone shown as plain cylinder).
    * groove mode (groove_at not None): full-diameter shank up to groove_at
      under-head, relief groove (groove_len, groove_d), then shank_d to tip.
    Returns tip_z (mm).
    """
    hex_prism(app, comp, af, head_t, z0=0.0, chamfer=chamfer_head, name=name + "_hex")
    total_under = shank_l + tip_l
    if groove_at is not None:
        cylinder(app, comp, shank_d, head_t, head_t + groove_at, name + "_shank")
        cylinder(app, comp, groove_d or (shank_d - 0.6), head_t + groove_at, head_t + groove_at + groove_len, name + "_groove")
        cylinder(app, comp, shank_d, head_t + groove_at + groove_len, head_t + total_under, name + "_tip")
        rtip = shank_d / 2.0
    elif tip_d is not None and abs(tip_d - shank_d) > 0.01:
        cylinder(app, comp, shank_d, head_t, head_t + shank_l, name + "_shank")
        cylinder(app, comp, tip_d, head_t + shank_l, head_t + total_under, name + "_thread")
        rtip = tip_d / 2.0
    else:
        cylinder(app, comp, shank_d, head_t, head_t + total_under, name + "_shank")
        rtip = shank_d / 2.0
    tip_z = head_t + total_under
    if chamfer_tip:
        def tip_edge(e):
            if e.CurveType != 5124:
                return False
            g = e.Geometry
            return abs(g.Radius * 10 - rtip) < 0.15 and abs(g.Center.Z * 10 - tip_z) < 0.15

        chamfer_edges(comp, tip_edge, chamfer_tip, "tip chamfer")
    return tip_z
