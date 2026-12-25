# -*- coding: utf-8 -*-
"""Validation of tmt_gear_math.py (pure Python, no Inventor/COM).

Checks:
  1. All 13 gears in tmt_params.GEARS: fundamentals vs tmt_params.gear_dims, diameters,
     positive tip thickness, tooth_loop involute accuracy / closure / CCW / no
     self-intersection / root-cylinder overlap, full_outline validity, undercut flags.
  2. All 7 external mesh pairs: 2D transverse polygon sweep (min clearance, overlap,
     contact ratios), phase search only if the nominal phase fails.
  3. Negative controls of the polygon engine (overlap detection + area, centre-distance
     reduction, phase shift).
  4. DXF + PNG previews of the 1st gear pair in work/gear_math/.
  5. PASS/FAIL table and work/gear_math/gear_math_report.json.

Run:  python 14_Automation/Validation_Scripts/test_gear_math.py
"""
import json
import math
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
BUILD = os.path.join(PROJECT, "14_Automation", "Build_Scripts")
if BUILD not in sys.path:
    sys.path.insert(0, BUILD)

import tmt_params as P          # noqa: E402
import tmt_gear_math as G       # noqa: E402

OUT_DIR = os.path.join(PROJECT, "work", "gear_math")
os.makedirs(OUT_DIR, exist_ok=True)

CHECKS = []
GEAR_ROWS = []
MESH_ROWS = []
REPORT = {}


def add_check(name, ok, detail=""):
    CHECKS.append({"name": name, "ok": bool(ok), "detail": str(detail)})
    if not ok:
        print("  [FAIL] %s :: %s" % (name, detail))
    return bool(ok)


