# corrections du premier tour
import re
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:80]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
# pose des pieces dans le repere du nez
r('    return [dict(dict(p=p, nom=n, os_=g, libelle=l, ref=r, eclate=e), **k) for n, g, p, l, r, e, k in L]',
  '    return [dict(dict(p=p.T(K.T2H) if isinstance(p, Piece) else p, nom=n, os_=g, libelle=l, ref=r, eclate=e), **k) for n, g, p, l, r, e, k in L]')
r('o = objet(revy(P, 44, "alu_brut", ferme=True, fins=fins), "tube"); T = [objet(tige(-2, 2, .25, 16, "alu_brut").T(repere((0, 29.2, 0), (math.cos(a), 0, math.sin(a)))), "t%d" % i)',
  'o = objet(revy(P, 32, "alu_brut", ferme=True, fins=fins).T(K.T2H), "tube"); T = [objet(tige(-2, 2, .25, 12, "alu_brut").T(K.T2H @ repere((0, 29.2, 0), (math.cos(a), 0, math.sin(a)))), "t%d" % i)')
r('''    fins = ["alu_brut"] * 4 + ["bronze"] + ["alu_brut"] * 4 + ["bronze"] + ["alu_brut"] * 5; fins = fins[:len(P)]; fins[4], fins[8] = "bronze", "bronze"\n''', '')
# bras de la fourche : 0,15 de plus vers la gauche (photo de face et photo officielle)
r('XB = K.FOURCHE["bras_x"];', 'XB = K.FOURCHE["bras_x"] + .15;')
open(p, "w", encoding="utf-8").write(s); print("ok")
