"""
inventor_bridge.py - Bridge between Python (opencode agent) and Autodesk Inventor COM API.

CLI:
    python inventor_bridge.py status                 connect (launch if needed) and print Inventor status
    python inventor_bridge.py run script.py          execute a python script; `app`, `C`, `tg` are pre-defined
    python inventor_bridge.py run -c "code"          execute inline python code
    python inventor_bridge.py screenshot [out.png]   capture the screen (to verify UI state)

Module usage:
    from inventor_bridge import connect
    app = connect()   # attaches to running Inventor, or launches one; returns early-bound Application
"""

import os
import sys
import time
import traceback

PROG_ID = "Inventor.Application"


def _get_active():
    """Attach to a running Inventor via the Running Object Table.

    NOTE: win32com.client.GetActiveObject() breaks with KeyError('_dispobj_') once the
    gen_py cache for Inventor exists, so we go through pythoncom directly."""
    import pythoncom
    import win32com.client
    try:
        raw = pythoncom.GetActiveObject(PROG_ID)
        disp = raw.QueryInterface(pythoncom.IID_IDispatch)
        return win32com.client.Dispatch(disp)
    except Exception:
        return None


def _find_inventor_exe():
    for base in (os.environ.get("ProgramFiles", r"C:\Program Files"),
                 os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")):
        autodesk = os.path.join(base, "Autodesk")
        if os.path.isdir(autodesk):
            for d in sorted(os.listdir(autodesk), reverse=True):
                if d.lower().startswith("inventor"):
                    cand = os.path.join(autodesk, d, "Bin", "Inventor.exe")
                    if os.path.isfile(cand):
                        return cand
    return None


def connect(launch=True, wait_seconds=240):
    """Attach to a running Inventor instance, or launch one and attach. Returns early-bound Application."""
    import pythoncom
    import win32com.client
    import win32com.client.gencache

    pythoncom.CoInitialize()
    app = _get_active()

    if app is None:
        if not launch:
            raise RuntimeError("Inventor is not running and launch=False")
        exe = _find_inventor_exe()
        if exe:
            # launch as a separate process, then poll the Running Object Table
            import subprocess
            subprocess.Popen([exe], close_fds=True)
            deadline = time.time() + wait_seconds
            last_err = None
            while time.time() < deadline:
                time.sleep(3)
                app = _get_active()
                if app is not None:
                    break
            if app is None:
                raise TimeoutError(f"Inventor did not register in ROT within {wait_seconds}s: {last_err}")
        else:
            app = win32com.client.Dispatch(PROG_ID)

    # Early binding: gives full generated wrappers + named constants via win32com.client.constants
    if "gen_py" not in type(app).__module__:
        app = win32com.client.gencache.EnsureDispatch(app)
    # wait until UI is ready (a freshly launched Inventor may still be initialising)
    deadline = time.time() + wait_seconds
    while time.time() < deadline:
        try:
            if app.Ready:
                break
        except Exception:
            pass
        time.sleep(2)
    return app


def make_scope(app):
    import math
    import pythoncom
    import win32com.client
    from win32com.client import constants as C
    ns = {
        "app": app,
        "C": C,
        "__name__": "__main__",
        "tg": app.TransientGeometry,
        "cast": win32com.client.CastTo,
        "math": math,
        "win32com": win32com,
        "pythoncom": pythoncom,
        "time": time,
        "os": os,
    }
    return ns


def run_code(app, code, filename="<inventor-script>"):
    ns = make_scope(app)
    exec(compile(code, filename, "exec"), ns)
    return ns


def screenshot(out_path):
    """Capture the whole primary screen using PowerShell (no extra python deps)."""
    import base64
    import subprocess
    ps = f"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
$bmp.Save('{out_path}', [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    return out_path


def focus_inventor():
    """Bring the Inventor main window to the foreground. Returns the previously
    foreground window handle so the caller can restore it (see restore_focus)."""
    import win32api
    import win32con
    import win32gui
    prev = win32gui.GetForegroundWindow()
    hwnd = win32gui.FindWindow(None, "Autodesk Inventor Professional 2027")
    if not hwnd:
        # fallback: search by class among visible windows
        found = []

        def cb(h, _):
            if win32gui.IsWindowVisible(h) and "Inventor" in win32gui.GetWindowText(h):
                found.append(h)

        win32gui.EnumWindows(cb, None)
        hwnd = found[0] if found else 0
    if not hwnd:
        raise RuntimeError("Inventor window not found")
    # Windows blocks SetForegroundWindow from background processes unless the current
    # foreground thread got some input; a synthetic Alt tap unlocks it.
    try:
        win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
        win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.BringWindowToTop(hwnd)
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        pass
    time.sleep(1.0)
    return prev


def restore_focus(prev_hwnd):
    """Return focus to a previously foreground window (best effort)."""
    import win32api
    import win32con
    import win32gui
    if not prev_hwnd or prev_hwnd == win32gui.GetForegroundWindow():
        return
    try:
        win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
        win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
        win32gui.SetForegroundWindow(prev_hwnd)
    except Exception:
        pass


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1].lower()

    if cmd == "status":
        app = connect()
        print("Caption:", app.Caption)
        print("Version:", app.SoftwareVersion.Major, ".", app.SoftwareVersion.Minor,
              "build", app.SoftwareVersion.BuildIdentifier)
        print("Visible:", app.Visible, "| SilentOperation:", app.SilentOperation)
        print("Documents:", app.Documents.Count)
        for i in range(1, app.Documents.Count + 1):
            d = app.Documents.Item(i)
            try:
                name = d.FullFileName or d.DisplayName
            except Exception:
                name = "?"
            print(f"  [{i}] {name}  (type={d.DocumentType}, dirty={d.Dirty})")
        return

    if cmd == "run":
        if sys.argv[2] == "-c":
            code = sys.argv[3]
            fname = "<inventor-script>"
        else:
            with open(sys.argv[2], "r", encoding="utf-8") as f:
                code = f.read()
            fname = sys.argv[2]
        app = connect()
        try:
            run_code(app, code, fname)
        except Exception:
            traceback.print_exc()
            sys.exit(1)
        return

    if cmd == "screenshot":
        out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
            os.environ.get("TEMP", "."), "opencode", "inventor_screen.png")
        print(screenshot(out))
        return

    print("Unknown command:", cmd)
    print(__doc__)


if __name__ == "__main__":
    main()
