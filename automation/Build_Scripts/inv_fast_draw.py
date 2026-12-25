"""Fast drawing kit for Inventor COM automation (no-probe workflow).

Goals
-----
* Resolve drawing-curve intents from model-space coordinates (``mp``) robustly:
  split lines at centrelines, edge-on pseudo circles, pseudo-arc straight edges,
  arc selection by midpoint, endpoint intents by target point.
* Check every dimension against the REAL measured model value
  (``GeneralDimension.ModelValue`` cm -> mm) and auto-format decimal values
  (e.g. 5.5, 10.8, 12.2) because setting ``Precision`` to 1 decimal is not
  honoured reliably by Inventor for these cases.
* Record every dimension in a JSON manifest (``dim_manifest``) so the QA
  script can verify that 100 % of dimensions were OK.
* Dump all view curves to JSON when a lookup fails (``fail_dump``), so the
  next iteration never needs a separate probe run.
* Standard sheet helpers: ISO A3 template, iProperties, header, notes, export
  IDW + PDF + PNG in one call.

All lengths in the public API are millimetres unless noted; sheet coordinates
are in centimetres (Inventor drawing sheet unit).
"""
import os, json, math, time, datetime
import pymupdf
from inv_helpers import *
import inv_drawing_kit as kit

app = None
TEMPLATE = kit.TEMPLATE_IDW
HLR = kit.HLR          # hidden lines shown (dashed)
HLR0 = kit.HLR0        # hidden lines removed
SH = kit.SH

_MANIFEST = {"job": "", "sheet": "", "started": "", "dims": []}


def bind(a):
    global app
    app = a
    kit.app = a


def p2(x, y):
    return app.TransientGeometry.CreatePoint2d(x, y)


# ============================================================================
# Sheets / views / text
# ============================================================================
def new_sheet(title, partno, desc, rev="A", author="OpenCode / Inventor 2027"):
    """Create a new drawing from the ISO template and fill iProperties."""
    d = new_drawing(app, TEMPLATE)
    s = d.Sheets.Item(1)
    for ps_name, pairs in [
        ("Inventor Summary Information", {"Title": title, "Author": author, "Revision Number": rev}),
        ("Design Tracking Properties", {"Part Number": partno, "Description": desc}),
    ]:
        try:
            ps = d.PropertySets.Item(ps_name)
            for k, v in pairs.items():
                ps.Item(k).Value = v
        except Exception as e:
            print("  iProps warn", str(e)[:80])
    return d, s


def add_view(s, doc, cx, cy, scale, orient, style=None, settle=0.7):
    style = HLR if style is None else style
    v = s.DrawingViews.AddBaseView(doc, p2(cx, cy), scale, orient, style, "", None, None)
    time.sleep(settle)
    return v


def add_proj(s, base, cx, cy, style=None, settle=0.8):
    style = HLR if style is None else style
    v = s.DrawingViews.AddProjectedView(base, p2(cx, cy), style)
    time.sleep(settle)
    return v


def add_iso(s, doc, cx, cy, scale, cam=(0.8, -1.0, 0.65), up=(0, 0, 1), style=None, set_camera=True):
    """Place a shaded current-view. With set_camera=True the camera is saved to the model doc first."""
    style = SH if style is None else style
    if set_camera:
        iso_view(app, cam, up=up)
        try:
            doc.Save()
        except Exception as e:
            print("  iso save warn", str(e)[:80])
        time.sleep(0.3)
    v = s.DrawingViews.AddBaseView(doc, p2(cx, cy), scale, C.kCurrentViewOrientation, style, "", None, None)
    time.sleep(0.9)
    return v


def mp(v, x_mm, y_mm, z_mm):
    """Model point (mm) -> sheet coordinates (cm) using the view's transform."""
    p = app.TransientGeometry.CreatePoint(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)
    sp = v.ModelToSheetSpace(p)
    return (sp.X, sp.Y)


def header(s, t1, t2):
    gn = s.DrawingNotes.GeneralNotes
    gn.AddFitted(p2(2.2, 28.15), f"<StyleOverride FontSize='0.48'>{t1}</StyleOverride>")
    gn.AddFitted(p2(2.2, 27.55), f"<StyleOverride FontSize='0.27'>{t2}</StyleOverride>")
    return gn