# ------------------------------------------------------------------ 1. gear checks
def check_one_gear(name, g):
    f = G.fundamentals(g)
    gd = P.gear_dims(g)
    ck = G.check_gear(g)
    row = {"name": name, "z": f["z"], "ok": True, "failures": [], "warnings": list(ck["warnings"]),
           "key": {}}

    def req(cond, msg):
        if not cond:
            row["ok"] = False
            row["failures"].append(msg)

    # fundamentals vs tmt_params.gear_dims
    for k in ("d", "da", "df", "db", "r", "mn", "mt"):
        req(abs(f[k] - gd[k]) < 1e-9, "fundamentals.%s=%.9f != gear_dims %.9f" % (k, f[k], gd[k]))
    req(abs(f["alpha_t_deg"] - gd["alpha_t_deg"]) < 1e-9, "alpha_t mismatch")
    # diameters monotonic: root < pitch < tip, base < pitch < tip, base < tip
    req(f["df"] < f["d"] < f["da"], "diameters not root<pitch<tip: df=%.3f d=%.3f da=%.3f" % (f["df"], f["d"], f["da"]))
    req(f["db"] < f["d"] < f["da"], "base<pitch<tip violated: db=%.3f d=%.3f da=%.3f" % (f["db"], f["d"], f["da"]))
    req(f["rf"] < f["r"] < f["ra"], "radii not root<pitch<tip")
    req(f["rb"] < f["ra"], "tip radius <= base radius")
    # base pitch relation p_bt = pi * db / z
    req(abs(f["p_bt"] - math.pi * f["db"] / f["z"]) < 1e-9, "base pitch mismatch")
    # tip thickness positive and > 0.2*mt
    req(f["tip_thickness"] > 0.0, "tip thickness not positive: %.4f" % f["tip_thickness"])
    req(f["tip_thickness"] > 0.2 * f["mt"], "tip thickness %.3f <= 0.2*mt" % f["tip_thickness"])
    # tooth thickness after backlash: s_t = mt*(pi/2 + 2x tan an) - jt/2, jt = BACKLASH_TRANSVERSE at beta=BETA
    if abs(f["beta_deg"] - P.BETA_DEG) < 1e-12:
        req(abs(f["jt"] - P.BACKLASH_TRANSVERSE) < 1e-12,
            "jt %.9f != BACKLASH_TRANSVERSE %.9f" % (f["jt"], P.BACKLASH_TRANSVERSE))
    if abs(f["beta_deg"]) < 1e-12:
        req(abs(f["jt"] - P.BACKLASH_NORMAL) < 1e-12, "spur jt must equal BACKLASH_NORMAL")
    s_check = f["mt"] * (math.pi / 2.0 + 2.0 * f["x"] * math.tan(f["alpha_n_rad"])) - 0.5 * f["jt"]
    req(abs(f["s_t"] - s_check) < 1e-12, "s_t mismatch")
    # twist formula
    tw_exp = math.degrees(f["b"] * math.tan(abs(f["beta_rad"])) / f["r"]) * f["hand_sign"]
    req(abs(G.twist_deg(g) - tw_exp) < 1e-9, "twist_deg mismatch")
    if abs(f["beta_deg"]) < 1e-12:
        req(G.twist_deg(g) == 0.0, "spur twist must be 0")
    elif f["hand"] == "R":
        req(G.twist_deg(g) > 0.0, "RH twist must be positive")
    elif f["hand"] == "L":
        req(G.twist_deg(g) < 0.0, "LH twist must be negative")

    # ---- tooth_loop checks (tooth 0, default parameters)
    embed = 0.4
    loop = G.tooth_loop(g, 0, embed=embed)
    P_loop = np.asarray(loop, dtype=float)
    req(len(loop) >= 30, "tooth loop too short: %d points" % len(loop))
    req(G.polygon_is_ccw(loop), "tooth loop not CCW")
    req(math.hypot(loop[0][0] - loop[-1][0], loop[0][1] - loop[-1][1]) > 1e-6, "first point repeated")
    consec = np.linalg.norm(np.roll(P_loop, -1, axis=0) - P_loop, axis=1)
    req(float(consec.min()) > 1e-7, "duplicate consecutive points (min step %.2e)" % consec.min())
    nself = G.polygon_self_intersections(loop)
    req(nself == 0, "tooth loop self-intersections: %d" % nself)
    area_loop = G.polygon_area(loop)
    req(area_loop > 20.0, "tooth loop area too small: %.2f" % area_loop)
    rad = np.linalg.norm(P_loop, axis=1)
    req(abs(rad.min() - (f["rf"] - embed)) < 1e-9, "loop bottom radius %.6f != rf-embed %.6f" % (rad.min(), f["rf"] - embed))
    req(abs(rad.max() - f["ra_profile"]) < 1e-9, "loop tip radius %.6f != ra %.6f" % (rad.max(), f["ra_profile"]))
    # tooth 0 symmetry about +X and tooth_index rotation
    ang0 = np.arctan2(P_loop[:, 1], P_loop[:, 0])
    req(abs(float(ang0.min() + ang0.max())) < 0.65, "tooth 0 not centred on +X (angle span %.3f..%.3f)" % (ang0.min(), ang0.max()))
    loop3 = np.asarray(G.tooth_loop(g, 3, embed=embed), dtype=float)
    th3 = 3.0 * 2.0 * math.pi / f["z"]
    rot_back = G._rotate(loop3, -th3)
    req(float(np.max(np.abs(rot_back - P_loop))) < 1e-9, "tooth_index rotation mismatch")
    # involute accuracy: every loop point on flank (form_radius < r < ra) satisfies
    # |angle| = psi_p + inv(alpha_t) - inv(alpha_r), independent recomputation
    flank_err = 0.0
    n_flank_pts = 0
    for x, y in loop:
        rr = math.hypot(x, y)
        if f["form_radius"] + 1e-6 < rr < f["ra_profile"] - 1e-6:
            a_r = math.acos(max(-1.0, min(1.0, f["rb"] / rr)))
            exp_half = f["psi_p"] + (math.tan(f["alpha_t_rad"]) - f["alpha_t_rad"]) - (math.tan(a_r) - a_r)
            got_half = abs(math.atan2(y, x))
            flank_err = max(flank_err, abs(got_half - exp_half))
            n_flank_pts += 1
    req(n_flank_pts >= 20, "too few flank points checked: %d" % n_flank_pts)
    req(flank_err < 1e-9, "involute flank residual %.2e mm-angle" % flank_err)
    # 2D mesh of the SAME tooth loop at default vs denser resolution: area convergence
    loop_fine = G.tooth_loop(g, 0, n_flank=42, n_fillet=12, n_tip=6, n_root=3, embed=embed)
    area_fine = G.polygon_area(loop_fine)
    req(abs(area_fine - area_loop) / area_fine < 0.01, "tooth area not converged (%.3f vs %.3f)" % (area_loop, area_fine))

    # ---- full_outline checks
    outline = G.full_outline(g, n_flank=10, n_fillet=4, n_tip=2, n_root_arc=2)
    P_out = np.asarray(outline, dtype=float)
    req(G.polygon_is_ccw(outline), "full outline not CCW")
    req(not (abs(outline[0][0] - outline[-1][0]) < 1e-12 and abs(outline[0][1] - outline[-1][1]) < 1e-12), "outline first repeated")
    nself_out = G.polygon_self_intersections(outline)
    req(nself_out == 0, "full outline self-intersections: %d" % nself_out)
    rad_out = np.linalg.norm(P_out, axis=1)
    req(abs(rad_out.min() - f["rf"]) < 1e-7, "outline min radius %.6f != rf %.6f" % (rad_out.min(), f["rf"]))
    req(abs(rad_out.max() - f["ra_profile"]) < 1e-7, "outline max radius %.6f != ra %.6f" % (rad_out.max(), f["ra_profile"]))
    area_out = G.polygon_area(outline)
    approx_full = math.pi * f["rf"] ** 2 + f["z"] * area_fine
    req(0.97 < area_out / approx_full < 1.03, "outline area %.1f vs root+teeth approx %.1f" % (area_out, approx_full))

    # ---- undercut / check_gear
    sin_at = math.sin(f["alpha_t_rad"])
    zmin_exp = 2.0 * math.cos(f["beta_rad"]) * (P.ADDENDUM_COEF - f["x"]) / (sin_at ** 2)
    req(abs(f["min_teeth_no_undercut"] - zmin_exp) < 1e-9, "z_min formula mismatch")
    req(f["undercut_risk"] == (f["z"] < zmin_exp - 1e-9), "undercut flag inconsistent")
    req(not ck["undercut_risk"], "UNDERCUT RISK z=%d < z_min=%.2f" % (f["z"], zmin_exp))
    req(ck["tip_thickness_ok"], "check_gear tip thickness not ok")
    req(ck["contact_ratio_transverse"] > 1.2, "transverse contact ratio %.3f <= 1.2" % ck["contact_ratio_transverse"])
    req(ck["ok"], "check_gear ok is False: %s" % ck["warnings"])
    req(abs(ck["contact_ratio_total"] - (ck["contact_ratio_transverse"] + ck["contact_ratio_overlap"])) < 1e-12,
        "total contact ratio mismatch")

    row["key"] = {
        "z": f["z"], "mn": f["mn"], "mt": f["mt"], "alpha_t_deg": f["alpha_t_deg"],
        "beta_deg": f["beta_deg"], "hand": f["hand"], "b": f["b"], "x": f["x"],
        "d": f["d"], "db": f["db"], "da": f["da"], "df": f["df"], "r": f["r"],
        "rb": f["rb"], "ra": f["ra"], "rf": f["rf"],
        "inv_alpha_t": f["inv_alpha_t"], "p_t": f["p_t"], "p_bt": f["p_bt"], "p_n": f["p_n"],
        "jt": f["jt"], "s_ref": f["s_ref"], "s_t": f["s_t"], "angular_pitch": f["angular_pitch"],
        "psi_p_deg": math.degrees(f["psi_p"]), "tip_thickness": f["tip_thickness"],
        "tip_thickness_ratio_mt": f["tip_thickness_ratio_mt"], "form_diameter": f["form_diameter"],
        "form_radius": f["form_radius"], "fillet_case": f["fillet_case"], "rho_f": f["rho_f"],
        "root_land": f["root_land"], "min_teeth_no_undercut": f["min_teeth_no_undercut"],
        "undercut_risk": f["undercut_risk"], "twist_deg": f["twist_deg"],
        "contact_ratio_transverse": ck["contact_ratio_transverse"],
        "contact_ratio_overlap": ck["contact_ratio_overlap"],
        "contact_ratio_total": ck["contact_ratio_total"],
        "contact_ratio_source": ck["contact_ratio_source"],
        "warnings": ck["warnings"],
        "tooth_loop_points": len(loop), "tooth_loop_area": area_loop,
        "tooth_loop_involute_residual": flank_err, "tooth_loop_self_intersections": nself,
        "full_outline_points": len(outline), "full_outline_area": area_out,
        "full_outline_self_intersections": nself_out, "ok": row["ok"],
        "failures": row["failures"],
    }
    req(ck["z"] == f["z"], "check_gear z mismatch")
    add_check("gear/%s" % name, row["ok"], "; ".join(row["failures"]))
    GEAR_ROWS.append(row)
    return row


