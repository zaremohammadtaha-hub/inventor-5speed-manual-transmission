# -*- coding: utf-8 -*-
"""Overlay captions on selector rig raw frames and encode the demo MP4 (H.264)."""
import os, json, subprocess, shutil, sys
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
RAW = os.path.join(ROOT, "work", "selector_video_raw")
META = json.load(open(os.path.join(ROOT, "work", "selector_video_meta.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "16_Exports", "Selector_Positions_RevA4.mp4")
POSTER = os.path.join(ROOT, "16_Exports", "Selector_Positions_RevA4_poster.png")
W, H, FPS = META["width"], META["height"], META["fps"]
FR = META["frames"]; N = len(FR)

F_REG = r"C:\Windows\Fonts\segoeui.ttf"
F_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
F_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
F_MONO = r"C:\Windows\Fonts\consola.ttf"
def font(path, size): return ImageFont.truetype(path, size)

ACCENT = {"neutral": (86, 160, 255), "select": (0, 190, 220), "gear": (64, 205, 130),
          "lock": (255, 92, 74), "reverse": (255, 172, 56)}

def title_image(step, total):
    img = Image.new("RGB", (W, H), (12, 20, 34))
    d = ImageDraw.Draw(img)
    # subtle vertical gradient
    grad = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / float(H - 1)
        grad.putpixel((0, y), (int(10 + 16 * t), int(18 + 24 * t), int(32 + 40 * t)))
    img = grad.resize((W, H))
    d = ImageDraw.Draw(img)
    # decorative rails/lines
    for k, yy in enumerate(range(560, 760, 22)):
        d.line([(0, yy), (W, yy - 40)], fill=(24 + k * 3, 38 + k * 3, 60 + k * 4), width=2)
    # accent bar
    d.rectangle([72, 150, 84, 320], fill=(255, 150, 50))
    d.text((108, 146), "S5M GEAR SELECTOR", font=font(F_BOLD, 74), fill=(245, 248, 255))
    d.text((112, 246), "Rev A.4 Functional Selector  —  Position Sequence", font=font(F_REG, 34), fill=(180, 205, 235))
    d.text((112, 300), "5-Speed Manual Transmission with Reverse  ·  native Autodesk Inventor 2027 rig", font=font(F_REG, 22), fill=(140, 168, 200))
    # steps list
    y = 420
    items = [
        ("NEUTRAL + LANE SELECTION", "lever tilts in the computed H-gate · finger enters the two-lug yoke", (86, 160, 255)),
        ("GEARS 1 – 5", "finger pushes rail / fork lugs ±8.8 mm · detent balls seat in rail notches", (64, 205, 130)),
        ("REVERSE LOCKOUT", "plunger protruded blocks the gate (508 mm³) · retract 15.5 mm releases it", (255, 92, 74)),
        ("REVERSE RELAY INPUT", "12.2 mm input stroke in the gate · 4:1 relay to rail R −49 mm is NOT modelled", (255, 172, 56)),
    ]
    for head, sub, col in items:
        d.ellipse([112, y + 8, 128, y + 24], fill=col)
        d.text((146, y), head, font=font(F_BOLD, 25), fill=(236, 242, 252))
        d.text((146, y + 32), sub, font=font(F_REG, 20), fill=(150, 172, 200))
        y += 78
    d.line([(72, 742), (W - 72, 742)], fill=(50, 72, 104), width=1)
    d.text((72, 754), "Rig evidence: 12 poses · 840 AnalyzeInterference checks · 0 unintended failures · 5 finger/lug contact-face micro-contacts ≤1.52 mm³",
           font=font(F_REG, 17), fill=(150, 172, 200))
    # progress
    pw = int((W - 144) * (step + 1) / total)
    d.rectangle([72, 780, 72 + pw, 785], fill=(255, 150, 50))
    return img

def overlay(raw_img, fr, idx, total):
    img = raw_img.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    col = ACCENT.get(fr.get("kind", "neutral"), (86, 160, 255))
    # top bar
    d.rectangle([0, 0, W, 46], fill=(8, 14, 24, 175))
    d.rectangle([0, 46, W, 48], fill=(255, 255, 255, 28))
    d.text((24, 12), "S5M 5-SPEED MANUAL TRANSMISSION  ·  REV A.4 FUNCTIONAL GEAR SELECTOR", font=font(F_SEMI, 16), fill=(228, 236, 248, 255))
    tw = d.textlength("INVENTOR 2027  ·  NATIVE SELECTOR RIG", font=font(F_REG, 14))
    d.text((W - 24 - tw, 14), "INVENTOR 2027  ·  NATIVE SELECTOR RIG", font=font(F_REG, 14), fill=(170, 190, 215, 255))
    # bottom caption band
    d.rectangle([0, H - 132, W, H], fill=(8, 14, 24, 200))
    d.rectangle([0, H - 132, W, H - 130], fill=col + (255,))
    d.rectangle([34, H - 108, 42, H - 28], fill=col + (255,))
    label = fr.get("label") or ""
    sub = fr.get("sub") or ""
    d.text((60, H - 112), label, font=font(F_BOLD, 34), fill=(250, 252, 255, 255))
    f_sub = 19
    while d.textlength(sub, font=font(F_REG, f_sub)) > W - 110 and f_sub > 14:
        f_sub -= 1
    d.text((62, H - 64), sub, font=font(F_REG, f_sub), fill=(200, 214, 232, 255))
    # progress bar
    pw = int(W * (idx + 1) / float(total))
    d.rectangle([0, H - 5, pw, H], fill=col + (255,))
    d.rectangle([pw, H - 5, W, H], fill=(255, 255, 255, 35))
    return Image.alpha_composite(img, ov).convert("RGB")

def main():
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    print("ffmpeg:", ff)
    TITLE_FRAMES = 54
    total = TITLE_FRAMES + N
    cmd = [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    # title frames
    t_cache = {}
    for i in range(TITLE_FRAMES):
        key = int(i * 16 / max(1, TITLE_FRAMES - 1))
        if key not in t_cache:
            t_cache[key] = title_image(key, 16).tobytes()
        p.stdin.write(t_cache[key])
    poster_saved = False
    avail = sorted(int(f[4:9]) for f in os.listdir(RAW) if f.startswith("raw_") and f.endswith(".png"))
    import bisect
    def raw_index(i):
        j = bisect.bisect_right(avail, i) - 1
        return avail[j]
    for fr in FR:
        raw = Image.open(os.path.join(RAW, "raw_%05d.png" % raw_index(fr["i"])))
        out = overlay(raw, fr, TITLE_FRAMES + fr["i"], total)
        if (not poster_saved) and fr["key"] in ("G1", "LOCK_BLOCKED"):
            if fr["key"] == "G1" or True:
                pass
        if fr["key"] == "LOCK_BLOCKED" and fr["phase"] == "hold" and not poster_saved:
            out.save(POSTER); poster_saved = True
        p.stdin.write(out.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "ignore")
    rc = p.wait()
    print("ffmpeg rc", rc, "size MB", round(os.path.getsize(OUT) / 1e6, 2), "frames", total)
    if rc != 0:
        print(err[-1500:])
    # second poster candidate: 1st gear hold
    for fr in FR:
        if fr["key"] == "G1" and fr["phase"] == "hold":
            raw = Image.open(os.path.join(RAW, "raw_%05d.png" % raw_index(fr["i"])))
            overlay(raw, fr, TITLE_FRAMES + fr["i"], total).save(os.path.join(ROOT, "16_Exports", "Selector_Positions_RevA4_poster_G1.png"))
            break
    print("POSTER", POSTER, os.path.exists(POSTER))
if __name__ == "__main__":
    main()