def note(s, x, y, text, size=None):
    gn = s.DrawingNotes.GeneralNotes
    if size:
        gn.AddFitted(p2(x, y), f"<StyleOverride FontSize='{size}'>{text}</StyleOverride>")
    else:
        gn.AddFitted(p2(x, y), text)


# ============================================================================
# Curve lookup (robust resolvers)
# ============================================================================
def lines(v):
    return kit.lines_of(v)


def _parse_num(t):
    try:
        s0 = str(t).strip()
        for sym in ("Ø", "⌀", "ø", "n", "R", "r"):
            s0 = s0.replace(sym, "")
        return float(s0.split()[0])
    except Exception:
        return None


def hline(v, y, x=None, span=None, tol=0.10, min_len=0.0, slack=0.15):
    """Horizontal drawing line at sheet y (cm).

    x    : probe x coordinate (cm) that must lie on the segment (handles lines
           split at a centreline / extension line).
    span : (lo, hi) sheet x-interval that the segment must cover (slack 0.15).
    """
    best = None
    for c in lines(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.Y - ep.Y) > 0.02:
            continue
        yy = 0.5 * (sp.Y + ep.Y)
        lo, hi = sorted((sp.X, ep.X))
        d = abs(yy - y)
        if d > tol or (hi - lo) < min_len:
            continue
        if x is not None and not (lo - 0.04 <= x <= hi + 0.04):
            continue
        if span is not None:
            if lo > span[0] + slack or hi < span[1] - slack:
                continue
        score = d - 0.001 * (hi - lo)
        if best is None or score < best[0]:
            best = (score, c)
    if best is None:
        raise LookupError(f"hline y={y:.3f} x={x} span={span}")
    return best[1]


def vline(v, x, y=None, span=None, tol=0.10, min_len=0.0, slack=0.15):
    """Vertical drawing line at sheet x (cm).  y = probe y on the segment."""
    best = None
    for c in lines(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.X - ep.X) > 0.02:
            continue
        xx = 0.5 * (sp.X + ep.X)
        lo, hi = sorted((sp.Y, ep.Y))
        d = abs(xx - x)
        if d > tol or (hi - lo) < min_len:
            continue
        if y is not None and not (lo - 0.04 <= y <= hi + 0.04):
            continue
        if span is not None:
            if lo > span[0] + slack or hi < span[1] - slack:
                continue
        score = d - 0.001 * (hi - lo)
        if best is None or score < best[0]:
            best = (score, c)
    if best is None:
        raise LookupError(f"vline x={x:.3f} y={y} span={span}")
    return best[1]


def pseudo(v, cx, cy, tol=0.12):
    """Edge-on circle (CurveType 5124 with no radius) by its projected centre."""
    best = None
    for r, x, y, c in kit.circles_of(v, True):
        if r is not None:
            continue
        d = math.hypot(x - cx, y - cy)
        if d <= tol and (best is None or d < best[0]):
            best = (d, c)
    if best is None:
        cand = [(round(x, 2), round(y, 2)) for r, x, y, _ in kit.circles_of(v, True) if r is None]
        raise LookupError(f"pseudo ({cx:.2f},{cy:.2f}) cand={cand[:12]}")
    return best[1]


def circle(v, cx, cy, r=None, tolpos=0.12, tolrad=0.15):
    """Real circle by centre (and optional radius)."""
    best = None
    for rr, x, y, c in kit.circles_of(v, False):
        if rr is None:
            continue
        d = math.hypot(x - cx, y - cy) + (abs(rr - r) if r is not None else 0.0)
        if abs(x - cx) <= tolpos and abs(y - cy) <= tolpos and (r is None or abs(rr - r) <= tolrad):
            if best is None or d < best[0]:
                best = (d, c)
    if best is None:
        cand = [(round(x, 2), round(y, 2), round(rr, 2)) for rr, x, y, _ in kit.circles_of(v, False)]
        raise LookupError(f"circle ({cx:.2f},{cy:.2f},r{r}) cand={cand[:12]}")
    return best[1]