# ------------------------------------------------------------------ 2. mesh checks
def find_good_phase(ga, gb, a, steps=24):
    """Search B phase relative to ideal within one tooth pitch of B (only used on failure)."""
    fb = G.fundamentals(gb)
    pitch_b_deg = 360.0 / fb["z"]
    best = None
    for frac in np.linspace(0.0, 1.0, 49, endpoint=False):
        ph = frac * pitch_b_deg
        r = G.pair_mesh_check(ga, gb, a, phase_deg=ph, steps=12)
        ok = (not r["overlap_detected"]) and r["min_clearance"] > 0.0
        score = (r["min_clearance"] if ok else -1.0, -r["overlap_area"])
        if best is None or score > best[0]:
            best = (score, ph)
    # local refinement around best
    center = best[1]
    span = pitch_b_deg / 48.0
    for i in range(-6, 7):
        ph = center + i * span / 6.0
        r = G.pair_mesh_check(ga, gb, a, phase_deg=ph, steps=12)
        ok = (not r["overlap_detected"]) and r["min_clearance"] > 0.0
        score = (r["min_clearance"] if ok else -1.0, -r["overlap_area"])
        if score > best[0]:
            best = (score, ph)
    return float(best[1])


MESH_LIST = [
    ("input", "input_26", "cs_42", P.A_CS),
    ("1st", "cs_1", "out_1", P.A_CS),
    ("2nd", "cs_2", "out_2", P.A_CS),
    ("3rd", "cs_3", "out_3", P.A_CS),
    ("5th", "cs_5", "out_5", P.A_CS),
    ("rev_cs_idler", "rev_cs", "rev_idler", P.REV_A1),
    ("rev_idler_out", "rev_idler", "rev_out", P.REV_A2),
]


