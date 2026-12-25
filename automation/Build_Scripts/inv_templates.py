"""Reusable sheet templates: parametric nut / washer / assembly drawings.

Every drawing function:
* opens the part (or assembly) document,
* sets & saves the iso camera, builds the views,
* dimensions with checked, manifest-logged helpers (``inv_fast_draw``),
* on failure dumps all view curves to ``fail_<name>.json`` (dump-on-fail),
* exports IDW + PDF + PNG (+ ``<name>.dims.json``) into ``out_dir``.

Spec dicts keep all layout numbers explicit (validated positions); defaults are
derived from the actual view width/height so no probe run is ever needed.
"""
import os, math, time, traceback
from inv_helpers import *
import inv_fast_draw as fd

DEFAULT_SRC = r"<WORKSPACE>\output\h12"


def _src(spec):
    p = spec["file"]
    if not os.path.isabs(p):
        p = os.path.join(spec.get("src_dir", DEFAULT_SRC), p)
    return p


def _name(spec):
    return spec.get("name") or (os.path.splitext(os.path.basename(spec["file"]))[0] + "_drawing")


def _fail(spec, out_dir, name, views, err):
    try:
        fd.fail_dump(out_dir, name, views, err)
    except Exception as e:
        print("  fail_dump warn", str(e)[:100])


# ============================================================================
# HEX NUT (ISO 4032) - face view + side view + iso
# ============================================================================
def nut_drawing(spec, out_dir, close_docs=True):
    name = _name(spec)
    sc = spec["sc"]
    af = float(spec["af"])
    h = float(spec["h"])
    bore = float(spec["bore"])
    vf = spec["vf"]
    vs = spec["vs"]
    iso_c = spec["iso"]
    iso_s = spec["iso_s"]
    cam = spec.get("cam", (0.8, -1.0, 0.65))
    res = {"name": name, "ok": False, "dims_ok": False, "files": None, "error": None}
    views = {}
    fd.reset_manifest(spec.get("job", name), name)
    try:
        if close_docs:
            close_all(fd.app, skip_save=True)
        doc = open_doc(fd.app, _src(spec), True)
        iso_view(fd.app, cam, up=(0, 0, 1))
        doc.Save()
        d, s = fd.new_sheet(spec["title"], spec["partno"], spec["desc"], rev=spec.get("rev", "A"))
        fd.header(s, spec["head1"], spec["head2"])
        VF = fd.add_view(s, doc, vf[0], vf[1], sc, C.kDefaultViewOrientation, fd.HLR)
        VS = fd.add_view(s, doc, vs[0], vs[1], sc, C.kLeftViewOrientation, fd.HLR)
        iso = fd.add_iso(s, doc, iso_c[0], iso_c[1], iso_s, cam=cam, style=fd.SH, set_camera=False)
        views = {"VF": VF, "VS": VS, "ISO": iso}
        print("  views F %s/%s S %s/%s iso %s/%s" % (round(VF.Width, 2), round(VF.Height, 2), round(VS.Width, 2), round(VS.Height, 2), round(iso.Width, 2), round(iso.Height, 2)))
        # ---- face view: across flats (vertical between silhouette flats)
        fc = fd.mp(VF, 0, 0, 0)
        y_top = fd.mp(VF, 0, af / 2.0, 0)[1]
        y_bot = fd.mp(VF, 0, -af / 2.0, 0)[1]
        flat_t = fd.hline(VF, y_top, x=fc[0], tol=0.08)
        flat_b = fd.hline(VF, y_bot, x=fc[0], tol=0.08)
        af_dx = spec.get("af_dim_dx", VF.Width / 2.0 + 1.25)
        fd.dim_lin(s, "AF%g" % af, (vf[0] + af_dx, vf[1]), fd.gi(s, flat_t), fd.gi(s, flat_b), C.kVerticalDimensionType, expect=af)
        # ---- face view: simplified thread bore
        c_bore = fd.circle(VF, fc[0], fc[1], r=bore / 2.0 * sc / 10.0)
        fd.crmark(s, c_bore)
        rel = spec.get("bore_rel", (-0.35, -0.75))
        fd.dim_dia(s, "Ø%g" % bore, (fc[0] + rel[0], fc[1] + rel[1]), c_bore, expect=bore)
        # ---- side view: overall height (between z=0 and z=h end faces)
        o = fd.mp(VS, 0, 0, 0)
        ys = o[1]
        x_left = o[0]
        x_right = fd.mp(VS, 0, 0, h)[0]
        probe_y = fd.mp(VS, 0, af * 0.25, h * 0.5)[1]
        v_l = fd.vline(VS, x_left, y=probe_y, tol=0.03)
        v_r = fd.vline(VS, x_right, y=probe_y, tol=0.03)
        h_dy = spec.get("height_dy", -(VS.Height / 2.0 + 0.8))
        fd.dim_lin(s, "%g" % h, (vs[0], vs[1] + h_dy), fd.gi(s, v_l), fd.gi(s, v_r), C.kHorizontalDimensionType, expect=h)
        # ---- labels + notes
        lf = spec.get("label_face", (vf[0] - VF.Width / 2.0 - 0.35, vf[1] + VF.Height / 2.0 + 1.3))
        ls = spec.get("label_side", (vs[0] - VS.Width / 2.0 - 0.35, vs[1] + VS.Height / 2.0 + 1.3))
        li = spec.get("iso_label", (iso_c[0] - iso.Width / 2.0 - 0.3, iso_c[1] + iso.Height / 2.0 + 1.2))
        fd.note(s, lf[0], lf[1], spec.get("label_face_text", "FACE VIEW (%g:1)" % sc), 0.26)
        fd.note(s, ls[0], ls[1], spec.get("label_side_text", "SIDE VIEW (%g:1)" % sc), 0.26)
        fd.note(s, li[0], li[1], "ISOMETRIC VIEW", 0.26)
        np_ = spec.get("notes_pos", (22.8, 17.5))
        fd.note(s, np_[0], np_[1], spec["notes"])
        files = fd.export_sheet(d, out_dir, name)
        res.update(ok=True, dims_ok=fd.manifest_ok(), files=files)
    except Exception:
        err = traceback.format_exc()
        print(err)
        res["error"] = err[-500:]
        _fail(spec, out_dir, name, views, err)
    finally:
        if close_docs:
            try:
                close_all(fd.app, skip_save=True)
            except Exception as e:
                print("  cleanup warn", str(e)[:100])
    print("  RESULT %s ok=%s dims_ok=%s" % (name, res["ok"], res["dims_ok"]))
    return res