def arc(v, cx, cy, r=None, mid=None, angle=None, tol=0.15, tolrad=0.2):
    """Arc by centre/radius, optionally choosing by MidPoint target or mid-angle (deg)."""
    best = None
    for rr, x, y, c in kit.arcs_of(v):
        if abs(x - cx) > tol or abs(y - cy) > tol:
            continue
        if r is not None and abs(rr - r) > tolrad:
            continue
        d = math.hypot(x - cx, y - cy) + (abs(rr - r) if r is not None else 0.0)
        if mid is not None:
            try:
                m = c.MidPoint
                d += math.hypot(m.X - mid[0], m.Y - mid[1])
            except Exception:
                d += 50.0
        elif angle is not None:
            tx = cx + rr * math.cos(math.radians(angle))
            ty = cy + rr * math.sin(math.radians(angle))
            try:
                m = c.MidPoint
                d += math.hypot(m.X - tx, m.Y - ty)
            except Exception:
                d += 50.0
        if best is None or d < best[0]:
            best = (d, c)
    if best is None:
        cand = [(round(x, 2), round(y, 2), round(rr, 2)) for rr, x, y, _ in kit.arcs_of(v)]
        raise LookupError(f"arc ({cx:.2f},{cy:.2f},r{r},mid={mid},ang={angle}) cand={cand[:14]}")
    return best[1]


def curve_at(v, p1, p2, tol=0.08):
    """Any curve (line, arc, pseudo-arc) whose endpoints are p1 and p2 (sheet cm)."""
    for c in kit._items(v):
        try:
            sp, ep = c.StartPoint, c.EndPoint
            if sp is None or ep is None:
                continue
        except Exception:
            continue
        if (abs(sp.X - p1[0]) < tol and abs(sp.Y - p1[1]) < tol and
                abs(ep.X - p2[0]) < tol and abs(ep.Y - p2[1]) < tol):
            return c
        if (abs(sp.X - p2[0]) < tol and abs(sp.Y - p2[1]) < tol and
                abs(ep.X - p1[0]) < tol and abs(ep.Y - p1[1]) < tol):
            return c
    raise LookupError(f"curve_at {p1}->{p2}")


# ============================================================================
# Intent helpers
# ============================================================================
def gi(s, curve, intent=None):
    if intent is None:
        return s.CreateGeometryIntent(curve)
    return s.CreateGeometryIntent(curve, intent)


def center(s, curve):
    return s.CreateGeometryIntent(curve, C.kCenterPointIntent)


def endpoint(s, curve, target=None):
    """Intent at the curve endpoint nearest to target (sheet coords); default StartPoint."""
    if target is None:
        return s.CreateGeometryIntent(curve, C.kStartPointIntent)
    sp, ep = curve.StartPoint, curve.EndPoint
    d1 = (sp.X - target[0]) ** 2 + (sp.Y - target[1]) ** 2
    d2 = (ep.X - target[0]) ** 2 + (ep.Y - target[1]) ** 2
    return s.CreateGeometryIntent(curve, C.kStartPointIntent if d1 <= d2 else C.kEndPointIntent)


def crmark(s, curve):
    try:
        s.Centermarks.Add(gi(s, curve, C.kCenterPointIntent))
    except Exception as e:
        print("  centermark warn", str(e)[:80])


# ============================================================================
# Checked dimensions + manifest
# ============================================================================
def reset_manifest(job, sheet=""):
    global _MANIFEST
    _MANIFEST = {"job": job, "sheet": sheet,
                 "started": datetime.datetime.now().isoformat(timespec="seconds"), "dims": []}


def manifest_ok():
    return all(d["ok"] for d in _MANIFEST["dims"])


def save_manifest(path):
    data = dict(_MANIFEST)
    data["dims"] = list(_MANIFEST["dims"])
    data["count"] = len(data["dims"])
    data["all_ok"] = all(d["ok"] for d in data["dims"])
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return data


def _fmt(v):
    s0 = ("%.2f" % float(v)).rstrip("0").rstrip(".")
    return s0 if s0 not in ("", "-0") else "0"


def _raw(dm):
    try:
        return dm.Text.Text
    except Exception:
        return "?"