def check_one_mesh(label, name_a, name_b, a):
    ga, gb = P.GEARS[name_a], P.GEARS[name_b]
    fa, fb = G.fundamentals(ga), G.fundamentals(gb)
    t0 = time.time()
    res = G.pair_mesh_check(ga, gb, a, phase_deg=0.0, steps=24, return_steps=True)
    phase_used = 0.0
    searched = False
    if res["overlap_detected"] or res["min_clearance"] <= 0.0 or res["min_clearance"] < 0.5 * res["expected_flank_gap"]:
        searched = True
        phase_used = find_good_phase(ga, gb, a)
        res = G.pair_mesh_check(ga, gb, a, phase_deg=phase_used, steps=24, return_steps=True)
    dt = time.time() - t0
    cr = G.contact_ratio_pair(fa, fb, a)
    failures = []
    if res["overlap_detected"]:
        failures.append("overlap %.4f mm^2" % res["overlap_area"])
    if res["min_clearance"] <= 0.0:
        failures.append("min clearance %.5f <= 0" % res["min_clearance"])
    if res["expected_flank_gap"] > 0 and res["min_clearance"] < 0.5 * res["expected_flank_gap"]:
        failures.append("min clearance %.5f much below analytic flank gap %.5f"
                        % (res["min_clearance"], res["expected_flank_gap"]))
    if abs(a - 0.5 * fa["mt"] * (fa["z"] + fb["z"])) > 1e-6:
        failures.append("center distance not standard")
    if cr["eps_alpha"] <= 1.2:
        failures.append("eps_alpha %.3f <= 1.2" % cr["eps_alpha"])
    if res["warnings"]:
        failures.extend(res["warnings"])
    ok = len(failures) == 0
    row = {
        "label": label, "gear_a": name_a, "gear_b": name_b,
        "z_a": fa["z"], "z_b": fb["z"], "center_distance": a,
        "standard_center_distance": res["standard_center_distance"],
        "phase_deg": phase_used, "phase_searched": searched,
        "sweep_deg": res["sweep_deg"], "steps": res["steps"],
        "min_clearance": res["min_clearance"], "expected_flank_gap": res["expected_flank_gap"],
        "min_clearance_over_expected": res["min_clearance_over_expected"],
        "overlap_area": res["overlap_area"], "overlap_detected": res["overlap_detected"],
        "worst_step": res["worst_step"], "eps_alpha": cr["eps_alpha"], "eps_beta": cr["eps_beta"],
        "eps_total": cr["eps_total"], "operating_alpha_t_deg": cr["operating_alpha_t_deg"],
        "twist_a_deg": res["twist_a_deg"], "twist_b_deg": res["twist_b_deg"],
        "warnings": res["warnings"], "runtime_s": dt,
        "per_step": [{"step": s["step"], "phi_A_deg": s["phi_A_deg"], "clearance": s["clearance"],
                      "overlap_area": s["overlap_area"], "overlap": s["overlap"]} for s in res["per_step"]],
        "ok": ok, "failures": failures,
    }
    add_check("mesh/%s" % label, ok, "; ".join(failures))
    MESH_ROWS.append(row)
    return row


