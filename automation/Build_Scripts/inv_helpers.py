"""
inv_helpers.py - High-level helpers for driving Autodesk Inventor from Python (win32com).

Conventions
-----------
* Inventor's internal length unit is CENTIMETER. All helper functions here take
  MILLIMETERS (the `_mm` suffix / `dist_mm` args) and convert internally.
* Use `inventor_bridge.connect()` to get `app`, then call helpers with `app` and
  document/component objects.

Typical flow
------------
    from inventor_bridge import connect
    from inv_helpers import *
    app = connect()
    doc = new_part(app)
    comp = doc.ComponentDefinition
    sk = add_sketch(comp, "XY")
    rect_mm(app, sk, 0, 0, 100, 60)          # centred rectangle 100x60 mm
    extrude_mm(comp, sk, 20)                 # join, +Z, 20 mm
    ...
    save_doc(doc, r"C:\\...\\part.ipt")
    export_file(app, doc, r"C:\\...\\part.step")
"""

import math
import os
import time

import win32com.client
from win32com.client import constants as C

# --------------------------------------------------------------------------- #
# units / small utilities
# --------------------------------------------------------------------------- #

def mm(v):
    """millimeters -> centimeters (Inventor internal length unit)"""
    return v / 10.0


def cast(obj, cls):
    """Cast an early-bound COM wrapper to a more specific Inventor class
    (e.g. 'PartDocument', 'AssemblyDocument', 'DrawingDocument', 'TranslatorAddIn')."""
    return win32com.client.CastTo(obj, cls)


def _p(v):
    return (v.x, v.y, v.z) if hasattr(v, "z") else (v.x, v.y)


# --------------------------------------------------------------------------- #
# documents
# --------------------------------------------------------------------------- #

def _template(app, doc_type, template=None):
    if template:
        return template
    return app.FileManager.GetTemplateFile(doc_type)


def new_part(app, template=None):
    """Create a new part document; returns PartDocument."""
    doc = app.Documents.Add(C.kPartDocumentObject, _template(app, C.kPartDocumentObject, template), True)
    return cast(doc, "PartDocument")


def new_assembly(app, template=None):
    """Create a new assembly document; returns AssemblyDocument."""
    doc = app.Documents.Add(C.kAssemblyDocumentObject, _template(app, C.kAssemblyDocumentObject, template), True)
    return cast(doc, "AssemblyDocument")


def new_drawing(app, template=None):
    """Create a new drawing document; returns DrawingDocument."""
    doc = app.Documents.Add(C.kDrawingDocumentObject, _template(app, C.kDrawingDocumentObject, template), True)
    return cast(doc, "DrawingDocument")


def active_doc(app):
    """Return ActiveDocument cast to its concrete class (PartDocument/AssemblyDocument/DrawingDocument)."""
    d = app.ActiveDocument
    tid = d._oleobj_.GetTypeInfo().GetDocumentation(-1)[0]
    return cast(d, tid)


def open_doc(app, path, visible=True):
    """Open a document from disk (returns concrete Document)."""
    doc = app.Documents.Open(path, visible)
    tid = doc._oleobj_.GetTypeInfo().GetDocumentation(-1)[0]
    return cast(doc, tid)


def close_all(app, skip_save=True):
    """Close every open document without saving prompts."""
    for i in range(app.Documents.Count, 0, -1):
        try:
            app.Documents.Item(i).Close(skip_save)
        except Exception as e:
            print("close warn:", e)


# --------------------------------------------------------------------------- #
# sketches
# --------------------------------------------------------------------------- #

_PLANES = {"YZ": 1, "XZ": 2, "XY": 3}


def plane(comp, key="XY"):
    """Get a standard origin work plane. key: 'XY' | 'XZ' | 'YZ' | 1-based index."""
    if isinstance(key, str):
        key = _PLANES[key.upper()]
    return comp.WorkPlanes.Item(int(key))


