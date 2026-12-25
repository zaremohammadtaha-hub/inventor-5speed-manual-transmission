# -*- coding: utf-8 -*-
"""Set Author / Designer / Engineer = 'Taha Zare' on delivered Inventor documents (iProperties).
Run inside Inventor: TMT_DES_MODE='ipt' | 'iam' | 'idw' ; exec(open(...).read(), globals())
"""
import os, sys, json, time, glob, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
sys.path.insert(0, os.path.join(ROOT, "14_Automation", "Build_Scripts"))
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
from inv_helpers import cast, export_file
MODE = globals().get("TMT_DES_MODE", "ipt")
DES = "Taha Zare"
STATE = os.path.join(ROOT, "work", "designer_update_state.json")
state = json.load(open(STATE)) if os.path.isfile(STATE) else {"done": []}
app.SilentOperation = True

def files(pattern):
    return sorted(f for f in glob.glob(os.path.join(ROOT, pattern), recursive=True) if os.path.isfile(f) and "OldVersions" not in f and "\\work\\" not in f)

if MODE == "ipt":
    paths = [f for f in files("**/*.ipt") if "\\work\\" not in f]
elif MODE == "iam":
    paths = [f for f in files("**/*.iam")]
elif MODE == "idw":
    paths = files("12_Drawings/*.idw")
else:
    paths = []

def set_props(doc):
    for psn, pairs in (("Inventor Summary Information", {"Author": DES}),
                       ("Design Tracking Properties", {"Designer": DES, "Engineer": DES})):
        try:
            ps = doc.PropertySets.Item(psn)
            for k, v in pairs.items():
                try: ps.Item(k).Value = v
                except Exception as e: print("  prop warn", psn, k, str(e)[:60])
        except Exception as e:
            print("  ps warn", psn, str(e)[:60])

start = time.time()
ok = 0; fail = []
for path in paths:
    if path in state["done"]:
        continue
    if time.time() - start > 430:
        print("TIME BUDGET REACHED; stopping early (resume later)")
        break
    try:
        # close all other docs first to keep memory low
        for i in range(app.Documents.Count, 0, -1):
            try: app.Documents.Item(i).Close(True)
            except Exception: pass
        doc = app.Documents.Open(path, MODE == "idw")
        if MODE == "iam":
            doc = cast(doc, "AssemblyDocument")
        elif MODE == "ipt":
            doc = cast(doc, "PartDocument")
        else:
            doc = cast(doc, "DrawingDocument")
        set_props(doc)
        if MODE == "idw":
            try: doc.Save()
            except Exception as e: print("  save warn", os.path.basename(path), str(e)[:70])
            pdf = os.path.splitext(path)[0] + ".pdf"
            try:
                export_file(app, doc, pdf)
            except Exception as e:
                print("  pdf warn", os.path.basename(path), str(e)[:70])
        else:
            try:
                doc.Save()
            except Exception as e:
                print("  save warn", os.path.basename(path), str(e)[:70])
        doc.Close(True)
        state["done"].append(path); ok += 1
        json.dump(state, open(STATE, "w"), indent=1)
        if ok % 10 == 0:
            print("  progress", MODE, ok, "/", len(paths), "%.0fs" % (time.time() - start))
    except Exception as e:
        fail.append((path, repr(e)[:140]))
        print("FAIL", os.path.basename(path), repr(e)[:140])
        try:
            for i in range(app.Documents.Count, 0, -1):
                try: app.Documents.Item(i).Close(True)
                except Exception: pass
        except Exception: pass
print("DESIGNER_UPDATE", MODE, "updated", ok, "failed", len(fail), "time %.0fs" % (time.time() - start))
for f in fail[:8]: print("  ", f)
app.SilentOperation = False
