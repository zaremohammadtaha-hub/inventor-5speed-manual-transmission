# -*- coding: utf-8 -*-
"""Phases B/C/D of the main assembly builder.  Called from tmt_main_build.py via BC.run(app, phase, G)."""
import os, sys, math, time, json, traceback

ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
HERE = os.path.join(ROOT, "14_Automation", "Build_Scripts")
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def run(app, phase, G):
    import win32com.client, win32com.client.gencache
    from inv_helpers import cast, mm
    import tmt_inv as T
    import tmt_params as P
    T.init(app)
    C = T.C
    ASM_PATH = G["ASM_PATH"]
    A_CS = P.A_CS
    IDY, IDZ = P.IDLER_Y, P.IDLER_Z
    app.SilentOperation = True

    def log(*a):
        s = " ".join(str(x) for x in a)
        print(s)
        try:
            with open(os.path.join(ROOT, "work", "logs", "main_%s.log" % phase), "a", encoding="utf-8") as f:
                f.write(s + "\n")
        except Exception:
            pass

    # close other docs, open main assembly
    T.close_all(app)
    asm = cast(app.Documents.Open(ASM_PATH, True), "AssemblyDocument")
    ac = asm.ComponentDefinition
    OCC = G["occ_map"](ac)
    CON = G["con_map"](ac)
    NEW = []

    def snapshot():
        d = {}
        for nm, o in OCC.items():
            try:
                tr = o.Transformation; org, x, y, z = tr.GetCoordinateSystem()
                d[nm] = dict(origin=[org.X * 10, org.Y * 10, org.Z * 10],
                             lx=[x.X, x.Y, x.Z], ly=[y.X, y.Y, y.Z], lz=[z.X, z.Y, z.Z])
            except Exception:
                pass
        return d

    def deviation(ref, tol_o=0.05, tol_b=0.002):
        cur = snapshot(); bad = []
        for nm, r in ref.items():
            c = cur.get(nm)
            if c is None:
                bad.append((nm, "missing")); continue
            do = max(abs(c["origin"][k] - r["origin"][k]) for k in range(3))
            db = max(max(abs(c[k][i] - r[k][i]) for i in range(3)) for k in ("lx", "ly", "lz"))
            if do > tol_o or db > tol_b:
                bad.append((nm, round(do, 3), round(db, 5)))
        return bad

    REF_PATH = os.path.join(ROOT, "work", "assembly_nominal.json")
    if phase == "B":
        with open(REF_PATH, "w", encoding="utf-8") as f:
            json.dump(snapshot(), f, indent=1)
        log("nominal snapshot saved", len(OCC))
    REF = json.load(open(REF_PATH, encoding="utf-8"))

    def pdef(occ):
        return cast(occ.Definition, "PartComponentDefinition")

    def wp(occ, idx):
        return occ.CreateGeometryProxy(pdef(occ).WorkPlanes.Item(idx))

    def wax(occ, idx):
        return occ.CreateGeometryProxy(pdef(occ).WorkAxes.Item(idx))

    def mk(kind, e1, e2, val, name):
        if name in CON:
            return CON[name]
        if kind == "flush":
            c = ac.Constraints.AddFlushConstraint(e1, e2, mm(val))
        elif kind == "mate":
            c = ac.Constraints.AddMateConstraint(e1, e2, mm(val))
        elif kind == "rotrot":
            c = ac.Constraints.AddRotateRotateConstraint(e1, e2, float(val[0]), bool(val[1]))
        elif kind == "angle":
            c = ac.Constraints.AddAngleConstraint(e1, e2, val, 78593)
        else:
            raise ValueError(kind)
        try:
            c.Name = name
        except Exception as e:
            log("name warn", name, str(e)[:60])
        NEW.append((name, c))
        return c

    def update_check(tag="", ref=None):
        asm.Update()
        bad = []
        for name, c in NEW:
            try:
                h = int(c.HealthStatus)
            except Exception:
                h = -1
            if h != 11778:
                bad.append((name, h))
        if bad:
            log("  !! unhealthy after %s:" % tag, bad)
        if ref is not None:
            dev = deviation(ref)
            if dev:
                log("  !! moved after %s:" % tag, dev[:6])
        return bad

    def lock_identity(nm, origin=(0, 0, 0)):
        o = OCC[nm]; ox, oy, oz = origin
        mk("flush", wp(o, 1), ac.WorkPlanes.Item(1), -ox, "LOCK_%s_X" % nm)
        mk("flush", wp(o, 2), ac.WorkPlanes.Item(2), -oy, "LOCK_%s_Y" % nm)
        mk("flush", wp(o, 3), ac.WorkPlanes.Item(3), -oz, "LOCK_%s_Z" % nm)

    def lock_custom(nm, origin, amap):
        """amap: list of (global_axis_index 1..3, local_plane_idx, sign, F_mm). sign + -> flush offset -F; sign - -> mate tried."""
        o = OCC[nm]
        for gidx, lidx, sign, F in amap:
            base = "LOCK_%s_%s" % (nm, "XYZ"[gidx - 1])
            if base in CON:
                continue
            if sign > 0:
                mk("flush", wp(o, lidx), ac.WorkPlanes.Item(gidx), -F, base)
            else:
                # mate between opposite-normal planes; try offsets F and -F, keep the one that does not move the part
                ref1 = snapshot()
                kept = False
                for cand in (F, -F, 0.0):
                    try:
                        c = ac.Constraints.AddMateConstraint(wp(o, lidx), ac.WorkPlanes.Item(gidx), mm(cand))
                        c.Name = base + "_try"
                        asm.Update()
                        cur = snapshot()[nm]
                        do = max(abs(cur["origin"][k] - origin[k]) for k in range(3))
                        if int(c.HealthStatus) == 11778 and do < 0.05:
                            c.Name = base
                            NEW.append((base, c))
                            kept = True
                            break
                        c.Delete(); asm.Update(); OCC[nm].Transformation = G["mat_from_snapshot"](REF[nm]) if "mat_from_snapshot" in G else OCC[nm].Transformation
                    except Exception as e:
                        log("  mate try err", base, str(e)[:80])
                        try:
                            c.Delete()
                        except Exception:
                            pass
                if not kept:
                    log("  !! could not lock (mate) ", base)

    def add_fixed_axis(name, pt_mm, dir_vec=(1.0, 0.0, 0.0)):
        # check existing assembly work axes by name
        for i in range(1, ac.WorkAxes.Count + 1):
            try:
                wa = ac.WorkAxes.Item(i)
                if wa.Name == name:
                    return wa
            except Exception:
                pass
        tg = app.TransientGeometry
        wa = ac.WorkAxes.AddFixed(tg.CreatePoint(mm(pt_mm[0]), mm(pt_mm[1]), mm(pt_mm[2])),
                                  tg.CreateUnitVector(*dir_vec))
        try:
            wa.Name = name
        except Exception:
            pass
        try:
            wa.Grounded = True
        except Exception:
            pass
        return wa

    def axis_mate(nm, axis_entity, tag="AX"):
        return mk("mate", wax(OCC[nm], 3), axis_entity, 0.0, "%s_%s" % (tag, nm))

    def axial_flush(nm, offset_mm, tag="POS", expression=None):
        c = mk("flush", wp(OCC[nm], 3), ac.WorkPlanes.Item(1), offset_mm, "%s_%s" % (tag, nm))
        return c

    try:
        AX_MAIN = ac.WorkAxes.Item(1)
        AX_CS = add_fixed_axis("Axis_Countershaft", (0.0, -A_CS, 0.0))
        AX_IDLER = add_fixed_axis("Axis_ReverseIdler", (0.0, IDY, IDZ))
        if phase == "B":
            # ---- stationary identity parts locked to assembly origin / lower casing
            stat = ["UPPER_COVER", "HOUSING_GASKET", "FRONT_RETAINER", "REAR_COVER", "INSPECTION_COVER",
                    "LEVER_HOUSING", "GATE_PLATE", "SHIFT_LEVER", "SELECTOR_FINGER", "PLUG_DRAIN", "BREATHER"]
            origins = {"PLUG_DRAIN": (470.0, 60.0, -122.0), "BREATHER": (60.0, 60.0, 128.0)}
            for nm in stat:
                if nm not in OCC:
                    continue
                before = len(NEW)
                lock_identity(nm, origins.get(nm, (0, 0, 0)))
                if len(NEW) > before:
                    update_check(nm)
            # custom-oriented stationary parts
            for nm, origin, amap in [
                ("LOCKOUT_PLUNGER", (260.0, -80.5, 245.5), [(1, 1, +1, 260.0), (3, 2, -1, 245.5), (2, 3, -1, -80.5)]),  # Rev A.4; note: main IAM updated in place
                ("PLUG_LEVEL", (546.0, 78.0, -45.0), [(3, 1, +1, -45.0), (2, 2, +1, 78.0), (1, 3, -1, 546.0)]),
                ("PLUG_FILL", (150.0, 70.0, 141.0), [(1, 1, +1, 150.0), (2, 2, -1, 70.0), (3, 3, -1, 141.0)]),
            ]:
                before = len(NEW)
                lock_custom(nm, origin, amap)
                if len(NEW) > before:
                    update_check(nm)
            log("stationary locks done; constraints", ac.Constraints.Count)

            # ---- shafts
            for nm, axis in (("INPUT_SHAFT", AX_MAIN), ("COUNTERSHAFT", AX_CS), ("OUTPUT_SHAFT", AX_MAIN)):
                axis_mate(nm, axis)
                axial_flush(nm, 0.0)
                update_check(nm)
            # ---- free gears + reverse gear + flange
            for nm in ("GEAR_1", "GEAR_2", "GEAR_3", "GEAR_5", "REV_OUT_GEAR"):
                axis_mate(nm, AX_MAIN)
                axial_flush(nm, 0.0)
                update_check(nm)
            axis_mate("OUTPUT_FLANGE", AX_MAIN)
            axial_flush("OUTPUT_FLANGE", -563.0)
            update_check("OUTPUT_FLANGE")
            # ---- bearings, seals, needle cages
            brgs = [("BRG_IN_7207", AX_MAIN, -8.5), ("BRG_CS_F", AX_CS, -9.125), ("BRG_CS_R", AX_CS, 495.875),
                    ("BRG_OUT_30208", AX_MAIN, 495.125), ("SEAL_IN", AX_MAIN, -23.5), ("SEAL_OUT", AX_MAIN, 517.0),
                    ("NEEDLE_PILOT", AX_MAIN, 71.5), ("NEEDLE_3", AX_MAIN, 143.0), ("NEEDLE_2", AX_MAIN, 205.0),
                    ("NEEDLE_1", AX_MAIN, 297.5), ("NEEDLE_5", AX_MAIN, 385.0), ("NEEDLE_IDLER", AX_IDLER, 491.0)]
            for nm, axis, x0 in brgs:
                axis_mate(nm, axis, tag="BRGAX")
                axial_flush(nm, -x0, tag="BRGPOS")
            update_check("bearings")
            # ---- reverse pin, washers, idler
            axis_mate("REV_PIN", AX_IDLER); axial_flush("REV_PIN", 0.0)
            axis_mate("REV_WASHER_F", AX_IDLER); axial_flush("REV_WASHER_F", -522.3)  # Rev A.2
            axis_mate("REV_WASHER_R", AX_IDLER); axial_flush("REV_WASHER_R", -524.0)
            axis_mate("REV_IDLER", AX_IDLER); axial_flush("REV_IDLER", 0.0)
            update_check("reverse parts")
            # ---- rails: 2 flush constrain Y/Z + rotation, 1 flush sets X position
            for nm in ("RAIL_1_2", "RAIL_3_4", "RAIL_5", "RAIL_R"):
                mk("flush", wp(OCC[nm], 2), ac.WorkPlanes.Item(2), 0.0, "RAILGUIDE_%s_Y" % nm)
                mk("flush", wp(OCC[nm], 3), ac.WorkPlanes.Item(3), 0.0, "RAILGUIDE_%s_Z" % nm)
                mk("flush", wp(OCC[nm], 1), ac.WorkPlanes.Item(1), 0.0, "RAILPOS_%s" % nm)
                update_check(nm)
            # forks rigidly follow rails
            for fork, rail in (("FORK_1_2", "RAIL_1_2"), ("FORK_3_4", "RAIL_3_4"), ("FORK_5", "RAIL_5"), ("FORK_R", "RAIL_R")):
                for k in (1, 2, 3):
                    mk("flush", wp(OCC[fork], k), wp(OCC[rail], k), 0.0, "FORKTIE_%s_%s" % (fork, "XYZ"[k - 1]))
                update_check(fork)
            log("PHASE_B_DONE constraints", ac.Constraints.Count)
            dev = deviation(REF)
            log("deviation after B:", dev[:10])
            asm.Update2(True); asm.Save()
        elif phase == "C":
            # ---- synchronizer hubs rotate with output shaft
            for hub, lockname in (("HUB_34", "HUB_34"), ("HUB_12", "HUB_12"), ("HUB_5", "HUB_5")):
                axis_mate(hub, AX_MAIN, tag="HUBAX")
                # axial position: hub occurrence origin is at (station,0,0); its local XY plane proxy (local z=0) maps to global X=station
                st = {"HUB_34": 110.0, "HUB_12": 260.0, "HUB_5": 353.0}[hub]
                # constraint between hub XY plane proxy and asm YZ with offset 0 keeps origin at its placed station
                mk("flush", wp(OCC[hub], 3), ac.WorkPlanes.Item(1), 0.0, "HUBPOS_%s" % hub)
                mk("rotrot", wax(OCC[hub], 3), wax(OCC["OUTPUT_SHAFT"], 3), (1.0, True), "HUBROT_%s" % hub)
                update_check(hub)
            # ---- sleeves: axial position parameter-driven, rotate with hub
            for sl, hub, st in (("SLEEVE_34", "HUB_34", 110.0), ("SLEEVE_12", "HUB_12", 260.0), ("SLEEVE_5", "HUB_5", 353.0)):
                axis_mate(sl, AX_MAIN, tag="SLAX")
                c = mk("flush", wp(OCC[sl], 3), ac.WorkPlanes.Item(1), 0.0, "SLPOS_%s" % sl)
                mk("rotrot", wax(OCC[sl], 3), wax(OCC[hub], 3), (1.0, True), "SLROT_%s" % sl)
                update_check(sl)
            # ---- blocking rings: rotate with their hub
            rings = [("RING_34F", "HUB_34"), ("RING_34R", "HUB_34"), ("RING_12F", "HUB_12"), ("RING_12R", "HUB_12"), ("RING_5F", "HUB_5"), ("RING_5R", "HUB_5")]
            for rg, hub in rings:
                axis_mate(rg, AX_MAIN, tag="RGAX")
                mk("flush", wp(OCC[rg], 3), ac.WorkPlanes.Item(1), 0.0, "RGPOS_%s" % rg)
                mk("rotrot", wax(OCC[rg], 3), wax(OCC[hub], 3), (1.0, True), "RGROT_%s" % rg)
            # output flange + reverse output gear rotate with output shaft
            mk("rotrot", wax(OCC["OUTPUT_FLANGE"], 3), wax(OCC["OUTPUT_SHAFT"], 3), (1.0, True), "FLANGE_ROT")
            mk("rotrot", wax(OCC["REV_OUT_GEAR"], 3), wax(OCC["OUTPUT_SHAFT"], 3), (1.0, True), "REVOUT_ROT")
            update_check("rings/flange")
            log("PHASE_C_DONE constraints", ac.Constraints.Count)
            dev = deviation(REF)
            log("deviation after C:", dev[:10])
            asm.Update2(True); asm.Save()
        elif phase == "D":
            # ---- fix-ups from phase C: hub/ring axial offsets must be -station
            fix_offsets = {"HUBPOS_HUB_34": -110.0, "HUBPOS_HUB_12": -260.0, "HUBPOS_HUB_5": -353.0,
                           "RGPOS_RING_34F": -96.5, "RGPOS_RING_34R": -123.5, "RGPOS_RING_12F": -246.5,
                           "RGPOS_RING_12R": -273.5, "RGPOS_RING_5F": -339.5, "RGPOS_RING_5R": -366.5}
            for cn, off in fix_offsets.items():
                if cn in CON:
                    try:
                        CON[cn].Offset.Expression = "%g mm" % off
                    except Exception as e:
                        log("  offset fix fail", cn, str(e)[:70])
            # ---- fix PLUG_FILL: delete mis-locking constraints, place upright (identity) at (150,70,128), lock with 3 flushes
            try:
                for cname in ("LOCK_PLUG_FILL_X", "LOCK_PLUG_FILL_Y", "LOCK_PLUG_FILL_Z", "LOCK_PLUG_FILL_Y_try", "LOCK_PLUG_FILL_Z_try"):
                    for i in range(ac.Constraints.Count, 0, -1):
                        try:
                            c = ac.Constraints.Item(i)
                            if c.Name == cname:
                                c.Delete()
                        except Exception:
                            pass
                OCC["PLUG_FILL"].Transformation = G["mat_I"]((150.0, 70.0, 128.0))
                asm.Update()
                for gidx, (cn, off) in zip((1, 2, 3), (("LOCK_PLUG_FILL_X", -150.0), ("LOCK_PLUG_FILL_Y", -70.0), ("LOCK_PLUG_FILL_Z", -128.0))):
                    ex = any(x for x in [CON.get(cn)])
                    if cn not in G["con_map"](ac):
                        c = ac.Constraints.AddFlushConstraint(wp(OCC["PLUG_FILL"], gidx), ac.WorkPlanes.Item(gidx), mm(off))
                        c.Name = cn
                asm.Update()
                log("  PLUG_FILL fixed; origin", [round(v * 10, 2) for v in (OCC["PLUG_FILL"].Transformation.Translation.X, OCC["PLUG_FILL"].Transformation.Translation.Y, OCC["PLUG_FILL"].Transformation.Translation.Z)])
            except Exception as e:
                log("  PLUG_FILL fix fail", str(e)[:120])
            asm.Update()
            dev0 = deviation(REF)
            log("  deviation after C fix:", dev0[:12])
            # ---- user parameters
            up = ac.Parameters.UserParameters
            for nm, ex, unit in [("Input_Drive_Angle", "0 deg", "deg"), ("S12_Travel", "0 mm", "mm"),
                                 ("S34_Travel", "0 mm", "mm"), ("S5_Travel", "0 mm", "mm"), ("X_Idler", "0 mm", "mm"),
                                 ("Rail_12_Pos", "0 mm", "mm"), ("Rail_34_Pos", "0 mm", "mm"),
                                 ("Rail_5_Pos", "0 mm", "mm"), ("Rail_R_Pos", "0 mm", "mm"),
                                 ("Input_Torque", "350 N m", "N m"), ("Design_Torque", "525 N m", "N m"),
                                 ("Input_Speed", "6500 rpm", "rpm"), ("Gear_Module_Normal", "3.5 mm", "mm"),
                                 ("Gear_Module_Transverse", "3.7246 mm", "mm"), ("Gear_Helix_Angle", "20 deg", "deg"),
                                 ("Gear_Pressure_Angle", "20 deg", "deg"), ("Gear_Face_Width", "45 mm", "mm"),
                                 ("Main_Center_Distance", "126.637 mm", "mm"), ("First_Gear_Ratio", "3.6154 ul", "ul"),
                                 ("Second_Gear_Ratio", "2.0462 ul", "ul"), ("Third_Gear_Ratio", "1.3534 ul", "ul"),
                                 ("Fourth_Gear_Ratio", "1.0000 ul", "ul"), ("Fifth_Gear_Ratio", "0.8256 ul", "ul"),
                                 ("Reverse_Gear_Ratio", "-3.6346 ul", "ul"), ("Input_Shaft_Diameter", "35 mm", "mm"),
                                 ("Countershaft_Diameter", "50 mm", "mm"), ("Output_Shaft_Diameter", "40 mm", "mm"),
                                 ("Housing_Wall_Thickness", "7 mm", "mm"), ("Bearing_Clearance", "0.3 mm", "mm")]:
                try:
                    p = up.Item(nm); p.Expression = ex
                except Exception:
                    try:
                        up.AddByExpression(nm, ex, unit)
                    except Exception as e:
                        log("  param warn", nm, str(e)[:60])
            # helper: tie a flush constraint offset parameter to an expression
            def bind_offset(c, expr, tag):
                try:
                    c.Offset.Expression = expr
                    asm.Update()
                except Exception as e:
                    log("  bind offset fail", tag, str(e)[:90])
            # axial position drivers
            for cn, expr in (("SLPOS_SLEEVE_34", "-(110 mm + S34_Travel)"), ("SLPOS_SLEEVE_12", "-(260 mm + S12_Travel)"),
                             ("SLPOS_SLEEVE_5", "-(353 mm + S5_Travel)"), ("RAILPOS_RAIL_1_2", "-Rail_12_Pos"),
                             ("RAILPOS_RAIL_3_4", "-Rail_34_Pos"), ("RAILPOS_RAIL_5", "-Rail_5_Pos"),
                             ("RAILPOS_RAIL_R", "-Rail_R_Pos"), ("BRGPOS_NEEDLE_IDLER", "-(491 mm + X_Idler)"),
                             ("POS_REV_IDLER", "-X_Idler")):
                if cn in CON:
                    bind_offset(CON[cn], expr, cn)
                else:
                    log("  missing constraint for bind", cn)
            # ---- gear relationships: RotateRotate (ratio, forward_sign)
            # Ratio = w2/w1 where axes are both oriented along +X (same direction). External gears rotate opposite -> negative ratio.
            def rotrot(name, a, b, ratio, fwd):
                if name in CON:
                    return CON[name]
                c = mk("rotrot", wax(OCC[a], 3), wax(OCC[b], 3), (ratio, fwd), name)
                NEW.append((name, c))
                return c
            # input 26 -> CS 42: opposite direction; w_cs / w_in = -26/42
            rotrot("GEAR_IN_CS", "INPUT_SHAFT", "COUNTERSHAFT", -26.0 / 42.0, True)
            # CS -> output free gears (external, opposite): w_out/w_cs = -z_cs/z_out
            rotrot("GEAR_1_MESH", "COUNTERSHAFT", "GEAR_1", -21.0 / 47.0, True)
            rotrot("GEAR_2_MESH", "COUNTERSHAFT", "GEAR_2", -30.0 / 38.0, True)
            rotrot("GEAR_3_MESH", "COUNTERSHAFT", "GEAR_3", -37.0 / 31.0, True)
            rotrot("GEAR_5_MESH", "COUNTERSHAFT", "GEAR_5", -45.0 / 23.0, True)
            # reverse chain: CS z20 -> idler z18 -> output gear z45
            rotrot("GEAR_REV_CS_IDLER", "COUNTERSHAFT", "REV_IDLER", -20.0 / 18.0, True)
            rotrot("GEAR_REV_IDLER_OUT", "REV_IDLER", "REV_OUT_GEAR", -18.0 / 45.0, True)
            update_check("gear meshes")
            log("  mesh constraints added; checking motion of free gears...")
            # ---- test: drive input with temporary angle constraint and see if CS rotates
            # Angle drive: input shaft local XZ workplane proxy (normal global -Y) vs assembly XZ plane (normal +Y)
            drive = None
            if "DRIVE_INPUT_ANGLE" in CON:
                drive = CON["DRIVE_INPUT_ANGLE"]
            else:
                e_wp = wp(OCC["INPUT_SHAFT"], 1)      # input local YZ plane; its normal rotates with shaft about global X (at nominal = +Z at 90 deg)
                e_asm = ac.WorkPlanes.Item(3)          # assembly XY plane (normal +Z)
                base_cands = [(90.0, 78593), (270.0, 78593), (-90.0, 78593), (450.0, 78593), (0.0, 78593), (180.0, 78593),
                              (90.0, 78594), (270.0, 78594), (-90.0, 78594)]
                grid_cands = [(float(d), s) for s in (78593, 78594) for d in range(0, 360, 5)]
                for cand_deg, sol in base_cands + grid_cands:
                    try:
                        c = ac.Constraints.AddAngleConstraint(e_wp, e_asm, math.radians(cand_deg), sol)
                        asm.Update()
                        dev = [d for d in deviation(REF) if d[0] != "PLUG_FILL"]
                        if int(c.HealthStatus) == 11778 and not dev:
                            c.Name = "DRIVE_INPUT_ANGLE"
                            drive = c; deg = cand_deg
                            log("  drive angle accepted deg=%.1f sol=%s" % (cand_deg, sol))
                            break
                        try:
                            log("    cand %.0f sol %s health %s dev %s" % (cand_deg, sol, int(c.HealthStatus), dev[:2]))
                        except Exception:
                            pass
                        c.Delete(); asm.Update()
                    except Exception as e:
                        try:
                            c.Delete()
                        except Exception:
                            pass
                        asm.Update()
            if drive is None:
                log("  !! DRIVE ANGLE NOT ACCEPTED")
            else:
                log("  drive angle parameter:", drive.Angle.Name, drive.Angle.Expression, drive.Angle.Value)
                ADEG = deg
                try:
                    drive.Angle.Expression = "Input_Drive_Angle"
                    asm.Update()
                    # determine unit from constraint expression, then set user parameter to the accepted angle
                    ex_now = str(drive.Angle.Expression).lower()
                    unit = "rad" if "rad" in ex_now else "deg"
                    val = ("%g %s" % (ADEG, unit)) if unit == "deg" else ("%g rad" % math.radians(ADEG))
                    up.Item("Input_Drive_Angle").Expression = val
                    asm.Update()
                    log("  bound drive angle to Input_Drive_Angle; expr", drive.Angle.Expression, "value", drive.Angle.Value, "user", up.Item("Input_Drive_Angle").Expression, up.Item("Input_Drive_Angle").Value, "unit", unit, "accepted", ADEG)
                except Exception as e:
                    log("  drive bind fail", str(e)[:140])
            # save drive info
            try:
                json.dump({"accepted_deg": deg if drive is not None else None, "name": drive.Angle.Name if drive is not None else None,
                           "expression": drive.Angle.Expression if drive is not None else None,
                           "value": drive.Angle.Value if drive is not None else None},
                          open(os.path.join(ROOT, "work", "drive_angle.json"), "w"), indent=1)
            except Exception as e:
                log("  drive json fail", str(e)[:80])
            dev = deviation(REF)
            log("  deviation after drive:", dev[:10])
            # lock constraints (suppressed initially)
            # 1st: GEAR_1 <-> OUTPUT_SHAFT, 2nd: GEAR_2, 3rd GEAR_3, 4th INPUT_SHAFT <-> OUTPUT_SHAFT, 5th GEAR_5
            for nm, a, b in (("LOCK_1", "GEAR_1", "OUTPUT_SHAFT"), ("LOCK_2", "GEAR_2", "OUTPUT_SHAFT"),
                             ("LOCK_3", "GEAR_3", "OUTPUT_SHAFT"), ("LOCK_4", "INPUT_SHAFT", "OUTPUT_SHAFT"),
                             ("LOCK_5", "GEAR_5", "OUTPUT_SHAFT")):
                rotrot(nm, a, b, 1.0, True)
            # temporarily test one lock: LOCK_1 active
            update_check("locks")
            for ln in ("LOCK_1", "LOCK_2", "LOCK_3", "LOCK_4", "LOCK_5"):
                if ln in CON:
                    try:
                        CON[ln].Suppressed = True
                    except Exception as e:
                        log("  suppress warn", ln, str(e)[:80])
            for rn in ("GEAR_REV_CS_IDLER", "GEAR_REV_IDLER_OUT"):
                if rn in CON:
                    try:
                        CON[rn].Suppressed = True
                    except Exception as e:
                        log("  suppress warn", rn, str(e)[:80])
            # initial state: Neutral, idler out of mesh (X_Idler = 0), sleeves 0, rails 0
            asm.Update2(True); asm.Save()
            log("PHASE_D_DONE constraints", ac.Constraints.Count, "suppressed test done")
            dev = deviation(REF)
            log("deviation after D:", dev[:10])
            asm.Update2(True); asm.Save()
        else:
            log("unknown phase", phase)
    except Exception:
        traceback.print_exc()
        try:
            asm.Update2(True); asm.Save()
        except Exception:
            pass
    finally:
        try:
            asm.Close(False)
        except Exception:
            pass
