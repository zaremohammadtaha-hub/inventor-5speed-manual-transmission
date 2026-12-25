# -*- coding: utf-8 -*-
"""S5M 5-Speed Manual Transmission - single source of truth for design parameters.

Units: mm, degrees unless noted.  Assembly frame:
  X = longitudinal shaft axis (front = negative, rear = positive)
  Y = lateral (main axis Y=0, countershaft at Y = -A_CS)
  Z = vertical (main axis Z=0, oil sump below)
Part frame for rotational parts: local +Z = shaft axis (maps to global +X in assembly);
  local z = global X station.  Local x -> global +Z, local y -> global -Y.
"""
import math, os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROJECT_NAME = "5Speed_Manual_Transmission"
PROJECT_CODE = "S5M"

# ------------------------------------------------------------------ inputs
INPUT_TORQUE_NM = 350.0
SERVICE_FACTOR = 1.5
DESIGN_TORQUE_NM = INPUT_TORQUE_NM * SERVICE_FACTOR   # 525 N.m
INPUT_SPEED_RPM = 6500.0

# ------------------------------------------------------------------ forward gears (helical)
MN = 3.5                      # normal module mm
ALPHA_N_DEG = 20.0
BETA_DEG = 20.0
X_PROFILE_SHIFT = 0.0
BACKLASH_NORMAL = 0.10        # total normal backlash mm (half removed from each tooth)
ADDENDUM_COEF = 1.0
DEDENDUM_COEF = 1.25
ROOT_FILLET_COEF = 0.38

BETA = math.radians(BETA_DEG)
ALPHA_N = math.radians(ALPHA_N_DEG)
MT = MN / math.cos(BETA)
ALPHA_T = math.atan(math.tan(ALPHA_N) / math.cos(BETA))
BACKLASH_TRANSVERSE = BACKLASH_NORMAL / math.cos(BETA)
A_CS = MT * (26 + 42) / 2.0   # 126.637 mm

# reverse gear subsystem (spur, independent geometry, separate plane)
REV_M = 3.5
REV_ALPHA_DEG = 25.0
REV_BETA_DEG = 0.0
REV_B = 40.0
REV_Z_CS = 20
REV_Z_OUT = 45
REV_Z_IDLER = 18
REV_STATION = 451.0
REV_A1 = REV_M * (REV_Z_CS + REV_Z_IDLER) / 2.0   # 66.5 mm (CS-idler)
REV_A2 = REV_M * (REV_Z_OUT + REV_Z_IDLER) / 2.0  # 110.25 mm (output-idler)
# idler centre relative to CS axis: along +Y toward main axis by RX, plus +Z by RY
REV_RX = (A_CS ** 2 + REV_A1 ** 2 - REV_A2 ** 2) / (2.0 * A_CS)
REV_RY = math.sqrt(REV_A1 ** 2 - REV_RX ** 2)
IDLER_Y = -A_CS + REV_RX       # -93.85 mm (approx)
IDLER_Z = REV_RY               # +57.855 mm
REV_IDLER_NEUTRAL_SHIFT = 49.0  # idler axial shift from engaged plane (+X, rearward) in neutral
REV_IDLER_TRAVEL = REV_IDLER_NEUTRAL_SHIFT

# ------------------------------------------------------------------ axial stations (global X, mm)
ST_INPUT_BEARING_FRONT = 0.0
ST_OUTPUT_BEARING_REAR = 505.0
ST_CS_BEARING_FRONT = 0.0
ST_CS_BEARING_REAR = 505.0

ST_INPUT_GEAR = 45.0        # input z=26 / CS z=42, b=40 -> [25,65]
ST_HUB_3_4 = 110.0          # 3/4 synchronizer hub centre
ST_3RD = 153.0              # 3rd gear pair centre, b=36 -> teeth [135,171]
ST_2ND = 215.0              # 2nd gear pair centre, b=40 -> [195,235]
ST_HUB_1_2 = 260.0          # 1/2 synchronizer hub centre
ST_1ST = 307.5              # 1st gear pair centre, b=45 -> [285,330]
ST_HUB_5 = 353.0            # 5th synchronizer hub centre
ST_5TH = 395.0              # 5th gear pair centre, b=34 -> [378,412]
ST_REVERSE = 451.0          # reverse plane centre, b=40 -> [431,471]