# ------------------------------------------------------------------ 3. engine validation
def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def check_engine():
    res = {}
    # overlapping unit squares -> area 1.0
    d, ar, ov = G.polygon_metrics(rect(0, 0, 2, 2), rect(1, 1, 3, 3))
    ok = ov and abs(ar - 1.0) < 1e-9 and d == 0.0
    add_check("engine/overlap_squares_area", ok, "dist=%.6f area=%.6f overlap=%s" % (d, ar, ov))
    res["overlap_squares"] = {"ok": ok, "distance": d, "area": ar, "overlap": ov}
    # disjoint squares -> distance 1.0
    d, ar, ov = G.polygon_metrics(rect(0, 0,2,2), rect(3,1,4,2))
    ok = (not ov) and abs(d - 1.0) < 1e-9 and ar == 0.0
    add_check("engine/disjoint_squares_distance", ok, "dist=%.6f area=%.6f overlap=%s" % (d, ar, ov))
    res["disjoint_squares"] = {"ok": ok, "distance": d, "area": ar, "overlap": ov}
    # contained square -> area 4.0
    d, ar, ov = G.polygon_metrics(rect(0, 0, 10, 10), rect(2, 2, 4, 4))
    ok = ov and abs(ar - 4.0) < 1e-9
    add_check("engine/contained_square_area", ok, "area=%.6f overlap=%s" % (ar, ov))
    res["contained_square"] = {"ok": ok, "area": ar, "overlap": ov}
    # overlapping squares partial (area 1.5: [0,3]x[0,2] & [1,5]x[0.5,1.5] -> 2*1=2.0)
    d, ar, ov = G.polygon_metrics(rect(0, 0, 3, 2), rect(1, 0.5, 5, 1.5))
    ok = ov and abs(ar - 2.0) < 1e-9
    add_check("engine/overlap_partial_area", ok, "area=%.6f overlap=%s" % (ar, ov))
    res["partial_overlap"] = {"ok": ok, "area": ar, "overlap": ov}

    # negative control: reduce centre distance by 0.40 mm -> flank interference
    ga, gb = P.GEARS["cs_1"], P.GEARS["out_1"]
    r_c = G.pair_mesh_check(ga, gb, P.A_CS - 0.40, phase_deg=0.0, steps=6)
    ok = r_c["overlap_detected"] and r_c["overlap_area"] > 0.05
    add_check("engine/negative_center_distance_overlap", ok,
              "overlap=%s area=%.4f minclr=%.4f" % (r_c["overlap_detected"], r_c["overlap_area"], r_c["min_clearance"]))
    res["negative_center_distance"] = {"ok": ok, "overlap": r_c["overlap_detected"],
                                       "overlap_area": r_c["overlap_area"], "center_distance": P.A_CS - 0.40}
    # negative control: phase offset of B by +0.10 deg -> overlap
    r_ph = G.pair_mesh_check(ga, gb, P.A_CS, phase_deg=0.10, steps=6)
    ok = r_ph["overlap_detected"] and r_ph["overlap_area"] > 0.01
    add_check("engine/negative_phase_overlap", ok,
              "overlap=%s area=%.4f minclr=%.4f" % (r_ph["overlap_detected"], r_ph["overlap_area"], r_ph["min_clearance"]))
    res["negative_phase"] = {"ok": ok, "phase_deg": 0.10, "overlap": r_ph["overlap_detected"],
                             "overlap_area": r_ph["overlap_area"]}
    # small phase offset inside backlash allowance -> still clear, lower clearance
    r_ph2 = G.pair_mesh_check(ga, gb, P.A_CS, phase_deg=0.015, steps=6)
    ok = (not r_ph2["overlap_detected"]) and 0.0 < r_ph2["min_clearance"] < 0.045
    add_check("engine/small_phase_still_clear", ok,
              "overlap=%s area=%.4f minclr=%.5f" % (r_ph2["overlap_detected"], r_ph2["overlap_area"], r_ph2["min_clearance"]))
    res["small_phase"] = {"ok": ok, "phase_deg": 0.015, "overlap": r_ph2["overlap_detected"],
                          "min_clearance": r_ph2["min_clearance"]}
    # self-contained phase search works when asked to find a good phase (from a bad start)
    ph = find_good_phase(ga, gb, P.A_CS)
    r_found = G.pair_mesh_check(ga, gb, P.A_CS, phase_deg=ph, steps=12)
    ok = (not r_found["overlap_detected"]) and r_found["min_clearance"] > 0.0
    add_check("engine/find_good_phase", ok, "phase=%.4f deg overlap=%s minclr=%.5f"
              % (ph, r_found["overlap_detected"], r_found["min_clearance"]))
    res["find_good_phase"] = {"ok": ok, "phase_deg": ph, "min_clearance": r_found["min_clearance"],
                              "overlap": r_found["overlap_detected"]}
    return res


