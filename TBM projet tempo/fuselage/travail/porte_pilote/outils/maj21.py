from rempl import rempl
t = open("blocs/60_champs.py", encoding="utf8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
# faces cachees de l'accoudoir : seulement loin de sa ligne de contact avec la garniture
r("def cache_acc(P): return (f_bas(P) < -.03) | ", "def cache_acc(P): return (f_bas(P) < -.14) | ")
r("return b | (f_acc(P) < -.03) | (((np.abs(dos)", "return b | (f_acc(P) < -.14) | (((np.abs(dos)")
# le socle du levier est pose sur la paroi : un simple trou d'axe, cache sous lui
r("for o, R_ in ((MV.BOUTON, .62), (MV.INT, .935)): b |=", "for o, R_ in ((MV.BOUTON, .62), (MV.INT, .64)): b |=")
r("loge_(MV.INT, .935, x_fond(MV.INT[2]) + .26)]", "loge_(MV.INT, .64, x_fond(MV.INT[2]) + .28)]"); r("# logements du bouton et du socle du levier", "# logements du bouton et de l'axe du levier")
r("+ [(lambda P: f(P, 6), g, 0) for g in LOGE_BAS]", "+ [(lambda P: f(P, 6), LOGE_BAS[0], 0)]")
# siege de la bouche d'air sous sa collerette ; poche arrondie
r("TROUS_ACC.append(fente_(M_NEZ, 2.24, 2.24, 0.0));", "TROUS_ACC.append(fente_(M_NEZ, 2.16, 2.16, .025));")
r('''_G = {n: C._polygone([tuple(v) for v in p]) for n, p in (("creux", CREUX), ("poche", POCHE))}''', '''def chaikin(p, n=2):
    """arrondit les coins d'un polygone ferme"""
    p = np.asarray(p, float)
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([.75 * p + .25 * q, .25 * p + .75 * q], 1).reshape(-1, 2)
    return p


_G = {"creux": C._polygone([tuple(v) for v in CREUX]), "poche": C._polygone([tuple(v) for v in chaikin(POCHE)])}''')
# reduction finale : un leger surcout protege les sommets cales sur les aretes
r("    def passe(libre, but):\n", "    def passe(libre, but, fa=1.0):\n"); r('o.vertex_groups.new(name="w").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = 1.0',
  'g = o.vertex_groups.new(name="w"); [g.add(np.nonzero(libre == p)[0].tolist(), float(p), "REPLACE") for p in np.unique(libre) if p > 0]; d.vertex_group = "w"; d.vertex_group_factor = fa')
r("passe(k, n0 - h + part * tri); n1 = len(o.data.polygons); passe(None, tri); me = o.data", "passe(k.astype(float), n0 - h + part * tri); n1 = len(o.data.polygons); fa = float(os.environ.get(\"PP_F\", 0)); V1 = lit()[0]; passe(np.where(accroche(V1, L, .01)[1], .9, 1.0) if fa else None, tri, fa); me = o.data")
compile(t, "60", "exec"); open("blocs/60_champs.py", "w", encoding="utf8", newline="\n").write(t)
rempl("40_poignee.py", [
 ('''    S_ = [(-.36, .575, 1.95), (-.475, .60, 1.62), (-.55, .635, 1.34), (-.63, .685, 1.12), (-.72, .75, .98), (-.81, .82, .91), (-.90, .87, .885), (zm - .13, .88, .88)]; t = np.arange(28) * 2 * math.pi / 28          # socle : (z, rayon, avancee sous la lame)
    p = p + coque(np.array([np.stack([np.where(np.cos(t) > 0, xf, R_) * np.cos(t), R_ * np.sin(t), np.full(28, z)], 1) for z, R_, xf in S_]), "plastique_noir")''',
  '''    S_ = [(-.36, .575, 1.95, 0), (-.475, .60, 1.62, 0), (-.55, .635, 1.34, 0), (-.63, .685, 1.12, 0), (-.72, .75, .98, 0), (zm + .085, .82, .90, 1), (zm + .03, .885, .90, 1), (zm + .008, .94, .94, 1), (zm + .008, .53, .53, 1), (zm - .22, .53, .53, 0)]; t = np.arange(28) * 2 * math.pi / 28; pn = (x_fond(MV.INT[2] - .5) - x_fond(MV.INT[2] + .5))          # socle : (z, rayon, avancee sous la lame, suit la pente de la paroi) ; il s'evase et se pose sur elle, son axe y entre
    p = p + coque(np.array([np.stack([np.where(np.cos(t) > 0, xf, R_) * np.cos(t), R_ * np.sin(t), z + sp * pn * np.where(np.cos(t) > 0, xf, R_) * np.cos(t)], 1) for z, R_, xf, sp in S_]), "plastique_noir")''')])
rempl("70_details.py", [("bo = revolution([(-.44, 0), (-.44, .775), (.0, .775), (.0, 1.04), (.03, 1.04)", "bo = revolution([(-.44, 0), (-.44, .775), (-.012, .775), (-.012, 1.04), (.03, 1.04)")])
print("ok")
