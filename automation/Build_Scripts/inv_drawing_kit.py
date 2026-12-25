"""Fast, reusable drawing helpers for Inventor COM (win32com) drawing views.

Key facts encoded here:
* HLR cylindrical silhouette edges appear as edge-on CIRC (CurveType 5124) with
  no usable radius; their CenterPoint is the midpoint of the straight line.
* 3D part edges: line=5122, arc/circle=5124; drawing curves: line=5123/5128,
  circle=5124, arc=5125.
* Dimension text override: set HideValue=True, then Text.FormattedText='Ø45'.
* PDF translator exports only the active sheet -> export each sheet, merge with pymupdf.
"""
import os, math, time
import pymupdf
from inv_helpers import *

TEMPLATE_IDW = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\en-US\Metric\ISO.idw"
HLR = C.kHiddenLineDrawingViewStyle
HLR0 = C.kHiddenLineRemovedDrawingViewStyle
SH = C.kShadedDrawingViewStyle


def p2(x, y):
    return app.TransientGeometry.CreatePoint2d(x, y)


def add_view(sheet, doc, cx, cy, scale, orient, style=HLR):
    v = sheet.DrawingViews.AddBaseView(doc, p2(cx, cy), scale, orient, style, "", None, None)
    time.sleep(0.7)
    return v


def add_projected(base, cx, cy, scale, style=HLR):
    v = base.Parent.DrawingViews.AddProjectedView(base, p2(cx, cy), style, scale)
    time.sleep(0.8)
    return v


def set_title_props(doc, title, partno, desc=""):
    try:
        doc.PropertySets.Item("Inventor Summary Information").Item("Title").Value = title
        doc.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = partno
        if desc:
            doc.PropertySets.Item("Design Tracking Properties").Item("Description").Value = desc
    except Exception as e:
        print("iProps warn:", str(e)[:100])


# --------------------------------------------------------------------------- curves
def _items(v):
    dc = v.DrawingCurves
    return [dc.Item(i) for i in range(1, dc.Count + 1)]


def lines_of(v):
    out = []
    for c in _items(v):
        if c.CurveType not in (5123, 5128):
            continue
        try:
            if c.StartPoint is not None and c.EndPoint is not None:
                out.append(c)
        except Exception:
            pass
    return out


def circles_of(v, include_edgeon=True):
    """Return list of (r_or_None, cx, cy, curve). r=None for edge-on pseudo circles."""
    out = []
    for c in _items(v):
        if c.CurveType != 5124:
            continue
        try:
            cp = c.CenterPoint
        except Exception:
            continue
        r = None
        try:
            r = c.Segments.Item(1).Geometry.Radius
        except Exception:
            pass
        if r is None and not include_edgeon:
            continue
        out.append((r, cp.X, cp.Y, c))
    return out


def arcs_of(v):
    out = []
    for c in _items(v):
        if c.CurveType != 5125:
            continue
        try:
            cp, sp = c.CenterPoint, c.StartPoint
            if cp is None or sp is None:
                continue
            out.append((math.hypot(sp.X - cp.X, sp.Y - cp.Y), cp.X, cp.Y, c))
        except Exception:
            pass
    return out


def find_pc(v, cx, cy, tol=0.06):
    """Find an edge-on projected circle (or real circle) by its CenterPoint. Use gi(c, kCenterPointIntent)."""
    for r, x, y, c in circles_of(v, True):
        if abs(x - cx) < tol and abs(y - cy) < tol:
            return c
    raise LookupError(f"projected circle center ({cx:.3f},{cy:.3f}) not found")


def find_circle(v, cx, cy, r, tol=0.08):
    for rr, x, y, c in circles_of(v, False):
        if rr is not None and abs(x - cx) < tol and abs(y - cy) < tol and abs(rr - r) < 0.08:
            return c
    raise LookupError(f"circle ({cx:.3f},{cy:.3f},r{r:.3f}) not found; real circles={[(round(a,2),round(b,2),round(c,2)) for a,b,c,_ in circles_of(v, False)]}")


def find_arc(v, cx, cy, r, tol=0.08):
    for rr, x, y, c in arcs_of(v):
        if abs(x - cx) < tol and abs(y - cy) < tol and abs(rr - r) < 0.08:
            return c
    raise LookupError(f"arc ({cx:.3f},{cy:.3f},r{r:.3f}) not found")


def find_hline(v, y, x_lo, x_hi, tol=0.06):
    for c in lines_of(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.Y - ep.Y) < 0.03 and abs(sp.Y - y) < tol:
            lo, hi = sorted((sp.X, ep.X))
            if lo <= x_lo + tol and hi >= x_hi - tol:
                return c
    raise LookupError(f"hline y={y:.3f} x={x_lo:.3f}..{x_hi:.3f} not found")


def find_vline(v, x, y_lo, y_hi, tol=0.06):
    for c in lines_of(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.X - ep.X) < 0.03 and abs(sp.X - x) < tol:
            lo, hi = sorted((sp.Y, ep.Y))
            if lo <= y_lo + tol and hi >= y_hi - tol:
                return c
    raise LookupError(f"vline x={x:.3f} y={y_lo:.3f}..{y_hi:.3f} not found")


