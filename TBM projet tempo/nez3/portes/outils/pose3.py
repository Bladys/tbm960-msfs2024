# -*- coding: utf-8 -*-
"""Troisieme passe : semelles posees sur les facettes reelles de la face interne, joint rouge arriere bombe, vert de la charniere, etiquettes, motifs."""
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/portes/src/"
T = {}


def lis(f):
    T[f] = open(S + f, encoding="utf-8", newline="").read(); assert "\r\n" not in T[f], f


def r(f, a, b, n=1):
    assert T[f].count(a) == n, (f, T[f].count(a), a[:110]); T[f] = T[f].replace(a, b)


def entre(f, d, fin, b):
    t = T[f]; assert t.count(d) == 1, (f, t.count(d), d[:80]); i = t.index(d); j = t.index(fin, i); T[f] = t[:i] + b + t[j:]


C = "pieces_capot.py"; lis(C)
r(C, '''def raidisseurs(c=1):
''', '''_R_CREUX = (29.0, 32.0, 37.0, 42.0, 47.0, 53.0, 59.0, 65.0, 69.3, 74.5)                                        # stations de la face interne, comme dans interieurs()


def _facettes(s, l0, l1):
    """Aretes de la face interne a la station s : [(rang, longueur curviligne, profondeur sous la peau)]. Son maillage est large (4 in) : ce qu'on pose dessus suit ses facettes."""
    i = int(np.clip(np.searchsorted(_R_CREUX, s) - 1, 0, len(_R_CREUX) - 2)); t = (s - _R_CREUX[i]) / (_R_CREUX[i + 1] - _R_CREUX[i]); A, B = [np.asarray(_reduit(demi(min(_R_CREUX[k], S_FIN)), EP, 2), float)[:, :2] for k in (i, i + 1)]
    X = np.linspace(l0, l1, 140); P = np.array([pt(s, x, 1, EP)[:2] for x in X]); out = []
    for j, q in enumerate(A * (1 - t) + B * t):
        d = np.linalg.norm(P - q, axis=1); k = int(d.argmin())
        if 0 < k < len(X) - 1 and d[k] < .35: out.append((j, float(X[k]), EP + float((P[k] - q) @ normale(s, X[k], 1)[:2])))
    return out


def raidisseurs(c=1):
''')
r(C, '''        p = p + loft([[pt(av(l) + u, l, c, EP - .01 + z) for u, z in D] for l in [max(4.56, l0 - .30), l0 + .24] + L_], "composite_semelle", bouts=(True, True))
''', '''        F = [{j: (l, d) for j, l, d in _facettes(av(15.0) + u, 3.0, X[-1] + 1.5)} for u, _ in D]; G = sorted(set.intersection(*[set(q) for q in F])); G = [j for j in G if l0 + .6 < F[2][j][0] < X[-1] - .4]; La, Lb = max(4.56, l0 - .30), X[-1]

        def bord(l):
            """Profondeur de la facette au droit de l, entre deux aretes."""
            return [float(np.interp(l, [v[0] for v in sorted(q.values())], [v[1] for v in sorted(q.values())])) + (.0 if min(abs(l - v[0]) for v in q.values()) < .3 else .03) for q in F]
        p = p + loft([[pt(av(l) + u, l, c, d - .02 + z) for (u, z), d in zip(D, bord(l))] for l in [La]] + [[pt(av(F[k][j][0]) + u, F[k][j][0], c, F[k][j][1] - .02 + z) for k, (u, z) in enumerate(D)] for j in G] + [[pt(av(l) + u, l, c, d - .02 + z) for (u, z), d in zip(D, bord(l))] for l in [Lb]], "composite_semelle", bouts=(True, True))      # semelle parallele aux facettes, 0,04 in au-dessus
''')
r(C, "D = [(-w0, .0), (-w0, .055), (w / 2, .055), (w + w1, .055), (w + w1, .0)]", "D = [(-w0, .0), (-w0, .060), (w / 2, .060), (w + w1, .060), (w + w1, .0)]")
r(C, '''    v = "primaire_vert"; a, u = charniere(c)''', '''    v = "primaire_charniere"; a, u = charniere(c)''')
r(C, "(-3.15, .40), (-3.15, -.44)]", "(-3.35, .40), (-3.35, -.44)]")
r(C, "pene plat de 0,9 in rentre (1,2 in en deca du bord)", "pene plat de 0,85 in rentre (1,0 in en deca du bord)")
# joint rouge arriere : bombe, avec son sillon, contre le bord du panneau suivant
r(C, "for k in (-1.20, .12)], c, .62, .68, \"primaire_vert\")                          # aile qui porte le joint plat du montant arriere [V]", "for k in (-.80, .12)], c, .62, .68, \"primaire_vert\")                          # aile qui porte le joint du montant arriere et depasse de 0,14 in devant lui [V]")
r(C, "# bourrelet rouge : montant avant et seuil ; au montant arriere, joint plat de 0,9 in, son bord avant a 1,16 in du joint des panneaux (877, 854 : a = -72,4 a mi-hauteur) [V]", "# bourrelet rouge : montant avant et seuil ; au montant arriere, joint bombe de 0,58 in et son sillon aux deux tiers, contre le bord du panneau suivant (877 : 43 a 46 px, 865 : 0,50 a 0,54 in) [V]")
r(C, "for k, d in ((-1.16, .63), (-1.16, .37), (-1.06, .275), (-.36, .275), (-.26, .37), (-.26, .63))] for l in D]", "for k, d in ((-.66, .63), (-.66, .40), (-.61, .285), (-.51, .222), (-.37, .215), (-.28, .250), (-.245, .305), (-.21, .262), (-.14, .252), (-.09, .295), (-.075, .40), (-.075, .63))] for l in D]")
r(C, "abscisse(69.4, x=3.0), 26); r_ = r_ + loft(", "abscisse(69.4, x=3.0), 24); r_ = r_ + loft(")
r(C, "bloc([(-.01, -.045), (.62, -.045), (.62, -.10), (.76, -.10), (.76, .045), (-.01, .045)]", "bloc([(-.01, -.036), (.42, -.036), (.42, -.09), (.53, -.09), (.53, .036), (-.01, .036)]"); r(C, "T(M_ @ tra(.66, .0, 0))", "T(M_ @ tra(.47, .0, 0))")

