# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r('''    ajoute(solide(bloc((c0, c1), (zc0 - 1, zc1), (-cl, cl), pl_), BLANC, .06), "CAISSE_CAPOT_TOIT"''','''    LO, LS, LF = 137.0, (1240.0, 1570.0), 17.0                                    # panneau à lames de la planche C : demi-largeur, longueur et profondeur de l'ouverture [E]
    ajoute(solide(creuse(bloc((c0, c1), (zc0 - 1, zc1), (-cl, cl), pl_), LS, LO, zc1, LF), BLANC, .06), "CAISSE_CAPOT_TOIT"''')
r('''    bo = G.BOUCHON_TOIT; rb''','''    CC = T.CartePlane((0, zc1 * m, 0), (1, 0, 0), (0, 0, -1)); cad = lambda l, a, b, q: T.arrondi(np.array([(-l, a), (l, a), (l, b), (-l, b)]) * m, q * m, pas=.3); nl = 7; pl = (LS[1] - LS[0]) / nl; la = []
    for k in range(nl): a = LS[0] + pl * k + 3; la.append(solide(poutre([(a, zc1 - 1.6), (a + 1.6, zc1 - .4), (a + 35, zc1 - 14.6), (a + 33.4, zc1 - 15.8)], -LO + .4, LO - .4, "lat"), GRILLE, 0))      # bord avant en haut : la pluie ne rentre pas en roulant
    la += [solide(bloc((LS[0] + .5, LS[1] - .5), (zc1 - LF - 1, zc1 - LF + .7), (-LO + .5, LO - .5)), FOND, 0), dalle(CC, cad(202, LS[0] - 52, LS[1] + 52, 14), -.03, .055, .03, trous=[cad(LO, *LS, 0)])]
    ajoute(fusion(la), "CAISSE_LAMES_TOIT", "Panneau à lames du toit : sortie d'air du compartiment arrière, tenue par quatre vis", "Planche C, vue de dessus ; absent de la planche B ; place et cotes [E]", eclate=(0, 17, 0), densite=1.1)
    LIGNES.append(dict(genre="joint", largeur=.05, P=[tuple(H(s, zc1, l)) for l, s in ((-190, 676), (190, 676), (202, 688), (202, 1122), (190, 1134), (-190, 1134), (-202, 1122), (-202, 688), (-190, 676))]))      # panneau d'accès du capot (planche C)
    bo = G.BOUCHON_TOIT; rb''')
r("def poutre(C, a, b, axe=\"s\"):",'''def creuse(bm, s, l, z, prof):
    """ouvre une poche rectangulaire (s = (s0, s1), |lat| < l, profondeur prof) dans la face du dessus d'un solide, à la hauteur z"""
    f = max(bm.faces, key=lambda q: q.calc_center_median().y); o = list(f.verts); c = f.calc_center_median(); bmesh.ops.delete(bm, geom=[f], context="FACES_ONLY"); coin = lambda v, h: bm.verts.new(H(s[0] if v.co.z > c.z else s[1], h, l if v.co.x > c.x else -l)); a, b = [coin(v, z) for v in o], [coin(v, z - prof) for v in o]
    for i in range(len(o)): j = (i + 1) % len(o); bm.faces.new((o[i], o[j], a[j], a[i])); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(b); return bm


def poutre(C, a, b, axe="s"):''')
r("dalle(CT, pil(58, 19, 18), -.03, .07, .03,","dalle(CT, pil(58, 19, 18), -.03, .10, .035,")
r('"Fente à bord relevé à l\'avant du toit", "Planche B, vue de dessus ; rôle inconnu [E]", eclate=(0, 12, 0), densite=1.2)','"Fente à bord relevé à l\'avant du toit", "Planche B, vue de dessus ; rôle inconnu [E]", eclate=(0, 12, 0), densite=1.2); LIGNES.append(dict(genre="joint", largeur=.045, P=[tuple(H(v / m, ZTOIT, u / m)) for u, v in list(pil(59.5, 20.5, 19.5)) + [pil(59.5, 20.5, 19.5)[0]]]))')
r("(-.05, .31), (.02, .31), (.05, .28), (.05, .21), (.11, .20), (.14, .14), (.14, 0)]","(-.05, .43), (.02, .43), (.06, .39), (.06, .29), (.12, .27), (.17, .18), (.17, 0)]")
r("    for s, lat, fi, dd in ((290, 300,",'''    v += [fraisee(8.5, "six").T(M) for M in reps(CC, np.array([(x * 169.0, s) for x in (1, -1) for s in (LS[0] - 26, LS[1] + 26)]) * m, .055)] + [fraisee(8.5, "six", n=8).T(M) for M in reps(CC, np.array([(x * 184.0, s) for x in (1, -1) for s in (694.0, 1116.0)]) * m, 0)]
    for s, lat, fi, dd in ((290, 300,''')
r('"Vis apparentes : trappe, panneau droit, toit, coins et lampe", "Fait B39 ; vis du panneau droit [E]"','"Vis apparentes : trappe, panneau droit, toit et ses deux panneaux, coins, bande et lampe", "Fait B39 ; planches B et C ; vis du panneau droit [E]"')
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
