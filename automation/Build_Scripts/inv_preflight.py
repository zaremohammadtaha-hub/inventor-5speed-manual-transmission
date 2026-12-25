"""Pure-Python preflight checks (NO Inventor / COM needed).

Run these BEFORE building or assembling parts to catch the classic errors that
an interference test cannot see:

* fillet applied along an edge that bridges a slot / opening (H12 Body R9 case),
* a bolt / nut stack that is too long for the actual stack (under-head vs
  clamp length + washer + nut -> floating nut, interference stays 0!),
* thread engagement length, simple diameter fits, range box and volume checks,
* analytic reference volumes for the common primitives.

All dimensions in millimetres / mm3.
"""
import math

TOL = 1e-6


# --------------------------------------------------------------------------- checks
def check(name, ok, detail="", value=None, expected=None):
    return {"name": name, "ok": bool(ok), "detail": detail, "value": value, "expected": expected}


def run_checks(checks, title="PREFLIGHT"):
    print("=" * 72)
    print(title)
    print("=" * 72)
    all_ok = True
    for c in checks:
        all_ok = all_ok and c["ok"]
        print("  [%s] %-34s %s" % ("OK" if c["ok"] else "FAIL", c["name"], c.get("detail", "")))
    print("-" * 72)
    print("  RESULT:", "ALL OK" if all_ok else "** ISSUES FOUND **", "(%d checks)" % len(checks))
    return all_ok


# --------------------------------------------------------------------------- geometry rules
def fillet_bridges_opening(edge_span, opening_span, edge_z, opening_z_range, tol=0.05):
    """True if a fillet along a straight edge would bridge an opening below/above it.

    edge_span      : (x0, x1) along the edge
    opening_span   : (x0, x1) of the slot / hole projection on the same axis
    edge_z         : coordinate of the edge along the fillet normal axis
    opening_z_range: (z0, z1) of the opening; if one of its ends touches edge_z
                     the opening is open towards the edge (e.g. a slot cut up to
                     the step) and the fillet material would bridge across it
                     unless the edge is split by the cut first (apply cut -> fillet).
    """
    e0, e1 = sorted(edge_span)
    o0, o1 = sorted(opening_span)
    z0, z1 = sorted(opening_z_range)
    touches = abs(z0 - edge_z) <= tol or abs(z1 - edge_z) <= tol
    straddles = e0 < o0 - tol and e1 > o1 + tol
    return bool(touches and straddles)


def bolt_engagement(name, bolt_tip, thread_start, nut_span, washer_span=None, head_bearing=None, min_engaged=1.0):
    """Axial engagement check for a bolt/nut stack (signed coordinates along the bolt axis).

    bolt_tip     : coordinate of the bolt tip
    thread_start : coordinate where the thread zone starts
    nut_span     : (y0, y1) of the nut
    Returns a check dict; FAILS when the bolt tip does not reach into the nut
    (gap > 0) or the engaged length is below min_engaged.
    """
    n0, n1 = sorted(nut_span)
    t0, t1 = sorted((thread_start, bolt_tip))
    gap = max(0.0, n0 - t1) if t1 < n0 else max(0.0, t0 - n1)
    overlap = max(0.0, min(t1, n1) - max(t0, n0))
    ok = gap <= 0.05 and overlap >= min_engaged
    ws = "" if washer_span is None else " washer=%.1f..%.1f" % tuple(sorted(washer_span))
    detail = "tip=%.1f thread=%.1f..%.1f nut=%.1f..%.1f engaged=%.2f gap=%.2f%s" % (
        bolt_tip, t0, t1, n0, n1, overlap, gap, ws)
    return check(name, ok, detail, value=round(overlap, 3), expected=">= %.1f & gap 0" % min_engaged)


def fit_clearance(name, hole_d, shaft_d, min_clear=0.0):
    """Simple diametral clearance check (hole - shaft >= min_clear)."""
    c = hole_d - shaft_d
    return check(name, c >= min_clear - TOL, "hole Ø%g shaft Ø%g clearance=%+.2f mm" % (hole_d, shaft_d, c), value=round(c, 3))


def stack_clearance(name, parts, available, min_clear=0.0):
    """parts: list of (label, length). Sum of stack vs available length."""
    total = sum(v for _, v in parts)
    slack = available - total
    detail = " + ".join("%s %.2f" % (k, v) for k, v in parts) + " = %.2f vs available %.2f (slack %+.2f)" % (total, available, slack)
    return check(name, slack >= min_clear - TOL, detail, value=round(slack, 3))


def range_check(name, actual, expected, tol=0.05):
    """actual/expected: ((min,max), (min,max)) loops of any dimension."""
    ok = True
    ds = []
    for a, e in zip(actual, expected):
        if isinstance(a, (tuple, list)):
            ok2 = abs(a[0] - e[0]) <= tol and abs(a[1] - e[1]) <= tol
            d = "%.2f..%.2f (exp %.2f..%.2f)" % (a[0], a[1], e[0], e[1])
        else:
            ok2 = abs(a - e) <= tol
            d = "%.2f (exp %.2f)" % (a, e)
        ok = ok and ok2
        ds.append(d)
    return check(name, ok, " | ".join(ds))


def volume_check(name, actual_mm3, expected_mm3, rel_tol=0.01):
    err = abs(actual_mm3 - expected_mm3) / max(abs(expected_mm3), 1e-9)
    return check(name, err <= rel_tol, "actual %.1f vs analytic %.1f mm3 (err %.2f%%)" % (actual_mm3, expected_mm3, err * 100),
                 value=round(actual_mm3, 1), expected=round(expected_mm3, 1))