def add_sketch(comp, plane_key="XY", name=None):
    """Create a new 2D sketch on an origin plane (or pass a WorkPlane/PlanarEntity object)."""
    pl = plane(comp, plane_key) if not hasattr(plane_key, "Type") else plane_key
    sk = comp.Sketches.Add(pl)
    if name:
        sk.Name = name
    return sk


def add_sketch_on_plane(comp, workplane, name=None):
    """Create a 2D sketch on any work plane object (e.g. offset plane)."""
    sk = comp.Sketches.Add(workplane)
    if name:
        sk.Name = name
    return sk


def offset_workplane(comp, base_plane, offset_mm, name=None):
    """Create an offset work plane parallel to `base_plane` (WorkPlane object or 'XY'/'XZ'/'YZ')."""
    base = plane(comp, base_plane) if isinstance(base_plane, str) else base_plane
    wp = comp.WorkPlanes.AddByPlaneAndOffset(base, mm(offset_mm), False)
    if name:
        wp.Name = name
    return wp


def _p2(app, x_mm, y_mm):
    return app.TransientGeometry.CreatePoint2d(mm(x_mm), mm(y_mm))


def line_mm(app, sketch, x1, y1, x2, y2):
    return sketch.SketchLines.AddByTwoPoints(_p2(app, x1, y1), _p2(app, x2, y2))


def rect_mm(app, sketch, cx, cy, w, h):
    """Add an axis-aligned rectangle centred at (cx, cy) with width w, height h (mm).
    Returns the SketchLines collection (4 lines)."""
    p1 = _p2(app, cx - w / 2.0, cy - h / 2.0)
    p2 = _p2(app, cx + w / 2.0, cy + h / 2.0)
    return sketch.SketchLines.AddAsTwoPointRectangle(p1, p2)


def rect_corners_mm(app, sketch, x1, y1, x2, y2):
    """Rectangle by opposite corners (mm)."""
    return sketch.SketchLines.AddAsTwoPointRectangle(_p2(app, x1, y1), _p2(app, x2, y2))


def circle_mm(app, sketch, cx, cy, d):
    """Circle centred (cx, cy) with diameter d (mm)."""
    center = _p2(app, cx, cy)
    return sketch.SketchCircles.AddByCenterRadius(center, mm(d) / 2.0)


def ellipse_mm(app, sketch, cx, cy, major_d, minor_d):
    center = _p2(app, cx, cy)
    return sketch.SketchEllipses.Add(center, mm(major_d) / 2.0, mm(minor_d) / 2.0)


def arc_mm(app, sketch, cx, cy, radius_mm, start_deg, end_deg):
    """Circular arc: centre (cx, cy), radius, from start angle to end angle (degrees, CCW)."""
    center = _p2(app, cx, cy)
    r = mm(radius_mm)
    sp = app.TransientGeometry.CreatePoint2d(center.X + r * math.cos(math.radians(start_deg)),
                                             center.Y + r * math.sin(math.radians(start_deg)))
    ep = app.TransientGeometry.CreatePoint2d(center.X + r * math.cos(math.radians(end_deg)),
                                             center.Y + r * math.sin(math.radians(end_deg)))
    return sketch.SketchArcs.AddByCenterStartEndPoint(center, sp, ep, False)


def slot_mm(app, sketch, cx, cy, length_mm, width_mm, horizontal=True):
    """Obround slot centred at (cx, cy): overall length and width in mm.
    Returns the SketchSlot (SketchSlots.AddSlot(c1, c2, r, 0, 0, False) - horizontal)."""
    r = mm(width_mm) / 2.0
    half = mm(length_mm) / 2.0
    tg = app.TransientGeometry
    if horizontal:
        c1 = tg.CreatePoint2d(mm(cx) - half + r, mm(cy))
        c2 = tg.CreatePoint2d(mm(cx) + half - r, mm(cy))
    else:
        c1 = tg.CreatePoint2d(mm(cx), mm(cy) - half + r)
        c2 = tg.CreatePoint2d(mm(cx), mm(cy) + half - r)
    return sketch.SketchSlots.AddSlot(c1, c2, r, 0.0, 0.0)


