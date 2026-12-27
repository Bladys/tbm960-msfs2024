"""Suite : gros plan du reducteur (deux angles), moteur seul par la droite, peau du capot, croisements."""
import sys, traceback, time; sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; D = A[0]; M = D + "/m/"; B = D + "/t/moteur0.blend"; E = D + "/t/essai.blend"; V = D + "/vues/"; S = "src=" + D + "/src"; T0 = time.time(); W = D.rsplit("/nez3/", 1)[0]
def lance(f, *args):
    sys.argv = ["blender", "--"] + list(args)
    try: exec(compile(open(f, encoding="utf-8").read(), f, "exec"), {"__name__": "__main__", "__file__": f})
    except BaseException: traceback.print_exc()
    print("ETAPE", f[-20:], args[-3:], round(time.time() - T0), "s", flush=True)
lance(M + "tri_groupes.py", W + "/nez3/essai_base/moteur0.blend", B)
lance(M + "essai_plenum.py", B, E)
lance(M + "croise.py", E)
lance(M + "rendre_pwc.py", B, V + "p_det.png", "centre=2.6,.3,6.5", "dir=.62,.10,-.55", "large=17", "ratio=.8", "taille=1100", "ech=28", "force=1.6", S)
lance(M + "rendre_pwc.py", B, V + "p_g.png", "vue=g", "k=.6", "ech=24", "force=1.6", S)
lance(W + "/nez3/dedans_capot.py", B, ".25", S)