# synchronizer / dog-clutch standard geometry
SYNC_HUB_HALF = 11.0        # hub axial half width
SYNC_BLOCK_GAP = 0.5        # hub face to blocking ring
SYNC_BLOCK_W = 4.0          # blocking ring width
SYNC_DOG_START = 16.0       # hub centre to start of dog ring
SYNC_DOG_LEN = 9.0          # dog ring axial length
SYNC_FACE_OFFSET = 25.0     # hub centre to adjacent gear tooth face
SYNC_SLEEVE_W = 32.0        # sleeve axial width
SYNC_TRAVEL = 8.8           # sleeve axial travel neutral->engaged realized in CAD Rev A.2 (design 9.5 = 0.5 free play + 9.0 dog engagement; 8.8 leaves 0.2 mm face clearance)
SYNC_DOG_TEETH = 24
SYNC_DOG_R_TIP = 40.0
SYNC_DOG_R_ROOT = 36.0
SYNC_DOG_SLOT_W = 5.5       # hub/dog ring slot width (parallel-sided, radial)
SYNC_LUG_W = 5.1            # sleeve internal lug width
SYNC_LUG_R_IN = 36.4        # sleeve lug inner radius
SYNC_SLEEVE_BORE_R = 40.4   # sleeve tube bore radius (sliding clearance on hub tips)
SYNC_SLEEVE_OD = 92.0
SYNC_GROOVE_OD = 84.0       # fork groove diameter on sleeve
SYNC_GROOVE_W = 8.0
SYNC_CONE_MEAN_D = 62.0     # friction cone mean diameter on gear dog collar
SYNC_CONE_ANGLE_DEG = 7.0

# free gears on output shaft
OUT_SHAFT_FREE_SEAT_D = 40.0
OUT_GEAR_BORE_D = 48.0      # needle bearing OD
NEEDLE_CAGE_W = 20.0

# dog ring axial span on gears (global X), incl. cone collar
# 3rd gear (rear side of 3/4 hub): dog ring [126,135], teeth [135,171], cone collar [121.5,125.5]
GEAR_3_DOG = (126.0, 135.0)
GEAR_2_DOG = (235.0, 244.0)   # 2nd gear dog ring on rear side facing 1/2 hub
GEAR_1_DOG = (276.0, 285.0)
GEAR_5_DOG = (369.0, 378.0)
INPUT_DOG = (85.0, 94.0)      # 4th direct dog ring on input shaft rear end
INPUT_SHAFT_REAR_END = 94.0
INPUT_BORE_D = 26.0           # pilot bore dia in input shaft rear end
INPUT_BORE_START = 66.0       # bore bottom
PILOT_NEEDLE_BEARING = ("K20x26x17", 20.0, 26.0, 17.0, 80.0)  # name, id, od, w, station