def polyline_mm(app, sketch, pts, close=True):
    """Add connected lines through pts (list of (x, y) in mm). Optionally close back to first point."""
    lines = []
    pts = list(pts)
    if close:
        pts = pts + [pts[0]]
    prev = _p2(app, *pts[0])
    for x, y in pts[1:]:
        cur = _p2(app, x, y)
        lines.append(sketch.SketchLines.AddByTwoPoints(prev, cur))
        prev = cur
    return lines


def point_mm(app, sketch, x, y):
    return sketch.SketchPoints.Add(_p2(app, x, y))


def profile(sketch, solid=True):
    """Create a Profile from a sketch: AddForSolid for closed regions, else AddForSurface."""
    return sketch.Profiles.AddForSolid() if solid else sketch.Profiles.AddForSurface()


# --------------------------------------------------------------------------- #
# features
# --------------------------------------------------------------------------- #

_OPS = {
    "join": "kJoinOperation",
    "cut": "kCutOperation",
    "intersect": "kIntersectOperation",
    "new": "kNewBodyOperation",
    "newbody": "kNewBodyOperation",
    "surface": "kSurfaceOperation",
}
_DIRS = {
    "positive": "kPositiveExtentDirection",
    "negative": "kNegativeExtentDirection",
    "symmetric": "kSymmetricExtentDirection",
}


def extrude_mm(comp, sketch_or_profile, dist_mm, operation="join", direction="positive",
               through_all=False, sketch=None, taper_deg=0.0):
    """Extrude a sketch/profile.

    sketch_or_profile : Sketch or Profile returned by profile(sketch)
    dist_mm           : distance in mm (ignored when through_all=True)
    operation         : 'join' | 'cut' | 'intersect' | 'new' | 'surface'
    direction         : 'positive' | 'negative' | 'symmetric'
    through_all       : if True use 'through all' extent
    sketch            : optional sketch to auto-create its solid profile
    """
    if hasattr(sketch_or_profile, "Profiles"):          # it's a Sketch
        prof = sketch_or_profile.Profiles.AddForSolid()
    else:
        prof = sketch_or_profile
    op = getattr(C, _OPS.get(operation, operation))
    d = getattr(C, _DIRS.get(direction, direction))
    ext_def = comp.Features.ExtrudeFeatures.CreateExtrudeDefinition(prof, op)
    if through_all:
        ext_def.SetThroughAllExtent(d)
    else:
        if taper_deg:
            ext_def.SetDistanceExtent(mm(dist_mm), d)
            try:
                ext_def.TaperAngle = math.radians(taper_deg)
            except Exception:
                pass
        else:
            ext_def.SetDistanceExtent(mm(dist_mm), d)
    return comp.Features.ExtrudeFeatures.Add(ext_def)


def edge_collection(comp, edges):
    """Build an EdgeCollection from a list of Edge objects (needed by Fillet/Chamfer APIs;
    a plain ObjectCollection raises 'Type mismatch')."""
    ec = comp.Application.TransientObjects.CreateEdgeCollection()
    for e in edges:
        ec.Add(e)
    return ec


def fillet_constant_mm(comp, edges, radius_mm):
    """Constant-radius fillet on a list of edges. Returns FilletFeature."""
    return comp.Features.FilletFeatures.AddSimple(edge_collection(comp, edges), mm(radius_mm))


def chamfer_mm(comp, edges, distance_mm):
    """Equal-distance chamfer on a list of edges. Returns ChamferFeature."""
    return comp.Features.ChamferFeatures.AddUsingDistance(edge_collection(comp, edges), mm(distance_mm))


def body_edges(comp, body_index=1):
    """Return all edges of a solid body (SurfaceBodies.Item(n).Edges) as a Python list."""
    body = comp.SurfaceBodies.Item(body_index)
    return [body.Edges.Item(i) for i in range(1, body.Edges.Count + 1)]


