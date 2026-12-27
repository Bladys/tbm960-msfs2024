import sys, os, runpy, traceback
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI))); os.environ["FAMILLE"] = "aile"; sys.path.insert(0, R + "/atelier/commun")
B = R + "/essais/juge_ailes/projet/TBM960_AILES.blend"
for s, a in ((ICI + "/surf.py", []), (R + "/atelier/commun/croise.py", [B, "module=mecavolet,volet,gauchissement", "etats=tout", "mini=3"])):
    sys.argv = ["blender", "--"] + a
    try: runpy.run_path(s, run_name="__main__")
    except SystemExit: pass
    except Exception: traceback.print_exc()
    print("FAIT3", os.path.basename(s), flush=True)