# ============================================================================
# PLAIN WASHER (ISO 7089) - face view + side strip + iso
# ============================================================================
def washer_drawing(spec, out_dir, close_docs=True):
    name = _name(spec)
    sc = spec["sc"]
    od = float(spec["od"])
    id_ = float(spec["id"])
    t = float(spec["t"])
    vf = spec["vf"]
    vs = spec["vs"]
    iso_c = spec["iso"]
    iso_s = spec["iso_s"]
    cam = spec.get("cam", (0.8, -1.0, 0.65))
    res = {"name": name, "ok": False, "dims_ok": False, "files": None, "error": None}
    views = {}
    fd.reset_manifest(spec.get("job", name), name)
    try:
        if close_docs:
            close_all(fd.app, skip_save=True)
        doc = open_doc(fd.app, _src(spec), True)
        iso_view(fd.app, cam, up=(0, 0, 1))
        doc.Save()
        d, s = fd.new_sheet(spec["title"], spec["partno"], spec["desc"], rev=spec.get("rev", "A"))
        fd.header(s, spec["head1"], spec["head2"])
        VF = fd.add_view(s, doc, vf[0], vf[1], sc, C.kDefaultViewOrientation, fd.HLR)
        VS = fd.add_view(s, doc, vs[0], vs[1], sc, C.kBottomViewOrientation, fd.HLR)
        iso = fd.add_iso(s, doc, iso_c[0], iso_c[1], iso_s, cam=cam, style=fd.SH, set_camera=False)
        views = {"VF": VF, "VS": VS, "ISO": iso}
        print("  views F %s/%s S %s/%s iso %s/%s" % (round(VF.Width, 2), round(VF.Height, 2), round(VS.Width, 2), round(VS.Height, 2), round(iso.Width, 2), round(iso.Height, 2)))
        # ---- face view: OD and ID circles
        fc = fd.mp(VF, 0, 0, 0)
        r_od = od / 2.0 * sc / 10.0
        r_id = id_ / 2.0 * sc / 10.0
        c_od = fd.circle(VF, fc[0], fc[1], r=r_od)
        c_id = fd.circle(VF, fc[0], fc[1], r=r_id)
        fd.crmark(s, c_od)
        od_rel = spec.get("od_rel", (-0.92 * r_od, -1.26 * r_od))
        id_rel = spec.get("id_rel", (r_id + 0.35, 0.70 * r_id))
        fd.dim_dia(s, "Ø%g" % od, (fc[0] + od_rel[0], fc[1] + od_rel[1]), c_od, expect=od, note="OD")
        fd.dim_dia(s, "Ø%g" % id_, (fc[0] + id_rel[0], fc[1] + id_rel[1]), c_id, expect=id_, note="ID")
        # ---- side strip: thickness between bottom/top face edge-on circles
        o = fd.mp(VS, 0, 0, 0)
        y_bot = o[1]
        y_top = fd.mp(VS, 0, 0, t)[1]
        pc_bot = fd.pseudo(VS, o[0], y_bot)
        pc_top = fd.pseudo(VS, o[0], y_top)
        t_dx = spec.get("t_dim_dx", VS.Width / 2.0 + 0.9)
        fd.dim_lin(s, "%g" % t, (vs[0] + t_dx, vs[1]), fd.center(s, pc_bot), fd.center(s, pc_top), C.kVerticalDimensionType, expect=t, note="thickness")
        # ---- labels + notes
        lf = spec.get("label_face", (vf[0] - VF.Width / 2.0 - 0.15, vf[1] + VF.Height / 2.0 + 0.85))
        ls = spec.get("label_side", (vs[0] - VS.Width / 2.0 + 0.85, vs[1] + VS.Height / 2.0 + 0.8))
        li = spec.get("iso_label", (iso_c[0] - iso.Width / 2.0 - 0.05, iso_c[1] + iso.Height / 2.0 + 1.35))
        fd.note(s, lf[0], lf[1], spec.get("label_face_text", "FACE VIEW (%g:1)" % sc), 0.26)
        fd.note(s, ls[0], ls[1], spec.get("label_side_text", "SIDE VIEW (%g:1)" % sc), 0.26)
        fd.note(s, li[0], li[1], "ISOMETRIC VIEW", 0.26)
        np_ = spec.get("notes_pos", (26.05, 17.5))
        fd.note(s, np_[0], np_[1], spec["notes"])
        files = fd.export_sheet(d, out_dir, name)
        res.update(ok=True, dims_ok=fd.manifest_ok(), files=files)
    except Exception:
        err = traceback.format_exc()
        print(err)
        res["error"] = err[-500:]
        _fail(spec, out_dir, name, views, err)
    finally:
        if close_docs:
            try:
                close_all(fd.app, skip_save=True)
            except Exception as e:
                print("  cleanup warn", str(e)[:100])
    print("  RESULT %s ok=%s dims_ok=%s" % (name, res["ok"], res["dims_ok"]))
    return res


