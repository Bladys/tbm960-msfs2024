# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tablette/src/"
remplace(S + "pieces_tab.py", [
 ('''PAL = {m: (c, *REEL.get(m, (me, ru))) for m, (c, me, ru) in PAL.items()}; CASE = {m: i for i, m in enumerate(PAL)}''',
  '''PAL = {m: (c, *REEL.get(m, (me, ru))) for m, (c, me, ru) in PAL.items()}; PAL["ROUGE_PEINT"] = (PAL["Mount | Red anodized"][0], 0, .42); PAL["MOUSSE"] = ((.0130, .0135, .0150), 0, .90); CASE = {m: i for i, m in enumerate(PAL)}
PEINT = ("Release |", "| signal", "Front | accent", "red dash", "Lock_indicator")      # reperes et languette : rouge peint ; les bagues usinees restent en aluminium anodise rouge


def teinte(k, m):
    """matiere reelle d'une piece : repere rouge peint et non metal ; le bord souple des griffes est une mousse"""
    if m == "Mount | Red anodized" and any(w in k for w in PEINT): return "ROUGE_PEINT"
    return "MOUSSE" if m == "Mount | Silicone" and "soft lip" in k else m


'''),
 ('''    i = CASE[m]; c = np.array([(i % 16 + .5) * CP, (i // 16 + .5) * CP]); return''', '''    c = np.array([(CASE[m] + .5) * CP, .5 * CP]); return'''),
 ('''    V = P.sommets(k); t = np.sort(V.max(0) - V.min(0)) * 1000
    if q == 0:
        if g in "CG":''', '''    V = P.sommets(k); t = np.sort(V.max(0) - V.min(0)) * 1000
    if q == 0 and "ball" not in k and any(w in k for w in ("skirt", "socket shell", "Shell", "handle", "collar", "ring", "curved claw", "| cap", "washer", "seat")): return 2e-4      # contours ronds que l'on voit a 50 cm
    if q == 0:
        if g in "CG":'''),
 ('''repr((RELIEF, sorted(COQUE)))''', '''repr((RELIEF, sorted(COQUE), PEINT, sorted(PAL)))'''),
 ('''R.append((k, P.GR[k], X, F, [o["matieres"][m] for m in M], N))''', '''R.append((k, P.GR[k], X, F, [teinte(k, o["matieres"][m]) for m in M], N))'''),
])
remplace(S + "fabrique_tablette.py", [
 ('''R.append((k, P.GR[k], X, F, [o["matieres"][m] for m in o["normal"]["m"]]))''', '''R.append((k, P.GR[k], X, F, [Q.teinte(k, o["matieres"][m]) for m in o["normal"]["m"]]))'''),
 ('''def dalle(n=3, r=.0078''', '''def dalle(n=8, r=.0078'''),
 ('''X, U, I = dalle(3 if q == 0 else 1 if q == 1 else 0)''', '''X, U, I = dalle(8 if q == 0 else 2 if q == 1 else 0)'''),
])
remplace(S + "peint_tablette.py", [
 ('''alu = est("Aluminum • graphite", "Back • brushed aluminum", "Mount | Gunmetal", "Bevel • titanium", "Trim • anodized red", "Mount | Red anodized", "Aluminum • controls"); g = grain(.22, 1); rug += alu * .014 * g; c *= (1 + alu * .010 * g)[..., None]; H += alu * .0016 * g
pol = est("Mount | Graphite polymer", "Mount | Jet black"); g = grain(.55, 2); rug += pol * .020 * g; H += pol * .0085 * g; c *= (1 + pol * .018 * g)[..., None]
sil = est("Mount | Silicone"); g = grain(.40, 3); rug += sil * .012 * g; H += sil * .0040 * g; del g''',
  '''alu = est("Aluminum • graphite", "Back • brushed aluminum", "Mount | Gunmetal", "Mount | Red anodized", "Aluminum • controls"); g = grain(.22, 1); rug += alu * .012 * g; c *= (1 + alu * .008 * g)[..., None]; H += alu * .0010 * g
pol = est("Mount | Graphite polymer", "Mount | Jet black", "ROUGE_PEINT"); g = grain(.42, 2); rug += pol * .018 * g; H += pol * .0034 * g; c *= (1 + pol * .014 * g)[..., None]
sil = est("Mount | Silicone"); g = grain(.40, 3); rug += sil * .012 * g; H += sil * .0030 * g
mou = est("MOUSSE"); g = grain(.75, 4); g = np.minimum(g, .6); H += mou * .030 * g; c *= (1 + mou * .16 * g)[..., None]; del g                         # mousse a cellules : petits creux sombres
# reliefs francs : stries de caoutchouc des griffes et des pattes, stries de la languette rouge, signes des boutons
def tertre(m, h, l): d = ND.distance_transform_edt(m) / MM; return h * np.sqrt(np.clip(1 - (1 - np.clip(d / l, 0, 1)) ** 2, 0, 1)) * m
e, n_ = ND.label(sil); t_ = np.bincount(e.ravel()); H += tertre(sil & (t_[e] < 60 * MM ** 2), .34, .55)
bout = est("Aluminum • controls"); signe = est("Obsidian • seals") & ND.binary_dilation(ND.binary_erosion(bout, iterations=3), iterations=14); epais = ND.distance_transform_edt(~signe) / MM; f = np.clip(1 - (epais - .07) / .06, 0, 1) * bout; noir = np.array([.0022, .0024, .0030]); c = c * (1 - f[..., None]) + noir * f[..., None]; rug += (.62 - rug) * f; met *= 1 - f; H -= .05 * f'''),
 ('''mauvais = plein & (np.linalg.norm(nor, axis=-1) < .5); nor[mauvais] = (0, 0, 1)''',
  '''mauvais = plein & (np.linalg.norm(nor, axis=-1) < .5); nor[mauvais] = (0, 0, 1); lisses = est("Bevel • titanium", "Trim • anodized red", "Glass • black bezel"); nor[lisses] = (0, 0, 1)      # biseau, filet et tour du verre : la forme est deja dans la maille, une bande d'un millimetre ne supporte pas une carte de relief'''),
])
