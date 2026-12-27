exec(open(__file__.replace("q2.py", "hors.py"), encoding="utf-8").read())
O = sys.argv[3]; L = {}
class S(Exception): pass
def tole(nom, carte, contour, trous=(), **k): L[nom] = [np.asarray(contour, float)] + [np.asarray(t, float) for t in trous]; return MagicMock()
T.tole = tole; M.T.tole = tole
M.nervures(); M.joues_spoiler(); M.paroi_racine(); M.cloison()
for n, C in L.items(): print(n, len(C[0]), "croisements", croise(C[0])); dessin(C, O + "/c_" + n + ".png")