def edges_where(comp, pred, body_index=1):
    """Collect edges whose StartVertex/StopVertex Points satisfy pred(start_point, stop_point)."""
    out = []
    for e in body_edges(comp, body_index):
        try:
            if pred(e.StartVertex.Point, e.StopVertex.Point):
                out.append(e)
        except Exception:
            pass
    return out


def fillet_methods(comp):
    return [m for m in dir(comp.Features.FilletFeatures) if not m.startswith("_")]


# --------------------------------------------------------------------------- #
# parameters / iProperties
# --------------------------------------------------------------------------- #

def user_param(doc, name, expression):
    """Create (or update) a user parameter, e.g. user_param(doc, 'Width', '120 mm')."""
    comp = doc.ComponentDefinition
    params = comp.Parameters.UserParameters
    try:
        p = params.Item(name)
        p.Expression = expression
    except Exception:
        p = params.Add(name, expression, C.kCustomParameterType)
    return p


def set_param(doc, name, expression):
    """Set a model or user parameter by name (value as expression string with units, e.g. '50 mm')."""
    comp = doc.ComponentDefinition
    try:
        p = comp.Parameters.Item(name)
    except Exception:
        p = comp.Parameters.UserParameters.Item(name)
    p.Expression = expression
    return p


def list_params(doc):
    out = []
    for p in doc.ComponentDefinition.Parameters:
        out.append((p.Name, p.Expression, p.Value))
    return out


def set_material(comp, material_name):
    """Assign a material from the active document's material library, e.g. 'Steel, Mild'."""
    lib = comp.Document.MaterialLibrary if hasattr(comp.Document, "MaterialLibrary") else None
    if lib is None:
        lib = comp.MaterialLibrary
    # try by name through the Material object on the component definition
    mats = lib.Materials
    for m in mats:
        if m.Name.lower() == material_name.lower():
            comp.Material = m
            return m
    raise KeyError(f"material not found: {material_name}")


# --------------------------------------------------------------------------- #
# save / export
# --------------------------------------------------------------------------- #

_STEP = "{90AF7F40-0C01-11D5-8E83-0010B541CD80}"
_STL = "{533E9A98-FC3B-11D4-8E7E-0010B541CD80}"
_PDF = "{0AC6FD96-2F4D-42CE-8BE0-8AEA580399E4}"
_DXF = "{C24E3AC4-122E-11D5-8E91-0010B541CD80}"
_IGES = "{90AF7F44-0C01-11D5-8E83-0010B541CD80}"
_DWF = "{0AC6FD95-2F4D-42CE-8BE0-8AEA580399E4}"
_DWFX = "{0AC6FD97-2F4D-42CE-8BE0-8AEA580399E4}"
_OBJ = "{F539FB09-FC01-4260-A429-1818B14D6BAC}"
_GLTF = "{856E3C5D-A1F4-4B86-A6C0-8B849C0C8BE0}"
_FUSION = None  # optional

_EXT_TRANSLATORS = {
    ".step": _STEP, ".stp": _STEP,
    ".stl": _STL,
    ".pdf": _PDF,
    ".dxf": _DXF, ".dwg": _DXF,
    ".igs": _IGES, ".iges": _IGES,
    ".dwf": _DWF, ".dwfx": _DWFX,
    ".obj": _OBJ,
    ".gltf": _GLTF, ".glb": _GLTF,
}


def save_doc(doc, path, overwrite=True):
    """Save a document to a native Inventor format (.ipt/.iam/.idw/.dwg)."""
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not overwrite and os.path.exists(path):
        raise FileExistsError(path)
    doc.SaveAs(path, False)
    return path


