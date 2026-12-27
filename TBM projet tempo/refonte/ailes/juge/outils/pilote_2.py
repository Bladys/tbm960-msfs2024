import sys, os, runpy, traceback
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
for s, a in ((ICI + "/pilote.py", ["regarde"]), (ICI + "/dos.py", [])):
    sys.argv = ["blender", "--"] + a
    try: runpy.run_path(s, run_name="__main__")
    except SystemExit: pass
    except Exception: traceback.print_exc()
    print("FAIT2", s[-20:], flush=True)
