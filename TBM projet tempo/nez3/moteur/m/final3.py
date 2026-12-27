import sys, traceback, time; sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; D = A[0]; M = D + "/m/"; B = D + "/t/moteur0.blend"; V = D + "/vues/"; S = "src=" + D + "/src"; T0 = time.time()
def lance(f, *args):
    sys.argv = ["blender", "--"] + list(args)
    try: exec(compile(open(f, encoding="utf-8").read(), f, "exec"), {"__name__": "__main__", "__file__": f})
    except BaseException: traceback.print_exc()
    print("ETAPE", f[-20:], round(time.time() - T0), "s", flush=True)
lance(M + "rendre_pwc.py", B, V + "p_dessous.png", "centre=0,-7,42", "dir=-.45,-.80,-.25", "large=34", "ratio=.62", "taille=1300", "ech=24", "force=1.6", S)
lance(M + "rendre_pwc.py", B, V + "p_droite.png", "centre=-4,2,42", "dir=-.85,.35,-.25", "large=34", "ratio=.62", "taille=1300", "ech=24", "force=1.6", S)