def export_file(app, doc, path, options=None):
    """Export a document via Inventor translator add-ins. Format chosen by file extension.
    Supported: .step/.stp, .stl, .pdf, .dxf, .igs/.iges, .dwf, .dwfx, .obj, .gltf/.glb.
    Returns absolute path."""
    path = os.path.abspath(path)
    ext = os.path.splitext(path)[1].lower()
    if ext not in _EXT_TRANSLATORS:
        raise ValueError(f"no translator known for {ext}")
    ai = cast(app.ApplicationAddIns.ItemById(_EXT_TRANSLATORS[ext]), "TranslatorAddIn")
    ctx = app.TransientObjects.CreateTranslationContext()
    ctx.Type = C.kFileBrowseIOMechanism
    opts = app.TransientObjects.CreateNameValueMap()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    medium = app.TransientObjects.CreateDataMedium()
    medium.FileName = path
    # some translators expose save options (STL throws on HasSaveCopyAsOptions -> ignore).
    # HasSaveCopyAsOptions fills `opts` with default option names; overwrite them with SetValue
    # (e.g. PDF: {"Publish_All_Sheets": 1, "All_Color_AS_Black": 0}).
    if options:
        try:
            ai.HasSaveCopyAsOptions(doc, ctx, opts)
        except Exception:
            pass
        for k, v in options.items():
            try:
                opts.SetValue(k, v)
            except Exception:
                try:
                    opts.Add(k, v)
                except Exception as e:
                    print("export option warn:", k, str(e)[:60])
    ai.SaveCopyAs(doc, ctx, opts, medium)
    return path


# --------------------------------------------------------------------------- #
# view / screenshot helpers
# --------------------------------------------------------------------------- #

def zoom_all(app):
    try:
        app.ActiveView.Fit()
    except Exception as e:
        print("zoom_all warn:", e)
    time.sleep(0.6)


def run_cmd(app, internal_name):
    app.CommandManager.ControlDefinitions.Item(internal_name).Execute()


def iso_view(app, direction=(1.0, -1.0, 0.9), up=(0.0, 0.0, 1.0), fit=True):
    """Position the camera in an isometric-like view looking at the model centre.
    direction = vector from target toward the eye (model X,Y,Z; e.g. (1,-1,1) front-right-top)."""
    doc = active_doc(app)
    rb = doc.ComponentDefinition.RangeBox
    mn, mx = rb.MinPoint, rb.MaxPoint
    cx, cy, cz = (mn.X + mx.X) / 2.0, (mn.Y + mx.Y) / 2.0, (mn.Z + mx.Z) / 2.0
    diag = math.sqrt((mx.X - mn.X) ** 2 + (mx.Y - mn.Y) ** 2 + (mx.Z - mn.Z) ** 2)
    tg_ = app.TransientGeometry
    cam = app.ActiveView.Camera
    dx, dy, dz = direction
    n = math.sqrt(dx * dx + dy * dy + dz * dz)
    cam.Perspective = False
    cam.Target = tg_.CreatePoint(cx, cy, cz)
    cam.Eye = tg_.CreatePoint(cx + dx / n * diag * 2.2, cy + dy / n * diag * 2.2, cz + dz / n * diag * 2.2)
    cam.UpVector = tg_.CreateUnitVector(*up)
    cam.ApplyWithoutTransition()
    if fit:
        app.ActiveView.Fit()
    time.sleep(0.8)


def save_view_image(app, out_png, width=1600, height=1000):
    """Render the active Inventor viewport directly to PNG (no screen capture, no focus stealing)."""
    out_png = os.path.abspath(out_png)
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    app.ActiveView.SaveAsBitmap(out_png, width, height)
    return out_png


def snapshot(app, out_png, zoom=True, focus=True):
    """Capture a full-screen PNG for visual verification. Briefly brings Inventor to the
    front (restoring the previously active window afterwards), optionally zooms to fit."""
    from inventor_bridge import focus_inventor, restore_focus, screenshot
    prev = None
    if focus:
        prev = focus_inventor()
        time.sleep(1.2)
    if zoom:
        zoom_all(app)
        time.sleep(0.8)
    out = screenshot(out_png)
    if prev:
        restore_focus(prev)
    return out