def _model_mm(dm):
    try:
        return dm.ModelValue * 10.0
    except Exception:
        return None


def _record(kind, tag, expect, override, dm, raw, model_mm, display, ok, note=""):
    entry = {"tag": tag, "kind": kind, "expect": expect, "model_mm": None if model_mm is None else round(model_mm, 4),
             "raw": raw, "display": display, "override": override, "ok": bool(ok), "note": note}
    _MANIFEST["dims"].append(entry)
    flag = "OK" if ok else "FAIL"
    print(f"  DIM[{kind}] {tag}: expect={expect} model={None if model_mm is None else round(model_mm, 3)} "
          f"raw='{raw}' -> '{display}' [{flag}] {note}".rstrip())


def _finalize(kind, tag, dm, expect, override, note=""):
    """Verify model value & raw text, auto-override decimal values, log to manifest."""
    raw = _raw(dm)
    mv = _model_mm(dm)
    prefix = {"dia": "Ø", "rad": "R"}.get(kind, "")
    if expect is None:
        ok = True
        display = override if override is not None else raw
        if override is not None:
            kit.override_text(dm, override)
        _record(kind, tag, expect, override, dm, raw, mv, display, ok, note)
        return dm
    expect = float(expect)
    model_ok = (mv is not None and abs(mv - expect) <= 0.02)
    is_int = abs(expect - round(expect)) < 1e-6
    raw_ok = False
    try:
        rv = _parse_num(raw)
        raw_ok = rv is not None and abs(rv - expect) <= 0.051
    except Exception:
        pass
    raw_s = str(raw)
    if prefix == "":
        sym_ok = True
    elif prefix == "Ø":
        sym_ok = any(t in raw_s for t in ("Ø", "ø", "⌀", "n"))
    else:  # R
        sym_ok = ("R" in raw_s or "r" in raw_s)
    if override is not None:
        kit.override_text(dm, override)
        display = override
    elif raw_ok and sym_ok and (is_int or "." in raw_s):
        # text produced by Inventor is already correct
        display = raw
    else:
        txt = prefix + _fmt(expect)
        kit.override_text(dm, txt)
        display = txt
    _record(kind, tag, expect, override, dm, raw, mv, display, model_ok, note)
    return dm


def dim_lin(s, tag, pos, i1, i2, dtype, expect=None, override=None, prec=41729, note=""):
    try:
        gd = s.DrawingDimensions.GeneralDimensions
        dm = gd.AddLinear(p2(*pos), i1, i2, dtype)
        try:
            dm.Precision = prec
        except Exception:
            pass
        return _finalize("lin", tag, dm, expect, override, note)
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:160]}")
        _MANIFEST["dims"].append({"tag": tag, "kind": "lin", "expect": expect, "ok": False, "note": "create fail: " + str(e)[:100]})
        return None


def dim_dia(s, tag, pos, curve, expect=None, override=None, inside=False, note=""):
    try:
        gd = s.DrawingDimensions.GeneralDimensions
        try:
            dm = gd.AddDiameter(p2(*pos), gi(s, curve), bool(inside))
        except Exception:
            dm = gd.AddDiameter(p2(*pos), gi(s, curve))
        try:
            dm.Precision = 41729
        except Exception:
            pass
        return _finalize("dia", tag, dm, expect, override, note)
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:160]}")
        _MANIFEST["dims"].append({"tag": tag, "kind": "dia", "expect": expect, "ok": False, "note": "create fail: " + str(e)[:100]})
        return None


def dim_rad(s, tag, pos, curve, expect=None, override=None, note=""):
    try:
        gd = s.DrawingDimensions.GeneralDimensions
        dm = gd.AddRadius(p2(*pos), gi(s, curve))
        try:
            dm.Precision = 41729
        except Exception:
            pass
        return _finalize("rad", tag, dm, expect, override, note)
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:160]}")
        _MANIFEST["dims"].append({"tag": tag, "kind": "rad", "expect": expect, "ok": False, "note": "create fail: " + str(e)[:100]})
        return None