# ------------------------------------------------------------------ 4. previews
def export_previews():
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MplPolygon

    name_a, name_b = "cs_1", "out_1"
    a = float(P.A_CS)
    ga, gb = P.GEARS[name_a], P.GEARS[name_b]
    fa, fb = G.fundamentals(ga), G.fundamentals(gb)
    nf, nfil, nt, nra = 12, 5, 3, 3
    phase_b_deg = math.degrees(math.pi - math.pi / fb["z"])
    out_a = G.full_outline(ga, n_flank=nf, n_fillet=nfil, n_tip=nt, n_root_arc=nra, phase_deg=0.0)
    out_b_local = G.full_outline(gb, n_flank=nf, n_fillet=nfil, n_tip=nt, n_root_arc=nra, phase_deg=phase_b_deg)
    out_b = [(x + a, y) for x, y in out_b_local]
    loop_a = G.tooth_loop(ga, 0, n_flank=nf, n_fillet=nfil, n_tip=nt, n_root=3, embed=0.4)
    loop_b_local = G.tooth_loop(gb, 0, n_flank=nf, n_fillet=nfil, n_tip=nt, n_root=3, embed=0.4)
    pb = math.radians(phase_b_deg)
    cb, sb = math.cos(pb), math.sin(pb)
    loop_b = [(x * cb - y * sb + a, x * sb + y * cb) for x, y in loop_b_local]
    res = G.pair_mesh_check(ga, gb, a, phase_deg=0.0, steps=24)

    # ---- DXF
    dxf_path = os.path.join(OUT_DIR, "first_pair_mesh.dxf")
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 4
    for lname, color in (("OUTLINE_A", 1), ("OUTLINE_B", 5), ("TOOTH_A", 3), ("TOOTH_B", 6),
                         ("PITCH", 2), ("BASE", 8), ("CENTER", 7)):
        if lname not in doc.layers:
            doc.layers.add(lname, color=color)
    msp = doc.modelspace()
    msp.add_lwpolyline(out_a, close=True, dxfattribs={"layer": "OUTLINE_A"})
    msp.add_lwpolyline(out_b, close=True, dxfattribs={"layer": "OUTLINE_B"})
    msp.add_lwpolyline(loop_a, close=True, dxfattribs={"layer": "TOOTH_A"})
    msp.add_lwpolyline(loop_b, close=True, dxfattribs={"layer": "TOOTH_B"})
    msp.add_circle((0.0, 0.0), fa["r"], dxfattribs={"layer": "PITCH"})
    msp.add_circle((a, 0.0), fb["r"], dxfattribs={"layer": "PITCH"})
    msp.add_circle((0.0, 0.0), fa["rb"], dxfattribs={"layer": "BASE"})
    msp.add_circle((a, 0.0), fb["rb"], dxfattribs={"layer": "BASE"})
    msp.add_line((0.0, 0.0), (a, 0.0), dxfattribs={"layer": "CENTER"})
    msp.add_line((-fa["da"] / 2 - 5, 0.0), (a + fb["da"] / 2 + 5, 0.0), dxfattribs={"layer": "CENTER"})
    doc.saveas(dxf_path)
    d2 = ezdxf.readfile(dxf_path)
    m2 = d2.modelspace()
    n_lw = sum(1 for e in m2 if e.dxftype() == "LWPOLYLINE")
    n_ci = sum(1 for e in m2 if e.dxftype() == "CIRCLE")
    n_li = sum(1 for e in m2 if e.dxftype() == "LINE")
    ok_dxf = (n_lw == 4 and n_ci == 4 and n_li == 2 and int(d2.header["$INSUNITS"]) == 4)
    add_check("preview/dxf", ok_dxf, "lwpolyline=%d circle=%d line=%d insunits=%s" % (n_lw, n_ci, n_li, d2.header["$INSUNITS"]))

    # ---- PNG full
    def draw(ax, zoom=False):
        ax.add_patch(MplPolygon(out_a, closed=True, facecolor="#a6cee3", edgecolor="#1f4e79", lw=0.7, zorder=2))
        ax.add_patch(MplPolygon(out_b, closed=True, facecolor="#fdbf6f", edgecolor="#7f4f00", lw=0.7, zorder=2))
        th = np.linspace(0.0, 2.0 * math.pi, 721)
        ax.plot(fa["r"] * np.cos(th), fa["r"] * np.sin(th), "--", color="#333333", lw=0.9, zorder=3,
                label="cs_1 pitch d=%.2f" % fa["d"])
        ax.plot(a + fb["r"] * np.cos(th), fb["r"] * np.sin(th), "--", color="#8c2d04", lw=0.9, zorder=3,
                label="out_1 pitch d=%.2f" % fb["d"])
        ax.plot([-fa["da"] / 2 - 5, a + fb["da"] / 2 + 5], [0, 0], "-.", color="0.45", lw=0.7, zorder=1)
        ax.plot([0], [0], "k+", ms=8, zorder=4)
        ax.plot([a], [0], "k+", ms=8, zorder=4)
        ax.plot([fa["r"]], [0], "ro", ms=4, zorder=5)
        ax.set_aspect("equal")
        if zoom:
            px = fa["r"]
            ax.set_xlim(px - 13.0, px + 13.0)
            ax.set_ylim(-13.0, 13.0)
            ax.set_title("S5M 1st gear pair (cs_1 z21 / out_1 z47) - mesh zone at pitch point\n"
                         "min clearance %.4f mm, overlap %.4f mm^2 (24-step sweep)"
                         % (res["min_clearance"], res["overlap_area"]), fontsize=10)
        else:
            ax.set_xlim(-fa["da"] / 2 - 8, a + fb["da"] / 2 + 8)
            ax.set_ylim(-fb["da"] / 2 - 8, fb["da"] / 2 + 8)
            ax.set_title("S5M 1st gear pair transverse mesh: cs_1 z21 (left) / out_1 z47 (right), a=%.3f mm\n"
                         "min clearance %.4f mm, overlap %.4f mm^2, eps_alpha=%.3f, eps_beta=%.3f, eps_total=%.3f"
                         % (a, res["min_clearance"], res["overlap_area"],
                            G.contact_ratio_pair(fa, fb, a)["eps_alpha"],
                            G.contact_ratio_pair(fa, fb, a)["eps_beta"],
                            G.contact_ratio_pair(fa, fb, a)["eps_total"]), fontsize=10)
            ax.legend(loc="upper right", fontsize=8)
        ax.grid(True, alpha=0.25)
        ax.set_xlabel("x (mm)")
        ax.set_ylabel("y (mm)")

    png_path = os.path.join(OUT_DIR, "first_pair_mesh.png")
    fig, ax = plt.subplots(figsize=(15, 8.5), dpi=110)
    draw(ax, zoom=False)
    fig.tight_layout()
    fig.savefig(png_path)
    plt.close(fig)
    png_zoom = os.path.join(OUT_DIR, "first_pair_mesh_zoom.png")
    fig, ax = plt.subplots(figsize=(9, 9), dpi=120)
    draw(ax, zoom=True)
    fig.tight_layout()
    fig.savefig(png_zoom)
    plt.close(fig)
    ok_png = all(os.path.exists(p) and os.path.getsize(p) > 20000 for p in (png_path, png_zoom))
    add_check("preview/png", ok_png, "%s, %s" % (os.path.basename(png_path), os.path.basename(png_zoom)))

    return {
        "dxf": dxf_path, "png": png_path, "png_zoom": png_zoom,
        "dxf_lwpolyline": n_lw, "dxf_circle": n_ci, "dxf_line": n_li,
        "pair": [name_a, name_b], "center_distance": a, "phase_deg": 0.0,
        "outline_points_a": len(out_a), "outline_points_b": len(out_b),
        "tooth_loop_points_a": len(loop_a), "tooth_loop_points_b": len(loop_b),
        "dxf_ok": ok_dxf, "png_ok": ok_png,
    }


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    print("=" * 118)
    print("S5M gear math validation  (tmt_gear_math.py)   project:", PROJECT)
    print("params: mn=%.3f mt=%.6f alpha_n=%.2f alpha_t=%.4f beta=%.2f A_CS=%.4f REV_A1=%.2f REV_A2=%.2f"
          % (P.MN, P.MT, P.ALPHA_N_DEG, math.degrees(P.ALPHA_T), P.BETA_DEG, P.A_CS, P.REV_A1, P.REV_A2))

    print("\n[1] GEARS (fundamentals / tooth_loop / full_outline / undercut)")
    print("%-11s %3s %5s %8s %8s %8s %8s %7s %6s %6s %6s %5s %-4s %-4s %-4s %s"
          % ("gear", "z", "fillet", "d", "db", "da", "df", "s_a", "s_a/mt", "zmin", "eps_a", "twst", "loop", "outl", "undc", "status"))
    for name, g in P.GEARS.items():
        row = check_one_gear(name, g)
        k = row["key"]
        print("%-11s %3d %7s %8.3f %8.3f %8.3f %8.3f %7.3f %6.3f %6.2f %6.3f %5.1f %-4s %-4s %-4s %s%s"
              % (name, k["z"], k["fillet_case"], k["d"], k["db"], k["da"], k["df"], k["tip_thickness"],
                 k["tip_thickness_ratio_mt"], k["min_teeth_no_undercut"], k["contact_ratio_transverse"],
                 k["twist_deg"], "OK" if k["tooth_loop_self_intersections"] == 0 else "BAD",
                 "OK" if k["full_outline_self_intersections"] == 0 else "BAD",
                 "NO" if not k["undercut_risk"] else "RISK",
                 "PASS" if row["ok"] else "FAIL",
                 ("  warns=" + str(k["warnings"])) if k["warnings"] else ""))

    print("\n[2] MESH SWEEPS (2D transverse polygon, 24 steps over one pitch rotation of A)")
    print("%-14s %-17s %9s %8s %8s %8s %9s %9s %10s %-5s %s"
          % ("mesh", "gears", "a", "eps_a", "eps_b", "eps_tot", "min_clear", "analytic", "overlap", "phase", "status"))
    for label, na, nb, cd in MESH_LIST:
        row = check_one_mesh(label, na, nb, cd)
        print("%-14s %-17s %9.3f %8.3f %8.3f %8.3f %9.5f %9.5f %10.5f %5.1f %s%s"
              % (label, "%s/%s" % (na, nb), row["center_distance"], row["eps_alpha"], row["eps_beta"],
                 row["eps_total"], row["min_clearance"], row["expected_flank_gap"], row["overlap_area"],
                 row["phase_deg"], "PASS" if row["ok"] else "FAIL",
                 ("  searched_phase" if row["phase_searched"] else "")))

    print("\n[3] ENGINE VALIDATION / NEGATIVE CONTROLS")
    eng = check_engine()
    for c in CHECKS:
        if c["name"].startswith("engine/"):
            print("    %-40s %-4s  %s" % (c["name"], "PASS" if c["ok"] else "FAIL", c["detail"]))

    print("\n[4] PREVIEWS")
    prev = export_previews()
    for p in (prev["dxf"], prev["png"], prev["png_zoom"]):
        print("    %s  (%d bytes)" % (p, os.path.getsize(p)))

    passed = sum(1 for c in CHECKS if c["ok"])
    failed = len(CHECKS) - passed
    gear_warnings = {r["name"]: r["warnings"] for r in GEAR_ROWS if r["warnings"]}
    undercut = {r["name"]: r["key"]["undercut_risk"] for r in GEAR_ROWS}
    print("\n" + "=" * 118)
    print("SUMMARY: %d checks, %d PASS, %d FAIL | undercut risks: %s | warnings: %s | %.2f s"
          % (len(CHECKS), passed, failed, [k for k, v in undercut.items() if v] or "none", gear_warnings or "none",
             time.time() - t0))
    print("RESULT:", "ALL PASS" if failed == 0 else "FAILURES PRESENT")

    report = {
        "script": "14_Automation/Validation_Scripts/test_gear_math.py",
        "module": "14_Automation/Build_Scripts/tmt_gear_math.py",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "params": {"mn": P.MN, "alpha_n_deg": P.ALPHA_N_DEG, "beta_deg": P.BETA_DEG, "mt": P.MT,
                   "alpha_t_deg": math.degrees(P.ALPHA_T), "backlash_normal": P.BACKLASH_NORMAL,
                   "backlash_transverse": P.BACKLASH_TRANSVERSE, "a_cs": P.A_CS,
                   "rev_a1": P.REV_A1, "rev_a2": P.REV_A2,
                   "root_fillet_coef": P.ROOT_FILLET_COEF},
        "summary": {"checks_total": len(CHECKS), "passed": passed, "failed": failed,
                    "all_pass": failed == 0,
                    "undercut_risks": {k: v for k, v in undercut.items() if v},
                    "gear_warnings": gear_warnings},
        "gears": {r["name"]: r["key"] for r in GEAR_ROWS},
        "meshes": {r["label"]: {k: v for k, v in r.items() if k not in ("label",)} for r in MESH_ROWS},
        "engine_validation": eng,
        "previews": prev,
        "checks": CHECKS,
    }
    report_path = os.path.join(OUT_DIR, "gear_math_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print("report:", report_path)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