# ============================================================================
# ASSEMBLY SHEET - front + side (projected) + top + iso + BOM + notes
# ============================================================================
def assembly_drawing(spec, out_dir, close_docs=True):
    name = _name(spec)
    sc = spec["sc"]
    vf = spec["vf"]
    vs = spec["vs"]
    vt = spec["vt"]
    iso_c = spec["iso"]
    iso_s = spec["iso_s"]
    cam = spec.get("cam", (1.0, -1.0, 0.55))
    res = {"name": name, "ok": False, "dims_ok": True, "files": None, "error": None}
    views = {}
    try:
        if close_docs:
            close_all(fd.app, skip_save=True)
        doc = open_doc(fd.app, _src(spec), True)
        iso_view(fd.app, cam, up=(0, 0, 1))
        doc.Save()
        d, s = fd.new_sheet(spec["title"], spec["partno"], spec["desc"], rev=spec.get("rev", "A"))
        try:
            s.Name = spec.get("sheet_name", "Assembly")
        except Exception as e:
            print("  sheet name warn", str(e)[:80])
        fd.header(s, spec["head1"], spec["head2"])
        VF = fd.add_view(s, doc, vf[0], vf[1], sc, C.kBottomViewOrientation, fd.HLR0)
        VS = fd.add_proj(s, VF, vs[0], vs[1], fd.HLR0, settle=0.8)
        VT = fd.add_view(s, doc, vt[0], vt[1], sc, C.kDefaultViewOrientation, fd.HLR0)
        iso = fd.add_iso(s, doc, iso_c[0], iso_c[1], iso_s, style=fd.SH, set_camera=False)
        views = {"VF": VF, "VS": VS, "VT": VT, "ISO": iso}
        for nm, v in views.items():
            print("  VIEW %s W=%.2f H=%.2f" % (nm, v.Width, v.Height))
        bp = spec["bom_pos"]
        np_ = spec["notes_pos"]
        fd.note(s, bp[0], bp[1], spec["bom"])
        fd.note(s, np_[0], np_[1], spec["notes"])
        for (x, y, txt) in spec["labels"]:
            fd.note(s, x, y, txt, 0.26)
        files = fd.export_sheet(d, out_dir, name, manifest=False)
        res.update(ok=True, files=files)
    except Exception:
        err = traceback.format_exc()
        print(err)
        res["error"] = err[-500:]
        _fail(spec, out_dir, name, views, err)
    finally:
        if close_docs:
            try:
                close_all(fd.app, skip_save=True)
            except Exception as e:
                print("  cleanup warn", str(e)[:100])
    print("  RESULT %s ok=%s" % (name, res["ok"]))
    return res


def run_batch(items, out_dir):
    """items: list of (kind, spec). kind in {'nut','washer','assembly'}."""
    results = []
    for kind, spec in items:
        fn = {"nut": nut_drawing, "washer": washer_drawing, "assembly": assembly_drawing}[kind]
        results.append(fn(spec, out_dir))
    print("BATCH DONE: %d/%d ok, dims ok: %s" % (
        sum(1 for r in results if r["ok"]), len(results),
        ", ".join("%s=%s" % (r["name"], r["dims_ok"]) for r in results if r["ok"])))
    return results