# ============================================================================
# View dumping (dump-on-fail)
# ============================================================================
def view_curves(v):
    """Compact JSON-able description of all drawing curves of a view."""
    out = {"width": round(v.Width, 4), "height": round(v.Height, 4), "lines": [], "circles": [], "arcs": [], "other": []}
    try:
        out["pos"] = [round(v.Position.X, 4), round(v.Position.Y, 4)]
    except Exception:
        pass
    for c in kit._items(v):
        try:
            ct = c.CurveType
        except Exception:
            continue
        try:
            if ct in (5123, 5128):
                sp, ep = c.StartPoint, c.EndPoint
                if sp is None or ep is None:
                    continue
                if abs(sp.Y - ep.Y) < 0.02:
                    out["lines"].append({"o": "H", "y": round(sp.Y, 4), "x0": round(min(sp.X, ep.X), 4), "x1": round(max(sp.X, ep.X), 4)})
                elif abs(sp.X - ep.X) < 0.02:
                    out["lines"].append({"o": "V", "x": round(sp.X, 4), "y0": round(min(sp.Y, ep.Y), 4), "y1": round(max(sp.Y, ep.Y), 4)})
                else:
                    out["lines"].append({"o": "D", "x0": round(sp.X, 4), "y0": round(sp.Y, 4), "x1": round(ep.X, 4), "y1": round(ep.Y, 4)})
            elif ct == 5124:
                cp = c.CenterPoint
                r = None
                try:
                    r = c.Segments.Item(1).Geometry.Radius
                except Exception:
                    pass
                out["circles"].append({"c": [round(cp.X, 4), round(cp.Y, 4)], "r": None if r is None else round(r, 4)})
            elif ct == 5125:
                cp, sp, ep = c.CenterPoint, c.StartPoint, c.EndPoint
                mid = None
                try:
                    m = c.MidPoint
                    mid = [round(m.X, 4), round(m.Y, 4)]
                except Exception:
                    pass
                if cp is not None and sp is not None:
                    r = math.hypot(sp.X - cp.X, sp.Y - cp.Y)
                    out["arcs"].append({"c": [round(cp.X, 4), round(cp.Y, 4)], "r": round(r, 4),
                                        "s": [round(sp.X, 4), round(sp.Y, 4)],
                                        "e": [round(ep.X, 4), round(ep.Y, 4)] if ep is not None else None,
                                        "m": mid})
        except Exception:
            pass
    return out


def dump_views(path, views, extra=None):
    """Write all view curves to JSON (views: dict name -> DrawingView)."""
    data = {"views": {}, "extra": extra or {}}
    for nm, v in views.items():
        try:
            data["views"][nm] = view_curves(v)
        except Exception as e:
            data["views"][nm] = {"error": str(e)[:120]}
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print("  DUMPED curves ->", path)
    return path


def fail_dump(out_dir, name, views=None, err=None):
    """Convenience: write fail_<name>.json with curves + error text."""
    path = os.path.join(out_dir, f"fail_{name}.json")
    data = {"views": {}, "error": str(err)[:2000] if err else ""}
    for nm, v in (views or {}).items():
        try:
            data["views"][nm] = view_curves(v)
        except Exception as e:
            data["views"][nm] = {"error": str(e)[:120]}
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print("  DUMPED fail curves ->", path)
    return path


# ============================================================================
# Export
# ============================================================================
def export_sheet(d, out_dir, name, dpi=120, manifest=True):
    """Save IDW, export PDF, render PNG (page 1) and write <name>.dims.json."""
    os.makedirs(out_dir, exist_ok=True)
    idw = os.path.join(out_dir, name + ".idw")
    pdf = os.path.join(out_dir, name + ".pdf")
    png = os.path.join(out_dir, name + ".png")
    save_doc(d, idw)
    export_file(app, d, pdf)
    doc = pymupdf.open(pdf)
    doc[0].get_pixmap(dpi=dpi).save(png)
    doc.close()
    print("  SAVED", os.path.basename(idw), "|", os.path.basename(pdf), "|", os.path.basename(png))
    if manifest and _MANIFEST["dims"]:
        save_manifest(os.path.join(out_dir, name + ".dims.json"))
    return {"idw": idw, "pdf": pdf, "png": png}