# ------------------------------------------------------------------ gear definitions
# hand: 'R' right, 'L' left, 'S' spur.  station = assembly X of tooth-face centre.
GEARS = {
    # name: (z, mn, alpha_n_deg, beta_deg, hand, b, x, station, part_file, part_no, desc)
    "input_26": dict(z=26, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="R", b=40.0,
                     x=X_PROFILE_SHIFT, station=ST_INPUT_GEAR, shaft="input",
                     part="S5M-101_Input_Shaft.ipt", partno="S5M-101", desc="Input shaft with integral z26 helical gear (RH)"),
    "cs_42": dict(z=42, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="L", b=40.0,
                  x=X_PROFILE_SHIFT, station=ST_INPUT_GEAR, shaft="countershaft",
                  part="S5M-102_Countershaft_Cluster.ipt", partno="S5M-102", desc="Countershaft gear cluster incl. z42 (LH)"),
    "cs_3": dict(z=37, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="L", b=36.0,
                 x=X_PROFILE_SHIFT, station=ST_3RD, shaft="countershaft"),
    "out_3": dict(z=31, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="R", b=36.0,
                  x=X_PROFILE_SHIFT, station=ST_3RD, shaft="output",
                  part="S5M-111_Gear_3rd_Output.ipt", partno="S5M-111", desc="3rd gear free on output shaft z31 (RH), 24-tooth dog ring"),
    "cs_2": dict(z=30, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="L", b=40.0,
                 x=X_PROFILE_SHIFT, station=ST_2ND, shaft="countershaft"),
    "out_2": dict(z=38, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="R", b=40.0,
                  x=X_PROFILE_SHIFT, station=ST_2ND, shaft="output",
                  part="S5M-112_Gear_2nd_Output.ipt", partno="S5M-112", desc="2nd gear free on output shaft z38 (RH), 24-tooth dog ring"),
    "cs_1": dict(z=21, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="L", b=45.0,
                 x=X_PROFILE_SHIFT, station=ST_1ST, shaft="countershaft"),
    "out_1": dict(z=47, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="R", b=45.0,
                  x=X_PROFILE_SHIFT, station=ST_1ST, shaft="output",
                  part="S5M-113_Gear_1st_Output.ipt", partno="S5M-113", desc="1st gear free on output shaft z47 (RH), 24-tooth dog ring"),
    "cs_5": dict(z=45, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="L", b=34.0,
                 x=X_PROFILE_SHIFT, station=ST_5TH, shaft="countershaft"),
    "out_5": dict(z=23, mn=MN, alpha_n_deg=ALPHA_N_DEG, beta_deg=BETA_DEG, hand="R", b=34.0,
                  x=X_PROFILE_SHIFT, station=ST_5TH, shaft="output",
                  part="S5M-114_Gear_5th_Output.ipt", partno="S5M-114", desc="5th gear free on output shaft z23 (RH), 24-tooth dog ring"),
    "rev_cs": dict(z=REV_Z_CS, mn=REV_M, alpha_n_deg=REV_ALPHA_DEG, beta_deg=0.0, hand="S", b=REV_B,
                   x=0.0, station=ST_REVERSE, shaft="countershaft"),
    "rev_out": dict(z=REV_Z_OUT, mn=REV_M, alpha_n_deg=REV_ALPHA_DEG, beta_deg=0.0, hand="S", b=REV_B,
                    x=0.0, station=ST_REVERSE, shaft="output",
                    part="S5M-115_Gear_Reverse_Output.ipt", partno="S5M-115", desc="Reverse driven gear z45 on output shaft (spur, 25deg)"),
    "rev_idler": dict(z=REV_Z_IDLER, mn=REV_M, alpha_n_deg=REV_ALPHA_DEG, beta_deg=0.0, hand="S", b=REV_B,
                      x=0.0, station=ST_REVERSE + REV_IDLER_NEUTRAL_SHIFT, shaft="idler",
                      part="S5M-121_Reverse_Idler.ipt", partno="S5M-121", desc="Reverse idler gear z18 (spur, 25deg), sliding on fixed pin"),
}

# gear pairs (driver, driven) -- ratios in direction input->output
GEAR_PAIRS = {
    "input": ("input_26", "cs_42"),
    "1st": ("cs_1", "out_1"),
    "2nd": ("cs_2", "out_2"),
    "3rd": ("cs_3", "out_3"),
    "5th": ("cs_5", "out_5"),
}

RATIO_INPUT_PAIR = 42.0 / 26.0
RATIOS = {
    "Neutral": None,
    "1st": RATIO_INPUT_PAIR * 47.0 / 21.0,
    "2nd": RATIO_INPUT_PAIR * 38.0 / 30.0,
    "3rd": RATIO_INPUT_PAIR * 31.0 / 37.0,
    "4th": 1.0,
    "5th": RATIO_INPUT_PAIR * 23.0 / 45.0,
    "Reverse": -RATIO_INPUT_PAIR * 45.0 / 20.0,
}

# synchronizer hubs (global X)
SYNC_HUBS = {"1_2": ST_HUB_1_2, "3_4": ST_HUB_3_4, "5": ST_HUB_5}
SYNC_STATES = {
    # state: (sleeve 1_2 [-1,0,+1], sleeve 3_4, sleeve 5, reverse_idler_engaged, lock)
    "Neutral": (0, 0, 0, False, None),
    "1st": (-1, 0, 0, False, "1st"),
    "2nd": (+1, 0, 0, False, "2nd"),
    "3rd": (0, -1, 0, False, "3rd"),
    "4th": (0, +1, 0, False, "4th"),
    "5th": (0, 0, +1, False, "5th"),
    "Reverse": (0, 0, 0, True, None),
}

# ------------------------------------------------------------------ shafts
INPUT_SHAFT = dict(
    front_tip=-100.0, seal_journal=(-28.0, -8.0), bearing_journal=(-8.5, 8.5), bearing_d=35.0,
    bore_d=26.0, bore_bottom=66.0, rear_end=94.0, gear_span=(25.0, 65.0),
)
OUTPUT_SHAFT = dict(
    nose_start=66.0, nose_d=20.0, rear_end=585.0,
    flange_start=545.0, flange_end=585.0, seal_journal=(520.0, 542.0),
)
CS_SHAFT = dict(front_journal_d=35.0, rear_journal_d=35.0)