A = "pieces_alentour.py"; lis(A); t = T[A]; i = t.index("def longeron():"); j = t.index("\ndef ", i + 5); z = t[i:j]; print("vert dans longeron :", z.count('"primaire_vert"')); T[A] = t[:i] + z.replace('"primaire_vert"', '"primaire_charniere"') + t[j:]

F = "finitions.py"; lis(F); a = '    "composite_semelle": ((.0640, .0540, .0425), .52, 0, .14, .08, ((.12, .10, .08), .2), .14, "composite tissé, semelle de raidisseur"),\n'
r(F, a, a + '    "primaire_charniere": ((.375, .455, .285), .47, 0, .05, .06, ((.55, .56, .54), .35), .16, "aluminium, primaire vert jaune des charnières"),\n')
for G in ("cuire_moteur.py", "cuisson.py"):
    lis(G); a = "\n\n\ndef gpu():"; r(G, a, '\nARRONDI["composite_semelle"] = .03; GRAIN["composite_semelle"] = ("toile", .10, .0040); GRAIN["primaire_charniere"] = GRAIN["primaire_vert"]      # semelles tissees et charnieres des portes' + a)

D = "decors.py"; lis(D)
r(D, "s=45.5, u=7.6, l=3.3, h=2.1, rug=.40", "s=46.9, u=5.87, l=3.55, h=2.35, rug=.40"); r(D, 's=55.3, u=7.9, l=2.3, h=2.9, forme="goutte"', 's=58.0, u=5.68, l=1.42, h=2.30, forme="goutte"')
entre(D, "    def placard_huiles(d):", "    def plaque_eec(d):", '''    def placard_huiles(d):
        """Huiles approuvees, avec leurs cases ; huit lignes lues sur la video (865, 906), la deuxieme et les cases a la limite de la nettete."""
        im = toile(d, blanc); dr = ImageDraw.Draw(im); q = PPP * E; gris = (70, 72, 74, 255); cadre(dr, d, gris, .085, .07, .014); ecrit(dr, d["l"] / 2, .30, "OILS", f(A, .25), noir); dr.line((.09 * q, .52 * q, (d["l"] - .09) * q, .52 * q), fill=gris, width=round(.014 * q))
        for i, t in enumerate(("AEROSHELL 560", "EXXON 2380 OR ESSO 2380 OR BPTO 2380", "MOBIL JET OIL II", "MOBIL JET OIL 254", "AEROSHELL TURBINE OIL 500", "ROYCO TURBINE OIL 500", "CASTROL 5000", "TURBONYCOIL 600")):
            y = .655 + .203 * i; dr.rectangle((.20 * q, (y - .045) * q, .29 * q, (y + .045) * q), outline=gris, fill=noir if i == 0 else None, width=round(.010 * q)); ecrit(dr, .38, y, t, f(A, .133), noir, "lm")
        return im

    def placard_capacite(d):
        """Pastille « Oil system capacity 12 l 12.7 qt » : cercle fin, longue fleche vers la charniere [V] (865, 877)."""
        im = toile(d, blanc); dr = ImageDraw.Draw(im); q = PPP * E; c = d["l"] / 2; r = c - .075; dr.ellipse(((c - r) * q, (c - r) * q, (c + r) * q, (c + r) * q), outline=noir, width=round(.014 * q))
        for i, t in enumerate(("Oil system", "capacity", "12 l", "12.7 qt")):
            ecrit(dr, c, .335 + .245 * i, t, f(B, .205), noir)
        dr.line((c * q, 1.50 * q, c * q, 1.86 * q), fill=noir, width=round(.050 * q)); dr.polygon([((c - .095) * q, 1.82 * q), ((c + .095) * q, 1.82 * q), (c * q, 2.10 * q)], fill=noir); return im

''')
for f in T: open(S + f, "w", encoding="utf-8", newline="").write(T[f])
print("pose 3 faite", list(T))
