# exporteur_mes_pieces.py [exporteur=nouveau|avant] -- <projet> <cache> modele=... : essai rapide. Les faces jamais vues ne sont cherchees que dans jambe, roue_princ et puits ; les autres pieces font obstacle mais gardent toutes leurs faces.
# Etats laisses de cote : volet seul a -20 et a .294 (ils ne montrent rien de plus du train). TP_EXPORTEUR=avant : ancien exporteur, arret une fois les masques ecrits.
import sys, os, numpy as np
sys.dont_write_bytecode = True; CO = os.environ["CO"]; sys.path.insert(0, CO); A = os.environ.get("TP_EXPORTEUR") == "avant"; T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/"
s = open(T + "avant/exporter.py" if A else os.path.join(CO, "exporter.py"), encoding="utf-8").read()
def met(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
met("V = {n: np.zeros(len(SRC[n].data.polygons), bool) for n in noms}", "V = {n: (np.zeros if str(SRC[n].get('module', '')) in ('jambe', 'roue_princ', 'puits') else np.ones)(len(SRC[n].data.polygons), bool) for n in noms}")
met("for e, P in FA.POINTS_DE_VUE():", "for e, P in [q for q in FA.POINTS_DE_VUE() if q[0].get('aileron') not in (-20.0, 7.0)]:")
if A:
    g = np.savez_compressed
    def sauve(f_, *a, **k):
        g(f_, *a, **k)
        if "visibles_" in str(f_): print("masques ecrits :", f_, flush=True); os._exit(0)
    np.savez_compressed = sauve
try: exec(compile(s, os.path.join(CO, "exporter.py"), "exec"), dict(__name__="__main__", __file__=os.path.join(CO, "exporter.py"), __builtins__=__builtins__))      # en memoire : rien n'est ecrit dans l'atelier partage
finally:
    if A: np.savez_compressed = g