# ------------------------------------------------------------------ bearings & seals (candidate selections)
# (name, type, bore_mm, od_mm, width_mm, qty, station, axis, note)
BEARINGS = [
    ("7207-BECBP", "Angular contact ball bearing", 35.0, 72.0, 17.0, 1, 0.0, "input", "Input front; paired-face preloaded; simplified envelope"),
    ("30207", "Tapered roller bearing", 35.0, 72.0, 18.25, 2, 0.0, "countershaft", "Countershaft front/rear; simplified envelope"),
    ("30208", "Tapered roller bearing", 40.0, 80.0, 19.75, 1, 505.0, "output", "Output rear; simplified envelope"),
    ("K20x26x17", "Needle roller cage", 20.0, 26.0, 17.0, 1, 80.0, "pilot", "Input-output pilot bearing (inside input bore)"),
    ("K40x48x20", "Needle roller cage", 40.0, 48.0, 20.0, 4, None, "output_free", "Free gears 1st/2nd/3rd/5th"),
    ("K25x33x20", "Needle roller cage", 25.0, 33.0, 20.0, 1, None, "idler", "Reverse idler on fixed pin"),
]

# ------------------------------------------------------------------ shift selector
# 4 rails along X at z=RAIL_Z, y = RAIL_Y; H-pattern gates left->right: 1/2, 3/4, 5th, Reverse(lockout)
RAIL_Z = 100.0
RAILS = {
    "1_2": dict(y=-45.0, x=260.0, fork_x=ST_HUB_1_2, travel=SYNC_TRAVEL),
    "3_4": dict(y=-15.0, x=110.0, fork_x=ST_HUB_3_4, travel=SYNC_TRAVEL),
    "5": dict(y=15.0, x=353.0, fork_x=ST_HUB_5, travel=SYNC_TRAVEL),
    "R": dict(y=45.0, x=500.0, fork_x=500.0, travel=REV_IDLER_TRAVEL),
}
RAIL_D = 12.0

# ------------------------------------------------------------------ housing
HOUSING = dict(
    x_front=-12.0, x_rear=522.0,
    y_min=-232.0, y_max=112.0,
    z_bottom=-110.0, z_top=122.0,
    wall=7.0,
    split_z=0.0,
)

# ------------------------------------------------------------------ materials (spec -> nearest Inventor stock library mapping)
MATERIALS = {
    "gears": ("18CrNiMo7-6 case-carburized (ISO 6336 ME quality assumed)", "Steel, Alloy"),
    "shafts": ("42CrMo4 quenched & tempered (or 18CrNiMo7-6)", "Steel, Alloy"),
    "sync_hub": ("16MnCr5 case-carburized", "Steel, Alloy"),
    "sync_ring": ("CuSn6 / special brass", "Brass"),
    "housing": ("AlSi10Mg cast aluminium alloy", "Aluminum Cast"),
    "forks": ("42CrMo4", "Steel, Alloy"),
    "fasteners": ("Grade 10.9 alloy steel", "Steel, Alloy"),
    "gasket": ("0.5 mm fibre gasket", "Cardboard"),
}

# ------------------------------------------------------------------ helpers
def gear_dims(g):
    """Return dict of fundamental gear dimensions (mm) for a gear spec dict."""
    mn = g["mn"]; z = g["z"]; beta = math.radians(g["beta_deg"]); an = math.radians(g["alpha_n_deg"]); x = g.get("x", 0.0)
    mt = mn / math.cos(beta)
    at = math.atan(math.tan(an) / math.cos(beta))
    d = mt * z
    db = d * math.cos(at)
    da = d + 2.0 * mn * (ADDENDUM_COEF + x)
    df = d - 2.0 * mn * (DEDENDUM_COEF - x)
    return dict(mn=mn, mt=mt, alpha_t_deg=math.degrees(at), alpha_n_deg=g["alpha_n_deg"], beta_deg=g["beta_deg"],
                z=z, d=d, db=db, da=da, df=df, r=mn*z/(2*math.cos(beta)))


def part_path(folder):
    return os.path.join(PROJECT_ROOT, folder)


if __name__ == "__main__":
    print("root", PROJECT_ROOT)
    print("mt", MT, "alpha_t", math.degrees(ALPHA_T), "a", A_CS)
    print("ratios", {k: (round(v, 4) if v else v) for k, v in RATIOS.items()})
    print("idler y,z", IDLER_Y, IDLER_Z)
    for k, g in GEARS.items():
        dd = gear_dims(g)
        print(k, "z", g["z"], "d", round(dd["d"], 2), "da", round(dd["da"], 2), "df", round(dd["df"], 2), "db", round(dd["db"], 2))