def dump_curves(v, title="view", max_rows=160):
    """One-shot diagnostic: prints H/V lines, diagonal segments, pseudo/real circles and arcs."""
    print(f"===== {title} pos=({v.Position.X:.2f},{v.Position.Y:.2f}) W={v.Width:.3f} H={v.Height:.3f}")
    rows = []
    for c in _items(v):
        ct = c.CurveType
        if ct in (5123, 5128):
            sp, ep = c.StartPoint, c.EndPoint
            if sp is None or ep is None:
                continue
            if abs(sp.Y - ep.Y) < 0.02:
                rows.append(f"H y={sp.Y:.3f} x={min(sp.X, ep.X):.3f}..{max(sp.X, ep.X):.3f}")
            elif abs(sp.X - ep.X) < 0.02:
                rows.append(f"V x={sp.X:.3f} y={min(sp.Y, ep.Y):.3f}..{max(sp.Y, ep.Y):.3f}")
            else:
                rows.append(f"D ({sp.X:.3f},{sp.Y:.3f})->({ep.X:.3f},{ep.Y:.3f})")
        elif ct == 5124:
            try:
                cp = c.CenterPoint
                r = None
                try:
                    r = c.Segments.Item(1).Geometry.Radius
                except Exception:
                    pass
                rows.append(f"CIRC c=({cp.X:.3f},{cp.Y:.3f}) r={'edge-on' if r is None else round(r,3)}")
            except Exception:
                pass
        elif ct == 5125:
            try:
                cp, sp = c.CenterPoint, c.StartPoint
                if cp is not None and sp is not None:
                    rows.append(f"ARC c=({cp.X:.3f},{cp.Y:.3f}) r={math.hypot(sp.X-cp.X, sp.Y-cp.Y):.3f}")
            except Exception:
                pass
    for r in rows[:max_rows]:
        print(r)
    if len(rows) > max_rows:
        print(f"... ({len(rows)-max_rows} more)")


# --------------------------------------------------------------------------- dimensions
def add_linear(gd, tag, pos, i1, i2, dtype, precision=41729, dims=None):
    try:
        dm = gd.AddLinear(p2(*pos), i1, i2, dtype)
        dm.Precision = precision
        if dims is not None:
            dims.append((tag, dm))
        return dm
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:140]}")
        return None


def add_diameter(gd, gi, tag, pos, curve, precision=41729, dims=None, arrowheads_inside=False):
    try:
        dm = gd.AddDiameter(p2(*pos), gi(curve), bool(arrowheads_inside))
        dm.Precision = precision
        if dims is not None:
            dims.append((tag, dm))
        return dm
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:140]}")
        return None


def add_radius(gd, gi, tag, pos, curve, precision=41729, dims=None):
    try:
        dm = gd.AddRadius(p2(*pos), gi(curve))
        dm.Precision = precision
        if dims is not None:
            dims.append((tag, dm))
        return dm
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:140]}")
        return None


def override_text(dm, txt):
    """Replace displayed dimension text (Ø45, M22, ...). Must hide the automatic value first."""
    if dm is None:
        return
    try:
        dm.HideValue = True
        dm.Text.FormattedText = txt
    except Exception as e:
        print("  override warn:", str(e)[:100])


# --------------------------------------------------------------------------- export
def export_one_sheet_pdf(app_obj, doc, pdf_path):
    export_file(app_obj, doc, pdf_path)
    return pdf_path


def render_pdf(pdf_path, png_path, dpi=120, page=0):
    d = pymupdf.open(pdf_path)
    d[page].get_pixmap(dpi=dpi).save(png_path)
    d.close()


def export_drawing_package(app_obj, d, sheet_specs, out_base, tmp_dir, dpi=120):
    """Export a multi-sheet drawing to a single merged PDF + one PNG per sheet.

    sheet_specs: list of (sheet_index_1_based, visible_png_path) in package order.
    Saves out_base.idw, out_base.pdf and renders each sheet PNG to the given path.
    """
    os.makedirs(tmp_dir, exist_ok=True)
    idw = out_base + ".idw"
    pdf = out_base + ".pdf"
    save_doc(d, idw)
    tmp_pdfs = []
    for idx, _ in sheet_specs:
        d.Sheets.Item(idx).Activate()
        time.sleep(0.5)
        tp = os.path.join(tmp_dir, f"{os.path.basename(out_base)}_s{idx}.pdf")
        export_file(app_obj, d, tp)
        tmp_pdfs.append(tp)
    merged = pymupdf.open()
    for tp in tmp_pdfs:
        src = pymupdf.open(tp)
        merged.insert_pdf(src)
        src.close()
    merged.save(pdf)
    total = merged.page_count
    merged.close()
    doc = pymupdf.open(pdf)
    for k, (_, png) in enumerate(sheet_specs):
        doc[k].get_pixmap(dpi=dpi).save(png)
    doc.close()
    try:
        d.Sheets.Item(sheet_specs[0][0]).Activate()
        d.Save()
    except Exception:
        pass
    print(f"EXPORTED {idw} | {pdf} ({total} pages)")
    return pdf


def save_to_available(path):
    """If the target is locked (e.g. open in Acrobat), return a versioned alternative filename."""
    if not os.path.exists(path):
        return path
    try:
        with open(path, "r+b"):
            return path
    except Exception:
        root, ext = os.path.splitext(path)
        for k in range(1, 20):
            cand = f"{root}_v{k}{ext}"
            if not os.path.exists(cand):
                return cand
        raise


# --------------------------------------------------------------------------- view transforms
def sheet_xy(cx, cy, scale, u, v, uc=0.0, vc=0.0):
    """Sheet cm coords for model u,v (mm) in a view centred (cx,cy) scale s, bbox centre (uc,vc).
    Example front view (X horizontal, Z up): sheet_xy(cx, cy, s, X, Z, 0, Z_mid)."""
    f = scale / 10.0
    return (cx + (u - uc) * f, cy + (v - vc) * f)