# --------------------------------------------------------------------------- analytic volumes
def vol_cylinder(d, h):
    return math.pi * (d / 2.0) ** 2 * h


def vol_tube(od, id_, h):
    return math.pi / 4.0 * (od ** 2 - id_ ** 2) * h


def vol_torus(mean_r, tube_r):
    return 2.0 * math.pi ** 2 * mean_r * tube_r ** 2


def cap_height(base_r, sphere_r):
    return sphere_r - math.sqrt(sphere_r ** 2 - base_r ** 2)


def vol_spherical_cap(base_r, sphere_r):
    h = cap_height(base_r, sphere_r)
    return math.pi * h ** 2 * (3.0 * sphere_r - h) / 3.0


def vol_hex_prism(af, h):
    """Regular hexagon across flats af, extruded h (no chamfer)."""
    return (math.sqrt(3.0) / 2.0) * af ** 2 * h


def vol_hex_nut_approx(af, h, bore, chamfer=1.2):
    """Hex nut volume estimate: hex prism - bore - two 45 deg perimeter chamfers.
    Chamfer wedge ~ d^2 * perimeter (both ends)."""
    base = vol_hex_prism(af, h) - vol_cylinder(bore, h)
    if not chamfer:
        return base
    per = 2.0 * math.sqrt(3.0) * af
    return base - (chamfer ** 2) * per


def vol_washer(od, id_, t):
    return vol_tube(od, id_, t)


# --------------------------------------------------------------------------- H12 reference checks
def h12_checks():
    """Design-intent checks for the H12 shackle (uses the final nominal layout)."""
    cs = []
    # 1) Body R9 fillet: original un-split edge spans the 18-wide slot -> would bridge
    cs.append(check("body_R9_single_edge_bridges_slot",
                    fillet_bridges_opening((-25, 25), (-9, 9), -80, (-110, -80)),
                    "cut slot FIRST, then fillet (split edges) - rule detects the bridge"))
    cs.append(check("body_R9_split_edges_ok",
                    not (fillet_bridges_opening((-25, -9), (-9, 9), -80, (-110, -80)) or
                         fillet_bridges_opening((9, 25), (-9, 9), -80, (-110, -80))),
                    "edges X -25..-9 and 9..25 do not straddle the opening"))
    # 2) Axle bolt stack: body stack 52 (-26..26); bolt head bearing -26, under-head 52 -> tip +26
    tip_axle = -26 + 52.0
    cs.append(bolt_engagement("axle_bolt_M12_engagement", tip_axle, -26 + 43.0, (28.5, 39.3), washer_span=(26.0, 28.5)))
    cs.append(stack_clearance("axle_stack_vs_underhead52", [("body A 12", 12.0), ("wheel hub 28", 28.0), ("body B 12", 12.0),
                                                            ("washer 2.5", 2.5), ("nut 10.8", 10.8)], available=52.0, min_clear=1.5))
    # 3) Securing bolt stack: foot stack 48; washer 1.6 + under-head 56; nut M8 24..30.5
    tip_sec = -25.6 + 56.0
    cs.append(bolt_engagement("sec_bolt_M8_engagement", tip_sec, -25.6 + 44.0, (24.0, 30.5), washer_span=(-25.6, -24.0)))
    cs.append(stack_clearance("sec_bolt_underhead_vs_stack", [("foot stack 48", 48.0), ("washer 1.6", 1.6),
                                                               ("nut 6.5", 6.5)], available=56.0, min_clear=-0.25))
    # 4) Simple fits
    cs.append(fit_clearance("wheel_bore_vs_axle_shank", 16.0, 16.0))
    cs.append(fit_clearance("body_axle_hole_vs_axle_shank", 16.0, 16.0))
    cs.append(fit_clearance("M12_nut_bore_vs_thread_d12", 12.2, 12.0))
    cs.append(fit_clearance("M8_nut_bore_vs_thread_d8", 8.2, 8.0))
    cs.append(fit_clearance("M8_washer_id_vs_thread_d8", 8.4, 8.0))
    cs.append(fit_clearance("M12_washer_id_vs_thread_d12", 13.0, 12.0))
    # 5) Analytic volume spot checks (vs Inventor measured volumes from build_h12_parts.log)
    cs.append(volume_check("torus_D74_D44_vol", vol_torus(29.5, 7.5), 32735.0, rel_tol=0.01))
    cs.append(volume_check("dome_R30_base25_vol", vol_spherical_cap(12.5, 30.0), 681.0, rel_tol=0.01))
    cs.append(volume_check("M12_washer_vol", vol_washer(24.0, 13.0, 2.5), 799.1, rel_tol=0.005))
    cs.append(volume_check("M8_washer_vol", vol_washer(16.0, 8.4, 1.6), 233.0, rel_tol=0.005))
    cs.append(volume_check("M12_nut_vol_approx", vol_hex_nut_approx(18.0, 10.8, 12.2, 1.2), 1682.1, rel_tol=0.012))
    cs.append(volume_check("M8_nut_vol_approx", vol_hex_nut_approx(13.0, 6.5, 8.2, 1.0), 565.3, rel_tol=0.012))
    return cs


if __name__ == "__main__":
    ok = run_checks(h12_checks(), "H12 PREFLIGHT (design intent)")
    raise SystemExit(0 if ok else 1)
