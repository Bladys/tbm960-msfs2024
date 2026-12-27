# Essai, en memoire seulement, d'un bord de plancher en biais dans les modules voisins ; aucun fichier voisin n'est modifie.
# blender --python essai_plancher.py -- <dossier> brut modules=porte_cabine,cabine nom=voisins_b.blend
import sys, runpy, types
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"; sys.dont_write_bytecode = True; sys.path.insert(0, SRC)
def charge(nom, rempl):
    t = open(SRC + "/" + nom + ".py", encoding="utf8").read()
    for a, b in rempl:
        assert t.count(a) == 1, (nom, t.count(a), a[:70]); t = t.replace(a, b)
    m = types.ModuleType(nom); m.__file__ = SRC + "/" + nom + ".py"; sys.modules[nom] = m; exec(compile(t, m.__file__, "exec"), m.__dict__); print("ESSAI", nom, len(rempl), "remplacements")
charge("pieces_fus_porte_cabine", [
    ("def seuil():\n", "def XB(a): return np.interp(a, [-215.0, -206.0], [17.10, 18.55])\n\n\ndef seuil():\n"),
    ("xo, yt = _bord_seuil(a); xc = x_contremarche(a); g = lambda *P:", "xo, yt = _bord_seuil(a); xc = np.minimum(x_contremarche(a), XB(a) - .10); g = lambda *P:"),
    ("xc = np.r_[xc[0], xc]; cm = loft(", "xc = np.r_[xc[0], xc]; xb = XB(a); cm = loft("),
    ("(xc, -14.41), (18.55, -14.41), (18.55, -14.33), (xc - .08, -14.33))", "(xc, -14.41), (xb, -14.41), (xb, -14.33), (xc - .08, -14.33))"),
    ("((-203.30, -218.70), \"bronze\")", "((-203.30, -206.0, -215.0, -218.70), \"bronze\")"),
    ("nez = nez + loft(g((18.535, -14.43), (18.585, -14.43), (18.595, -14.41), (18.595, Y_PL - .015), (18.575, Y_PL + .035), (18.53, Y_PL + .045), (17.95, Y_PL + .045), (17.95, Y_PL + .012), (18.535, Y_PL + .012)), fin)",
     "xb = XB(np.array(a)); nez = nez + loft(g((xb - .015, -14.43), (xb + .035, -14.43), (xb + .045, -14.41), (xb + .045, Y_PL - .015), (xb + .025, Y_PL + .035), (xb - .02, Y_PL + .045), (xb - .60, Y_PL + .045), (xb - .60, Y_PL + .012), (xb - .015, Y_PL + .012)), fin)")])
charge("pieces_fus_cabine", [("(18.0, 241.4), (18.0, 195.6)", "(16.55, 241.4), (16.55, 215.0), (18.0, 206.0), (18.0, 195.6)")])
runpy.run_path(SRC + "/construire_fus.py", run_name="__main__")
