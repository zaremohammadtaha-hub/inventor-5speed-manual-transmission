# -*- coding: utf-8 -*-
"""S5M 5-Speed Manual Transmission - pure-Python involute gear geometry engine.

No Autodesk Inventor / COM dependency.  Units: mm; radians internally, degrees in
reported *_deg fields.

Public API
----------
fundamentals(spec)                      -> dict of all gear dimensions / angles
tooth_loop(spec, tooth_index=0, ...)    -> CCW closed polygon (list of (x, y) mm) of ONE
                                           tooth, overlapping a root cylinder of radius rf
full_outline(spec, ...)                 -> CCW closed polygon of the whole gear outer profile
check_gear(spec, mate=None, center_distance=None) -> undercut / tip / contact-ratio checks
pair_mesh_check(spec_a, spec_b, center_distance, phase_deg=0.0, sweep_deg=None, steps=24)
                                        -> 2D transverse polygon clearance / overlap sweep
twist_deg(spec)                         -> signed total helix twist over face width (deg)

Conventions
-----------
* spec is a gear dict as in tmt_params.GEARS: z, mn, alpha_n_deg, beta_deg, hand, b, x.
* Transverse plane geometry (ISO 21771 / DIN 3960 spur & helical equivalent):
    mt = mn / cos(beta),  tan(alpha_t) = tan(alpha_n) / cos(beta)
    d = mt z,  db = d cos(alpha_t),  da = d + 2 mn (ha* + x),  df = d - 2 mn (hf* - x)
  with ha*=ADDENDUM_COEF, hf*=DEDENDUM_COEF, fillet radius rho_f=ROOT_FILLET_COEF*mn from
  tmt_params.  Transverse backlash used by one gear pair is
  jt = BACKLASH_NORMAL / cos(beta) (== BACKLASH_TRANSVERSE for the 20 deg helical gears);
  each gear tooth is thinned by jt/2 at its reference (pitch) circle, so the pair gets
  the full transverse backlash jt (half on each flank when centred).
* Tooth 0 is centred on +X; tooth k is centred at theta_c = k * 2*pi/z (CCW positive).
* Involute flank (upper / +angle side, going root -> tip):
    half-angle at radius rho:  psi(rho) = psi_p + inv(alpha_t) - inv(alpha_rho)
    inv(a) = tan(a) - a,  cos(alpha_rho) = rb / rho,  psi_p = s_t / (2 r)
  Roll parameter t = tan(alpha_rho); involute point (rb sqrt(1+t^2), angle psi_b - (t - atan t)).
* Root fillet: circular arc of radius rho_f, tangent to the root circle and:
    - "radial" case (rb > rf + rho_f region): tangent to the radial line at angle psi_b that
      continues the involute below the base circle (involute tangent at its base cusp IS radial);
    - "involute" case (rb < rf + rho_f): tangent directly to the involute flank above rb.
  Analytic tangency equations (verified in tests):
    radial:   phi_c = psi_b + asin(rho_f / Rc),  r_tan = sqrt(Rc^2 - rho_f^2)
    involute: t_f = (sqrt(Rc^2 - rb^2) - rho_f) / rb,  C = P(t_f) + rho_f * N(t_f)
  where Rc = rf + rho_f and N(t) is the unit normal of the involute pointing into the space.
* tooth_loop() closes the tooth down to radius rf - embed (radial sides + bottom arc at
  rf - embed) so it overlaps a root cylinder of radius rf for a robust CAD union; the fillet
  arc is tangent to the root circle at radius rf, so the union with the cylinder is smooth.
  The material boundary of the finished gear is full_outline() (teeth + root arcs at rf).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import tmt_params as P  # noqa: E402  (single source of truth, read-only)

__all__ = [
    "fundamentals", "tooth_loop", "full_outline", "check_gear", "pair_mesh_check",
    "twist_deg", "contact_ratio_pair", "polygon_area", "polygon_is_ccw",
    "polygon_self_intersections", "polygon_metrics",
]

_TWO_PI = 2.0 * math.pi


def _wrap_pi(a):
    """Wrap angle to (-pi, pi]."""
    return (a + math.pi) % _TWO_PI - math.pi


def _inv(a):
    """Involute function inv(a) = tan(a) - a."""
    return math.tan(a) - a


def _hand_sign(hand, beta_deg):
    if abs(beta_deg) < 1e-12:
        return 0.0
    h = str(hand).strip().upper()
    if h.startswith("R"):
        return 1.0
    if h.startswith("L"):
        return -1.0
    return 0.0


# ====================================================================== fundamentals
def fundamentals(spec):
    """Return all fundamental gear dimensions / angles for a gear spec dict.

    Keys include (mm / deg / rad as named): z, mn, mt, alpha_n_deg, alpha_n_rad,
    alpha_t_deg, alpha_t_rad, beta_deg, beta_rad, hand, hand_sign, x, b, ha, hf,
    d, db, da, df, r, rb, ra, rf, inv_alpha_t, inv_alpha_a, alpha_a_deg, t_a, psi_b,
    psi_p, psi_a, s_ref, s_t (tooth thickness at pitch circle, transverse, after
    backlash reduction jt/2), jt, backlash_per_gear, angular_pitch, p_t, p_bt
    (base pitch), p_n, rho_f, fillet_case, fillet_phi_c, fillet_center, r_tan, t_f,
    theta_f, rho_f_start, form_radius, form_diameter, root_land, tip_thickness,
    ra_profile, psi_a_profile, twist_deg, z_virtual, min_teeth_no_undercut,
    undercut_risk.
    """
    z = int(spec["z"])
    mn = float(spec["mn"])
    alpha_n_deg = float(spec.get("alpha_n_deg", 20.0))
    beta_deg = float(spec.get("beta_deg", 0.0))
    hand = str(spec.get("hand", "S" if abs(beta_deg) < 1e-12 else "R"))
    hand_sign = _hand_sign(hand, beta_deg)
    x = float(spec.get("x", 0.0))
    b = float(spec.get("b", 0.0))

    an = math.radians(alpha_n_deg)
    beta = math.radians(beta_deg)
    cb = math.cos(beta)
    mt = mn / cb
    alpha_t = math.atan(math.tan(an) / cb)

    d = mt * z
    r = 0.5 * d
    db = d * math.cos(alpha_t)
    rb = 0.5 * db

    ha_coef = P.ADDENDUM_COEF + x
    hf_coef = P.DEDENDUM_COEF - x
    ha = mn * ha_coef
    hf = mn * hf_coef
    da = d + 2.0 * ha
    df = d - 2.0 * hf
    ra = 0.5 * da
    rf = 0.5 * df

    inv_at = _inv(alpha_t)
    p_t = math.pi * mt
    p_bt = p_t * math.cos(alpha_t)          # base pitch (transverse)
    p_n = math.pi * mn

    # transverse backlash for this helix angle (== BACKLASH_TRANSVERSE at beta=BETA)
    jt = P.BACKLASH_NORMAL / cb if cb > 0 else P.BACKLASH_NORMAL
    jt_per_gear = 0.5 * jt
    # reference transverse tooth thickness with profile shift, then per-gear thinning
    s_ref = mt * (0.5 * math.pi + 2.0 * x * math.tan(an))
    s_t = s_ref - jt_per_gear
    psi_p = s_t / (2.0 * r)
    angular_pitch = _TWO_PI / z

    # tip geometry
    if ra > rb:
        alpha_a = math.acos(max(-1.0, min(1.0, rb / ra)))
        inv_a = _inv(alpha_a)
        psi_a = psi_p + inv_at - inv_a
        t_a = math.tan(alpha_a)
    else:
        alpha_a = 0.0
        inv_a = 0.0
        psi_a = psi_p + inv_at
        t_a = 0.0

    tip_pointed = psi_a <= 1e-9
    ra_profile = ra
    psi_a_profile = psi_a
    if tip_pointed:
        # pointed tooth: truncate profile at radius where half-angle vanishes
        lo, hi = rb, max(ra, rb * 1.000001)
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            aa = math.acos(max(-1.0, min(1.0, rb / mid)))
            val = psi_p + inv_at - _inv(aa)
            if val > 0.0:
                lo = mid
            else:
                hi = mid
        ra_profile = 0.5 * (lo + hi)
        psi_a_profile = 0.0
        tip_thickness = 0.0
    else:
        tip_thickness = 2.0 * ra * psi_a

    # root fillet: circular arc radius rho_f tangent to root circle rf and to flank
    rho_f = P.ROOT_FILLET_COEF * mn
    Rc = rf + rho_f
    psi_b = psi_p + inv_at
    if Rc * Rc - rb * rb <= rho_f * rho_f:
        # radial flank extension below base circle + fillet tangent to that radial line
        fillet_case = "radial"
        r_tan = math.sqrt(max(Rc * Rc - rho_f * rho_f, 0.0))
        phi_c = psi_b + math.asin(min(1.0, rho_f / Rc))
        t_f = 0.0
        theta_f = psi_b
        rho_f_start = rb
        t_start = 0.0
        fillet_center = (Rc * math.cos(phi_c), Rc * math.sin(phi_c))
        form_radius = rb
    else:
        # fillet tangent directly to involute flank at roll parameter t_f > 0
        fillet_case = "involute"
        t_f = (math.sqrt(max(Rc * Rc - rb * rb, 0.0)) - rho_f) / rb
        if t_f < 0.0:
            t_f = 0.0
        theta_f = psi_b - (t_f - math.atan(t_f))
        rho_f_start = rb * math.sqrt(1.0 + t_f * t_f)
        pf = (rho_f_start * math.cos(theta_f), rho_f_start * math.sin(theta_f))
        nang = psi_b + 0.5 * math.pi - t_f
        fillet_center = (pf[0] + rho_f * math.cos(nang), pf[1] + rho_f * math.sin(nang))
        r_tan = rho_f_start
        phi_c = math.atan2(fillet_center[1], fillet_center[0])
        t_start = t_f
        form_radius = rho_f_start

    root_land_angle = 2.0 * (math.pi / z - phi_c)
    root_land = rf * root_land_angle

    # helix twist over face width: RH positive along +Z, LH negative, spur 0
    twist_total = math.degrees(b * math.tan(abs(beta)) / r) if r > 0 else 0.0
    twist = twist_total * hand_sign

    sin_at = math.sin(alpha_t)
    z_min_undercut = 2.0 * cb * (P.ADDENDUM_COEF - x) / (sin_at * sin_at) if sin_at > 0 else float("inf")
    undercut_risk = z < z_min_undercut - 1e-9
    z_virtual = z / (cb ** 3) if cb > 0 else float(z)

    f = {
        "z": z, "mn": mn, "mt": mt,
        "alpha_n_deg": alpha_n_deg, "alpha_n_rad": an,
        "alpha_t_deg": math.degrees(alpha_t), "alpha_t_rad": alpha_t,
        "beta_deg": beta_deg, "beta_rad": beta, "hand": hand, "hand_sign": hand_sign,
        "x": x, "b": b,
        "ha_coef": ha_coef, "hf_coef": hf_coef, "ha": ha, "hf": hf,
        "c_clearance": mn * (P.DEDENDUM_COEF - P.ADDENDUM_COEF),
        "d": d, "db": db, "da": da, "df": df, "r": r, "rb": rb, "ra": ra, "rf": rf,
        "inv_alpha_t": inv_at, "inv_alpha_a": inv_a, "alpha_a_deg": math.degrees(alpha_a),
        "t_a": t_a, "psi_b": psi_b, "psi_b_deg": math.degrees(psi_b),
        "p_t": p_t, "p_bt": p_bt, "p_n": p_n,
        "pitch": p_t, "base_pitch": p_bt,
        "jt": jt, "backlash_total": jt, "backlash_per_gear": jt_per_gear,
        "jt_per_gear": jt_per_gear, "backlash_normal": P.BACKLASH_NORMAL,
        "s_ref": s_ref, "tooth_thickness_ref": s_ref,
        "s_t": s_t, "tooth_thickness_pitch": s_t,
        "psi_p": psi_p, "angular_pitch": angular_pitch, "half_angular_pitch": 0.5 * angular_pitch,
        "psi_a": psi_a, "psi_a_profile": psi_a_profile,
        "tip_thickness": tip_thickness, "tip_thickness_ratio_mt": tip_thickness / mt,
        "tip_pointed": tip_pointed, "ra_profile": ra_profile,
        "rho_f": rho_f, "fillet_radius": rho_f, "fillet_case": fillet_case,
        "fillet_phi_c": phi_c, "fillet_center": fillet_center,
        "Rc": Rc, "r_tan": r_tan,
        "t_f": t_f, "theta_f": theta_f, "rho_f_start": rho_f_start, "t_start": t_start,
        "form_radius": form_radius, "form_diameter": 2.0 * form_radius,
        "root_land_angle": root_land_angle, "root_land": root_land, "root_land_ok": root_land > 0.0,
        "twist_deg": twist, "twist_total_deg": twist_total,
        "z_virtual": z_virtual, "min_teeth_no_undercut": z_min_undercut,
        "undercut_risk": bool(undercut_risk),
    }
    return f


def twist_deg(spec):
    """Total profile rotation over face width in degrees.

    +degrees(b tan|beta| / r) for RH, - for LH, 0 for spur (along local +Z).
    """
    return float(fundamentals(spec)["twist_deg"])


# ====================================================================== profile builder
def _upper_side_local(f, n_flank=14, n_fillet=5):
    """Points on the +angle flank of tooth 0 (tooth axis +X), root -> tip, inclusive.

    Starts at the root-circle fillet tangency (rf, +phi_c) and ends at the tip corner
    (ra_profile, +psi_a_profile).  Both endpoints and segment junctions are exact.
    """
    n_flank = int(max(1, n_flank))
    n_fillet = int(max(1, n_fillet))
    ra = f["ra_profile"]
    psi_a = f["psi_a_profile"]
    psi_b = f["psi_b"]
    phi_c = f["fillet_phi_c"]
    rf = f["rf"]
    rb = f["rb"]
    rho_f = f["rho_f"]
    cx, cy = f["fillet_center"]
    case = f["fillet_case"]
    pts = []
    B = (rf * math.cos(phi_c), rf * math.sin(phi_c))
    if case == "radial":
        A = (f["r_tan"] * math.cos(psi_b), f["r_tan"] * math.sin(psi_b))
        a0 = math.atan2(B[1] - cy, B[0] - cx)
        a1 = math.atan2(A[1] - cy, A[0] - cx)
        da = _wrap_pi(a1 - a0)
        for k in range(n_fillet):
            a = a0 + da * k / n_fillet
            pts.append((cx + rho_f * math.cos(a), cy + rho_f * math.sin(a)))
        pts[0] = B
        pts.append(A)
        if rb - f["r_tan"] > 1e-9:
            pts.append((rb * math.cos(psi_b), rb * math.sin(psi_b)))
        t0 = 0.0
    else:
        P_f = (f["rho_f_start"] * math.cos(f["theta_f"]), f["rho_f_start"] * math.sin(f["theta_f"]))
        a0 = math.atan2(B[1] - cy, B[0] - cx)
        a1 = math.atan2(P_f[1] - cy, P_f[0] - cx)
        da = _wrap_pi(a1 - a0)
        for k in range(n_fillet + 1):
            a = a0 + da * k / n_fillet
            pts.append((cx + rho_f * math.cos(a), cy + rho_f * math.sin(a)))
        pts[0] = B
        pts[-1] = P_f
        t0 = f["t_f"]
    t_a = f["t_a"]
    for k in range(1, n_flank + 1):
        t = t0 + (t_a - t0) * k / n_flank
        rho = rb * math.sqrt(1.0 + t * t)
        th = psi_b - (t - math.atan(t))
        pts.append((rho * math.cos(th), rho * math.sin(th)))
    pts[-1] = (ra * math.cos(psi_a), ra * math.sin(psi_a))
    return pts


def _clean_closed(pts, tol=1e-9):
    """Remove consecutive duplicate points (and closing duplicate); keep CCW order."""
    out = []
    for p in pts:
        if not out or (abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol):
            out.append((float(p[0]), float(p[1])))
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    # guaranteed CCW: positive signed area
    area2 = 0.0
    n = len(out)
    for i in range(n):
        x0, y0 = out[i]
        x1, y1 = out[(i + 1) % n]
        area2 += x0 * y1 - y0 * x1
    if area2 < 0.0:
        out.reverse()
    return out


# ====================================================================== single tooth loop
def tooth_loop(spec, tooth_index=0, n_flank=14, n_fillet=5, n_tip=3, n_root=3, embed=0.4):
    """Return ONE closed tooth polygon (list of (x, y) mm, CCW, first point not repeated).

    The tooth is centred on angle theta_c = tooth_index * 2*pi/z (tooth 0 on +X).
    Boundary: lower fillet -> lower flank (involute) -> tip land -> upper flank (involute)
    -> upper fillet -> radial down to rf-embed -> bottom arc at rf-embed -> close radially
    to the lower root tangency.  It overlaps a root cylinder of radius rf by `embed` for a
    robust union; the bottom of the loop is at radius rf - embed.
    """
    f = fundamentals(spec)
    embed = float(embed)
    if embed <= 0.0:
        raise ValueError("embed must be > 0 so the tooth loop overlaps the root cylinder")
    r_emb = f["rf"] - embed
    if r_emb <= 0.0:
        raise ValueError("embed too large: rf - embed <= 0")
    n_tip = int(max(1, n_tip))
    n_root = int(max(1, n_root))
    ra = f["ra_profile"]
    psi_a = f["psi_a_profile"]
    phi_c = f["fillet_phi_c"]
    upper = _upper_side_local(f, n_flank, n_fillet)
    local = []
    # lower side: root -> tip (mirror of upper side across X axis)
    local.extend((x, -y) for (x, y) in upper)
    # tip land arc: -psi_a -> +psi_a (CCW), interior points only
    for k in range(1, n_tip):
        ang = -psi_a + 2.0 * psi_a * k / n_tip
        local.append((ra * math.cos(ang), ra * math.sin(ang)))
    # upper side: tip -> root (exact mirrored endpoints)
    local.extend(reversed(upper))
    # embed into root cylinder: radial down at +phi_c, arc clockwise at r_emb, close radial up
    local.append((r_emb * math.cos(phi_c), r_emb * math.sin(phi_c)))
    for k in range(1, n_root + 1):
        ang = phi_c - 2.0 * phi_c * k / n_root
        local.append((r_emb * math.cos(ang), r_emb * math.sin(ang)))
    # rotate tooth 0 to requested tooth position (CCW)
    theta_c = _TWO_PI * float(tooth_index) / f["z"]
    c, s = math.cos(theta_c), math.sin(theta_c)
    pts = [(x * c - y * s, x * s + y * c) for (x, y) in local]
    return _clean_closed(pts)


# ====================================================================== full outline
def _outline_template(f, n_flank=10, n_fillet=4, n_tip=2, n_root_arc=2):
    """Numpy array (N,2) of the full CCW gear outline with tooth 0 centred on +X."""
    n_tip = int(max(1, n_tip))
    n_root_arc = int(max(1, n_root_arc))
    ra = f["ra_profile"]
    psi_a = f["psi_a_profile"]
    phi_c = f["fillet_phi_c"]
    rf = f["rf"]
    z = f["z"]
    upper = _upper_side_local(f, n_flank, n_fillet)
    tooth = [(x, -y) for (x, y) in upper]          # lower root -> lower tip
    for k in range(1, n_tip):
        ang = -psi_a + 2.0 * psi_a * k / n_tip
        tooth.append((ra * math.cos(ang), ra * math.sin(ang)))
    tooth.extend(reversed(upper))                  # upper tip -> upper root
    pitch = _TWO_PI / z
    gap = pitch - 2.0 * phi_c                       # root arc angle between adjacent teeth
    if gap < -1e-12:
        raise ValueError("root fillets overlap (phi_c > pi/z); root land is negative")
    pts = np.empty((z * (len(tooth) + max(0, n_root_arc - 1)), 2), dtype=float)
    idx = 0
    for i in range(z):
        rot = i * pitch
        c, s = math.cos(rot), math.sin(rot)
        for x, y in tooth:
            pts[idx, 0] = x * c - y * s
            pts[idx, 1] = x * s + y * c
            idx += 1
        for k in range(1, n_root_arc):
            ang = rot + phi_c + gap * k / n_root_arc
            pts[idx, 0] = rf * math.cos(ang)
            pts[idx, 1] = rf * math.sin(ang)
            idx += 1
    pts = pts[:idx]
    # drop consecutive duplicates (e.g. a pointed tip collapses tip-arc points)
    if len(pts) > 1:
        d = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        keep = np.concatenate(([True], d > 1e-9))
        pts = pts[keep]
        if len(pts) > 1 and np.linalg.norm(pts[0] - pts[-1]) <= 1e-9:
            pts = pts[:-1]
    return pts


def full_outline(spec, n_flank=10, n_fillet=4, n_tip=2, n_root_arc=2, phase_deg=0.0, tooth_offset=0):
    """Full gear outer outline polygon (list of (x, y) mm, CCW, closed, first not repeated).

    Teeth (as in tooth_loop but without the embedded bottom) are joined by root-circle arcs
    at radius rf, i.e. the outer boundary of (root cylinder U teeth).  phase_deg rotates the
    whole gear CCW; tooth_offset rotates by tooth_offset * 2*pi/z.
    """
    f = fundamentals(spec)
    base = _outline_template(f, n_flank, n_fillet, n_tip, n_root_arc)
    ang = math.radians(float(phase_deg)) + _TWO_PI * float(tooth_offset) / f["z"]
    c, s = math.cos(ang), math.sin(ang)
    x = base[:, 0] * c - base[:, 1] * s
    y = base[:, 0] * s + base[:, 1] * c
    return list(zip(x.tolist(), y.tolist()))


# ====================================================================== polygon helpers
def _rotate(P, ang):
    c, s = math.cos(ang), math.sin(ang)
    return P @ np.array([[c, s], [-s, c]], dtype=float)


def _signed_area(P):
    return 0.5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)))


def polygon_area(points):
    """Unsigned area of a closed polygon given by vertices (first not repeated)."""
    P = np.asarray(points, dtype=float)
    return abs(_signed_area(P))


def polygon_is_ccw(points):
    P = np.asarray(points, dtype=float)
    return _signed_area(P) > 0.0


def _cross2(u, v):
    return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]


def polygon_self_intersections(points, tol=1e-9):
    """Count self-intersections of a closed polygon (non-adjacent edge pairs).

    Uses a KD-tree on edge midpoints; checks proper crossings plus endpoint-on-edge
    contact (excluding shared endpoints of adjacent edges).
    """
    P = np.asarray(points, dtype=float)
    n = len(P)
    if n < 4:
        return 0
    A = P
    B = np.roll(P, -1, axis=0)
    mids = 0.5 * (A + B)
    r = np.linalg.norm(B - A, axis=1)
    max_len = float(r.max())
    tree = cKDTree(mids)
    lists = tree.query_ball_point(mids, max_len + 1e-9)
    ii = []
    jj = []
    for i, js in enumerate(lists):
        for j in js:
            if j <= i:
                continue
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            ii.append(i)
            jj.append(j)
    if not ii:
        return 0
    ia = np.asarray(ii, dtype=np.int64)
    ib = np.asarray(jj, dtype=np.int64)
    p = A[ia]
    q = B[ia]
    u = A[ib]
    v = B[ib]
    rv = q - p
    sv = v - u
    d1 = _cross2(rv, u - p)
    d2 = _cross2(rv, v - p)
    d3 = _cross2(sv, p - u)
    d4 = _cross2(sv, q - u)
    proper = (((d1 > tol) & (d2 < -tol)) | ((d1 < -tol) & (d2 > tol))) & \
             (((d3 > tol) & (d4 < -tol)) | ((d3 < -tol) & (d4 > tol)))
    # endpoint-on-segment contact
    def on_seg(pt, a, b, d):
        return (np.abs(d) <= tol) & (np.sum((pt - a) * (pt - b), axis=1) <= tol * tol)
    touch = (on_seg(u, p, q, d1) | on_seg(v, p, q, d2) |
             on_seg(p, u, v, d3) | on_seg(q, u, v, d4))
    return int(np.count_nonzero(proper | touch))


# ====================================================================== 2D polygon intersection / distance
def _candidate_pairs(P, Q, radius):
    """All edge index pairs (i of P, j of Q) whose midpoints are within radius."""
    A0 = P
    A1 = np.roll(P, -1, axis=0)
    B0 = Q
    B1 = np.roll(Q, -1, axis=0)
    mA = 0.5 * (A0 + A1)
    mB = 0.5 * (B0 + B1)
    tree = cKDTree(mB)
    lists = tree.query_ball_point(mA, float(radius))
    counts = np.fromiter((len(l) for l in lists), dtype=np.int64, count=len(lists))
    total = int(counts.sum())
    if total == 0:
        return np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64)
    iA = np.repeat(np.arange(len(P), dtype=np.int64), counts)
    iB = np.fromiter((int(j) for l in lists for j in l), dtype=np.int64, count=total)
    return iA, iB


def _proper_crossings(P, Q):
    """Proper crossings between closed polygon boundaries P and Q."""
    A0 = P
    A1 = np.roll(P, -1, axis=0)
    B0 = Q
    B1 = np.roll(Q, -1, axis=0)
    max_a = float(np.max(np.linalg.norm(A1 - A0, axis=1)))
    max_b = float(np.max(np.linalg.norm(B1 - B0, axis=1)))
    rad = 0.5 * (max_a + max_b) + 1e-9
    iA, iB = _candidate_pairs(P, Q, rad)
    empty = {"iA": np.empty(0, dtype=np.int64), "iB": np.empty(0, dtype=np.int64),
             "t": np.empty(0), "u": np.empty(0)}
    if len(iA) == 0:
        return empty
    p = A0[iA]
    r = A1[iA] - A0[iA]
    q = B0[iB]
    s = B1[iB] - B0[iB]
    qp = q - p
    denom = _cross2(r, s)
    safe = np.where(np.abs(denom) > 1e-15, denom, 1.0)
    t = _cross2(qp, s) / safe
    u = _cross2(qp, r) / safe
    eps = 1e-12
    mask = (np.abs(denom) > 1e-15) & (t > eps) & (t < 1.0 - eps) & (u > eps) & (u < 1.0 - eps)
    return {"iA": iA[mask], "iB": iB[mask], "t": t[mask], "u": u[mask]}


def _points_in_polygon(pts, poly, chunk=256):
    """Vectorized even-odd ray casting.  pts (M,2), poly (N,2) closed implicitly."""
    pts = np.asarray(pts, dtype=float)
    poly = np.asarray(poly, dtype=float)
    if pts.size == 0:
        return np.zeros(0, dtype=bool)
    x1 = poly[:, 0]
    y1 = poly[:, 1]
    x2 = np.roll(poly[:, 0], -1)
    y2 = np.roll(poly[:, 1], -1)
    out = np.zeros(len(pts), dtype=bool)
    dy = y2 - y1
    denom = np.where(dy != 0.0, dy, 1.0)[None, :]
    dx = (x2 - x1)[None, :]
    for s in range(0, len(pts), chunk):
        x = pts[s:s + chunk, 0][:, None]
        y = pts[s:s + chunk, 1][:, None]
        cond = (y1[None, :] > y) != (y2[None, :] > y)
        xint = x1[None, :] + (y - y1[None, :]) * dx / denom
        hits = cond & (x < xint)
        out[s:s + chunk] = (np.count_nonzero(hits, axis=1) % 2) == 1
    return out


def _intersection_area(P, Q, cross):
    """Area of intersection of two simple polygons given their proper crossings.

    Green's theorem: intersection boundary = parts of dP inside Q + parts of dQ inside P
    (both traversed CCW).  Edges are split at crossings; sub-segment midpoints are sampled.
    """
    def process(A, B, edge_idx, tvals):
        n = len(A)
        A1 = np.roll(A, -1, axis=0)
        splits = {}
        if len(edge_idx):
            order = np.argsort(edge_idx, kind="stable")
            for ei, tv in zip(edge_idx[order], tvals[order]):
                splits.setdefault(int(ei), []).append(float(tv))
        acc = 0.0
        bxmin = float(B[:, 0].min())
        bxmax = float(B[:, 0].max())
        bymin = float(B[:, 1].min())
        bymax = float(B[:, 1].max())
        # --- edges without crossings: whole edge as one sub-segment (vectorized)
        crossed = np.zeros(n, dtype=bool)
        if splits:
            crossed[np.fromiter(splits.keys(), dtype=np.int64)] = True
        idx_plain = np.nonzero(~crossed)[0]
        if len(idx_plain):
            pa = A[idx_plain]
            pb = A1[idx_plain]
            mid = 0.5 * (pa + pb)
            cand = ((mid[:, 0] >= bxmin) & (mid[:, 0] <= bxmax) &
                    (mid[:, 1] >= bymin) & (mid[:, 1] <= bymax))
            if np.any(cand):
                pa_c = pa[cand]
                pb_c = pb[cand]
                inside = _points_in_polygon(mid[cand], B)
                if np.any(inside):
                    qa = pa_c[inside]
                    qb = pb_c[inside]
                    acc += float(np.sum(qa[:, 0] * qb[:, 1] - qa[:, 1] * qb[:, 0]))
        # --- edges with crossings: split at each crossing parameter
        if splits:
            sub_a = []
            sub_b = []
            sub_m = []
            for i, ts in splits.items():
                p0 = A[i]
                p1 = A1[i]
                tl = [0.0] + sorted(v for v in ts if 1e-12 < v < 1.0 - 1e-12) + [1.0]
                for a, b in zip(tl[:-1], tl[1:]):
                    if b - a <= 1e-14:
                        continue
                    ppa = p0 + (p1 - p0) * a
                    ppb = p0 + (p1 - p0) * b
                    sub_a.append(ppa)
                    sub_b.append(ppb)
                    sub_m.append(0.5 * (ppa + ppb))
            if sub_m:
                mids = np.asarray(sub_m)
                sa = np.asarray(sub_a)
                sb = np.asarray(sub_b)
                cand = ((mids[:, 0] >= bxmin) & (mids[:, 0] <= bxmax) &
                        (mids[:, 1] >= bymin) & (mids[:, 1] <= bymax))
                if np.any(cand):
                    inside = _points_in_polygon(mids[cand], B)
                    idx_in = np.nonzero(cand)[0][inside]
                    if len(idx_in):
                        qa = sa[idx_in]
                        qb = sb[idx_in]
                        acc += float(np.sum(qa[:, 0] * qb[:, 1] - qa[:, 1] * qb[:, 0]))
        return acc

    area2 = process(P, Q, cross["iA"], cross["t"]) + process(Q, P, cross["iB"], cross["u"])
    return abs(0.5 * area2)


def _pt_seg_dist(p, a, b):
    """Distance from point p to segment a-b (vectorized over rows)."""
    ab = b - a
    l2 = np.sum(ab * ab, axis=1)
    l2 = np.where(l2 > 0.0, l2, 1.0)
    t = np.clip(np.sum((p - a) * ab, axis=1) / l2, 0.0, 1.0)
    proj = a + ab * t[:, None]
    return np.linalg.norm(p - proj, axis=1)


def _boundary_distance(P, Q):
    """Minimum Euclidean distance between the boundaries of disjoint polygons P and Q."""
    A0 = P
    A1 = np.roll(P, -1, axis=0)
    B0 = Q
    B1 = np.roll(Q, -1, axis=0)
    max_a = float(np.max(np.linalg.norm(A1 - A0, axis=1)))
    max_b = float(np.max(np.linalg.norm(B1 - B0, axis=1)))
    half = 0.5 * (max_a + max_b)
    D = 2.0
    dmin = float("inf")
    for _ in range(12):
        rad = D + half + 1e-9
        iA, iB = _candidate_pairs(P, Q, rad)
        if len(iA) == 0:
            D *= 4.0
            continue
        p = A0[iA]
        q = A1[iA]
        r = B0[iB]
        s = B1[iB]
        d = np.minimum.reduce([
            _pt_seg_dist(p, r, s), _pt_seg_dist(q, r, s),
            _pt_seg_dist(r, p, q), _pt_seg_dist(s, p, q),
        ])
        # segment intersection -> 0 (only possible at touching)
        rv = q - p
        sv = s - r
        qp = r - p
        denom = _cross2(rv, sv)
        safe = np.where(np.abs(denom) > 1e-15, denom, 1.0)
        t = _cross2(qp, sv) / safe
        u = _cross2(qp, rv) / safe
        inter = (np.abs(denom) > 1e-15) & (t >= 0.0) & (t <= 1.0) & (u >= 0.0) & (u <= 1.0)
        d = np.where(inter, 0.0, d)
        dmin = float(d.min())
        if dmin <= D + 1e-12:
            return dmin  # every pair with distance <= D was in the candidate set -> exact
        D = max(dmin * 1.05 + 1e-6, D * 2.0)
    return dmin


def polygon_metrics(P, Q):
    """Return (min_clearance, overlap_area, overlap) for two CCW simple polygons.

    min_clearance = boundary distance in mm when disjoint, else 0.0
    overlap_area  = exact intersection area in mm^2 (0.0 when disjoint)
    overlap       = True when polygons intersect or one contains the other
    """
    P = np.asarray(P, dtype=float)
    Q = np.asarray(Q, dtype=float)
    cross = _proper_crossings(P, Q)
    if len(cross["iA"]) == 0:
        # no boundary crossings: either disjoint or one boundary lies completely inside
        if not bool(_points_in_polygon(P[:1], Q)[0] or _points_in_polygon(Q[:1], P)[0]):
            return _boundary_distance(P, Q), 0.0, False
    area = _intersection_area(P, Q, cross)
    return 0.0, float(area), True


# ====================================================================== mesh sweep
def pair_mesh_check(spec_a, spec_b, center_distance, phase_deg=0.0, sweep_deg=None, steps=24,
                    n_flank=10, n_fillet=4, n_tip=2, n_root_arc=2, return_steps=False):
    """2D transverse mesh test of external gear pair A (origin) and B (+center_distance, 0).

    Frame: line of centres along +X, A at origin, B at (center_distance, 0).  At phase 0
    (phase_deg=0) a tooth of A is centred on +X (toward B) and a tooth space of B is centred
    on -X (toward A).  Gear A is rotated by +phi and gear B by -phi*z_a/z_b (rolling without
    slip on the pitch circles), plus phase_deg applied to B relative to the ideal centred
    mesh.  If sweep_deg is None one full pitch rotation of A (360/z_a deg) is swept in
    `steps` equidistant configurations (endpoint duplicate omitted); otherwise 0..sweep_deg
    with steps+1 configurations.

    Returns dict: min_clearance (mm, over the sweep; 0 if any overlap), overlap_area (mm^2,
    maximum over the sweep), overlap_detected, phase_deg, sweep_deg, steps, per_step (if
    return_steps), center_distance, standard_center_distance, expected_flank_gap (analytic
    normal gap per flank for the centred mesh = 0.25*(jt_a+jt_b)*cos(alpha_t)), twist info.

    3D helix note: this test uses transverse profiles only.  Hands do not change the
    transverse outline; they set the axial twist.  For an external helical pair on parallel
    shafts use opposite hands (R pinion / L gear) with equal |beta|.  At axial station z the
    pinion profile is rotated by +z*tan|beta|/r_a (RH) and the gear by -z*tan|beta|/r_b (LH);
    because z_a/r_a = z_b/r_b = 2/mt, the gear's own LH twist exactly equals the conjugate
    rotation required by the pinion's axial phase shift, so the transverse mesh clearance is
    identical in every z plane (no extra axial phase correction needed when both gears are
    modelled with their own twist_deg over a common datum plane).  Same-hand helical gears
    do not mesh on parallel shafts.
    """
    fa = fundamentals(spec_a)
    fb = fundamentals(spec_b)
    a = float(center_distance)
    za, zb = fa["z"], fb["z"]
    A0 = _outline_template(fa, n_flank, n_fillet, n_tip, n_root_arc)
    B0 = _outline_template(fb, n_flank, n_fillet, n_tip, n_root_arc)
    if sweep_deg is None:
        sweep = _TWO_PI / za
        angles = [sweep * k / float(steps) for k in range(int(steps))]
        sweep_reported = math.degrees(sweep)
    else:
        sweep = math.radians(float(sweep_deg))
        angles = [sweep * k / float(steps) for k in range(int(steps) + 1)]
        sweep_reported = math.degrees(sweep)
    # ideal space-centred phase of B facing -X (space centre at angle pi)
    base_b = math.pi - math.pi / zb + math.radians(float(phase_deg))
    tx = np.array([a, 0.0])
    ratio = za / float(zb)
    per_step = []
    min_clear = float("inf")
    max_area = 0.0
    any_overlap = False
    worst_step = 0
    for k, phi in enumerate(angles):
        P = _rotate(A0, phi)
        Q = _rotate(B0, base_b - phi * ratio) + tx
        dist, area, ov = polygon_metrics(P, Q)
        per_step.append({"step": k, "phi_A_deg": math.degrees(phi), "clearance": float(dist),
                         "overlap_area": float(area), "overlap": bool(ov)})
        if dist < min_clear:
            min_clear = dist
            worst_step = k
        if area > max_area:
            max_area = area
        any_overlap = any_overlap or ov
    if any_overlap:
        min_clear = 0.0
    std_a = 0.5 * fa["mt"] * (za + zb) + fa["mn"] * (fa["x"] + fb["x"])
    warnings = []
    if abs(a - std_a) > 1e-6:
        warnings.append("center_distance %.4f differs from standard %.4f" % (a, std_a))
    if abs(fa["beta_deg"]) > 1e-9 and abs(fb["beta_deg"]) > 1e-9:
        if fa["hand_sign"] * fb["hand_sign"] >= 0:
            warnings.append("external helical pair should have opposite hands (R/L)")
    if abs(fa["alpha_t_deg"] - fb["alpha_t_deg"]) > 1e-6 or abs(fa["mt"] - fb["mt"]) > 1e-9:
        warnings.append("gears have different transverse module/pressure angle")
    expected_gap = 0.25 * (fa["jt"] + fb["jt"]) * math.cos(fa["alpha_t_rad"])
    res = {
        "z_a": za, "z_b": zb, "center_distance": a, "standard_center_distance": std_a,
        "phase_deg": float(phase_deg), "sweep_deg": sweep_reported, "steps": int(steps),
        "min_clearance": float(min_clear), "overlap_area": float(max_area),
        "overlap_detected": bool(any_overlap), "worst_step": int(worst_step),
        "expected_flank_gap": float(expected_gap),
        "min_clearance_over_expected": (float(min_clear / expected_gap) if expected_gap > 0 else None),
        "twist_a_deg": fa["twist_deg"], "twist_b_deg": fb["twist_deg"],
        "warnings": warnings,
        "helix_note": ("transverse profile test; RH/LH only sets 3D axial twist - for opposite-hand "
                       "parallel-shaft helical pairs the mesh phase is invariant along z"),
    }
    if return_steps:
        res["per_step"] = per_step
    return res


# ====================================================================== contact ratio & checks
def contact_ratio_pair(fa, fb, center_distance=None, common_face_width=None):
    """Transverse / overlap / total contact ratio for an external pair (fundamentals dicts)."""
    za, zb = fa["z"], fb["z"]
    std_a = 0.5 * fa["mt"] * (za + zb) + fa["mn"] * (fa["x"] + fb["x"])
    a = std_a if center_distance is None else float(center_distance)
    rb1, rb2 = fa["rb"], fb["rb"]
    ra1, ra2 = fa["ra_profile"], fb["ra_profile"]
    alpha_t = fa["alpha_t_rad"]
    p_bt = math.pi * fa["mt"] * math.cos(alpha_t)
    if a > rb1 + rb2:
        alpha_wt = math.acos((rb1 + rb2) / a)
        g_alpha = (math.sqrt(max(ra1 * ra1 - rb1 * rb1, 0.0))
                   + math.sqrt(max(ra2 * ra2 - rb2 * rb2, 0.0))
                   - a * math.sin(alpha_wt))
        eps_alpha = g_alpha / p_bt
    else:
        alpha_wt = 0.0
        g_alpha = 0.0
        eps_alpha = 0.0
    b = min(fa["b"], fb["b"]) if common_face_width is None else float(common_face_width)
    beta = abs(fa["beta_rad"])
    eps_beta = b * math.sin(beta) / (math.pi * fa["mn"]) if beta > 0 else 0.0
    eps_total = eps_alpha + eps_beta
    return {
        "center_distance": a, "standard_center_distance": std_a,
        "operating_alpha_t_deg": math.degrees(alpha_wt),
        "path_of_contact": g_alpha, "base_pitch": p_bt,
        "eps_alpha": eps_alpha, "eps_beta": eps_beta, "eps_total": eps_total,
        "contact_ratio_transverse": eps_alpha, "contact_ratio_overlap": eps_beta,
        "contact_ratio_total": eps_total, "contact_ratio": eps_total,
        "common_face_width": b, "overlap_face_width": b,
    }


def _spec_matches(g, spec):
    try:
        if int(g["z"]) != int(spec["z"]):
            return False
        for key in ("mn", "alpha_n_deg", "beta_deg", "b", "x"):
            if key in spec and abs(float(g.get(key, 0.0)) - float(spec.get(key, 0.0))) > 1e-9:
                return False
        if "hand" in spec and str(g.get("hand", "")).upper() != str(spec["hand"]).upper():
            return False
        return True
    except Exception:
        return False


def _auto_mate(spec):
    """Find the mating gear from tmt_params (first listed pair containing this gear)."""
    try:
        pairs = [(name, g1, g2, P.A_CS) for name, (g1, g2) in P.GEAR_PAIRS.items()]
        pairs.append(("reverse_cs_idler", "rev_cs", "rev_idler", P.REV_A1))
        pairs.append(("reverse_idler_out", "rev_idler", "rev_out", P.REV_A2))
        for pname, g1, g2, a in pairs:
            if _spec_matches(P.GEARS[g1], spec):
                return P.GEARS[g2], float(a), "%s (%s<->%s)" % (pname, g1, g2)
            if _spec_matches(P.GEARS[g2], spec):
                return P.GEARS[g1], float(a), "%s (%s<->%s)" % (pname, g1, g2)
    except Exception:
        pass
    return None


def check_gear(spec, mate=None, center_distance=None):
    """Gear sanity / quality checks.

    Returns dict: undercut_risk, min_teeth_no_undercut, z_virtual, tip_thickness,
    tip_thickness_ratio_mt, tip_thickness_ok, form_diameter, form_radius, root_land,
    root_fillet_radius, fillet_case, contact_ratio{,_transverse,_overlap,_total},
    contact_ratio_source, mate_z, center_distance, warnings, ok.
    If mate is None the pair from tmt_params is auto-detected (by matching z/module/
    helix/face/hand) to compute a meaningful contact ratio; otherwise a self-pair is used.
    """
    f = fundamentals(spec)
    warnings = []
    if f["undercut_risk"]:
        warnings.append("undercut risk: z=%d < z_min_no_undercut=%.2f"
                        % (f["z"], f["min_teeth_no_undercut"]))
    tip_limit = 0.2 * f["mt"]
    tip_ok = f["tip_thickness"] > tip_limit + 1e-12
    if f["tip_pointed"]:
        warnings.append("tooth is pointed before reaching tip diameter da")
    if not tip_ok and not f["tip_pointed"]:
        warnings.append("tip thickness %.3f mm <= 0.2*mt (%.3f mm)" % (f["tip_thickness"], tip_limit))
    if not f["root_land_ok"]:
        warnings.append("root fillets overlap: root land %.3f mm" % f["root_land"])

    source = "self-pair (no mate info)"
    a_req = center_distance
    mate_spec = mate
    if mate_spec is None:
        auto = _auto_mate(spec)
        if auto is not None:
            mate_spec, a_auto, source = auto
            if a_req is None:
                a_req = a_auto
        else:
            mate_spec = spec
    fb = fundamentals(mate_spec)
    cr = contact_ratio_pair(f, fb, a_req)
    if cr["eps_alpha"] < 1.2:
        warnings.append("transverse contact ratio %.2f < 1.2" % cr["eps_alpha"])

    ok = (not f["undercut_risk"]) and tip_ok and f["root_land_ok"] and (cr["eps_alpha"] >= 1.2)
    return {
        "z": f["z"], "mn": f["mn"], "mt": f["mt"],
        "undercut_risk": bool(f["undercut_risk"]),
        "min_teeth_no_undercut": float(f["min_teeth_no_undercut"]),
        "z_virtual": float(f["z_virtual"]),
        "tip_thickness": float(f["tip_thickness"]),
        "tip_thickness_ratio_mt": float(f["tip_thickness_ratio_mt"]),
        "tip_thickness_ok": bool(tip_ok),
        "tip_pointed": bool(f["tip_pointed"]),
        "form_diameter": float(f["form_diameter"]),
        "form_radius": float(f["form_radius"]),
        "base_diameter": float(f["db"]),
        "root_land": float(f["root_land"]),
        "root_fillet_radius": float(f["rho_f"]),
        "fillet_case": f["fillet_case"],
        "contact_ratio": float(cr["eps_total"]),
        "contact_ratio_transverse": float(cr["eps_alpha"]),
        "contact_ratio_overlap": float(cr["eps_beta"]),
        "contact_ratio_total": float(cr["eps_total"]),
        "operating_alpha_t_deg": float(cr["operating_alpha_t_deg"]),
        "contact_ratio_source": source,
        "mate_z": fb["z"],
        "center_distance": float(cr["center_distance"]),
        "warnings": warnings,
        "ok": bool(ok),
    }



