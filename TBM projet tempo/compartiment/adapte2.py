"""Tirant de porte telescopique, conforme a la video : pivot a s 60, crochet dans le tube du noeud, coulisse."""
import ast, re
S = "src/"
def lit(p): return open(S + p, encoding="utf-8").read()
def ecrit(p, t): ast.parse(t); open(S + p, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, k=1):
    assert t.count(a) == k, (t.count(a), a[:90]); return t.replace(a, b)
t = lit("pieces_capot.py"); i = t.index("def tirant_porte(c=1):"); j = t.index("def charniere(c):")
neuf = '''S_TIRANT, Y_TIRANT, FUT_TIRANT, REPLIE_TIRANT = 60.0, -2.0, 22.4, 23.4          # [V] pivot sur la porte ; longueurs du fut et du tirant replie, de l'axe au coude du crochet


def _tirant(c):
    """Geometrie du tirant : axe du pivot, direction rangee, angle, course, et passage du repere « porte ouverte » au repere range."""
    l0 = abscisse(S_TIRANT, y=Y_TIRANT); q = pt(S_TIRANT, l0, c, 1.42); o = tourne_porte(q, c, OUVERTURE_PORTE); F = np.array(ps(c * 20.62, 11.45, 64.42)); L = float(np.linalg.norm(F - o))
    s1 = S_TIRANT - REPLIE_TIRANT; d0 = norme(pt(s1, abscisse(s1, y=Y_TIRANT + .3), c, 1.55) - q)                               # direction rangee, vers l'avant le long de la porte
    w = tourne_porte(np.array([q, q + (F - o) / L]), c, -OUVERTURE_PORTE); d1 = norme(w[1] - w[0]); ax = norme(np.cross(d0, d1)); ang = math.degrees(math.acos(float(np.clip(d0 @ d1, -1, 1)))); course = L - REPLIE_TIRANT
    def range_(X):
        X = np.atleast_2d(tourne_porte(np.atleast_2d(np.asarray(X, float)), c, -OUVERTURE_PORTE)) - q; a = math.radians(-ang)
        X = X * math.cos(a) + np.cross(ax, X) * math.sin(a) + np.outer(X @ ax, ax) * (1 - math.cos(a)); return X + q - d0 * course
    return dict(q=q, ax=ax, d0=d0, ang=ang, L=L, course=course, F=F, u=(F - o) / L, range_=range_, n=normale(S_TIRANT, l0, c))


def tirant_porte(c=1):
    """Tirant telescopique de la porte, range le long du panneau quand elle est fermee : fut articule et tige coulissante.
    Rend le fut, la tige avec son crochet, sa goupille et sa cordelette, et la geometrie du mouvement."""
    T = _tirant(c); q, ax, d0 = T["q"], T["ax"], T["d0"]; M = repere(q, d0, ax); f = "alu_brut"
    fut = revolution([(.34, 0), (.34, .235), (FUT_TIRANT - .62, .235), (FUT_TIRANT - .58, .285), (FUT_TIRANT - .05, .285), (FUT_TIRANT, .255), (FUT_TIRANT, .195), (FUT_TIRANT - .4, .195)], 20, f, seuil=30).T(M)
    fut = fut + revolution([(-.24, 0), (-.24, .33), (.24, .33), (.24, 0)], 18, "acier_usine").T(repere(q, ax)) + tige(-.52, .52, .125, 10, "visserie").T(repere(q, ax)) + tige(-.30, .30, .05, 6, "visserie").T(repere(q + d0 * (FUT_TIRANT - .3), ax))
    G = np.array(ps(c * 21.03, 10.66, 64.72)); B = np.array(ps(c * 21.02, 10.70, 66.35)); P = coude([T["F"] - T["u"] * .55, T["F"], G, B], .42)
    p = balaye(P, .155, 12, "primaire_vert")                                                                                    # ce qui suit est trace porte ouverte ; crochet coude, entre dans le tube du noeud
    a = T["F"] - T["u"] * 1.05; b = T["F"] - T["u"] * 2.15; n = norme(np.cross(T["u"], (0, 0, 1.0))) * c; e = norme(np.cross(n, T["u"]))      # languette rivetee, cote arriere
    if e[2] > 0: e = -e
    m = (a + b) / 2 + e * .28; lg = bloc(enveloppe([(-.50, 0, .20), (.50, 0, .17)], 14), -.03, .03, .012, "inox", trous=()).T(repere(m, n, T["u"])) + revolution([(.03, .12), (.03, .10), (.09, .075), (.10, 0)], 10, "visserie").T(repere(m - T["u"] * -.32, n))
    p = p + lg; w = m - T["u"] * .50; g = np.array(ps(c * 20.75, 9.92, 66.05))                                                   # goupille sous le noeud, reliee par une cordelette
    p = p + tige(-.12, 1.42, .055, 8, "visserie").T(repere(g, (0, 1, 0))) + tore(0, .15, .03, 14, 6, "visserie").T(repere(g + np.array([0, -.25, 0]), (1, 0, 0)))
    p = p + balaye(souple([w, w + np.array([c * .25, .45, -.45]), w + np.array([c * .75, .30, -1.25]), w + np.array([c * 1.05, -1.0, -1.75]), np.array(ps(c * 21.95, 10.6, 66.4)), g + np.array([c * .5, -.35, .1]), g + np.array([0, -.38, 0])], .35), .034, 6, "inox")
    p.v = T["range_"](p.v); return fut, tige(FUT_TIRANT - T["course"] - 1.1, REPLIE_TIRANT - .30, .19, 16, "acier_usine").T(M) + p, T


def ferrures_tirant(c=1):
    """Chape rivetee a la porte et agrafe qui retient le tirant replie."""
    T = _tirant(c); q, ax, n = T["q"], T["ax"], T["n"]; p = None
    for k in (-.40, .40):
        x = bloc(enveloppe([(0, 0, .36), (1.24, 0, .30)], 14), -.045, .045, .015, "primaire_vert").T(repere(q + ax * k, ax, n)); p = x if p is None else p + x
    z = norme(np.cross(n, ax)); p = p + bloc(rect(1.7, 1.25, .2), -.05, .0, .012, "primaire_vert").T(repere(q + n * 1.24, -n, z)) + aux(bombee(.19, "visserie"), [(x_, y_) for x_ in (-.62, .62) for y_ in (-.42, .42)], .0).T(repere(q + n * 1.24, -n, z))
    m = q + T["d0"] * (REPLIE_TIRANT - 4.2); s_ = -3.85 - m[2]; l_ = abscisse(s_, y=float(m[1])); n = normale(s_, l_, c); z = T["d0"]; y = norme(np.cross(n, z))       # agrafe a ressort
    U = [(1.0, 0), (.30, 0), (.30, .66), (.315, 1.12), (.215, 1.52), (.42, 1.72)]; V_ = [(a - .045 if k_ else a, b + (.045 if k_ < 2 else 0)) for k_, (a, b) in enumerate(U)]
    for sg in (1, -1):                                                                                                          # deux lames pliees : (ecart, hauteur depuis la porte)
        C = [(sg * a, b) for a, b in U] + [(sg * a, b) for a, b in V_[::-1]]; p = p + bloc(C, -.25, .25, .0, "inox").T(repere(m + n * 1.24, z, -y))
    return p + bloc(rect(.7, 1.5, .1), -.03, .0, .01, "inox").T(repere(m + n * 1.24, -n, z)) + aux(bombee(.16, "visserie"), [(0, -.5), (0, .5)], .0).T(repere(m + n * 1.24, -n, z))


def crochet_tirant(c=1):
    """Embouchure du tube du noeud : bague verte ou s'engage le crochet du tirant, trou de goupille borde."""
    a, b = np.array(ps(c * 21.05, 10.64, 64.95)), np.array(ps(c * 21.0, 10.86, 70.9)); d = norme(b - a); p = revolution([(-.03, .19), (-.03, .56), (.02, .57), (.06, .55), (.9, .55), (.9, .19)], 24, "primaire_vert", ferme=True).T(repere(a, d))
    g = a + d * 1.10 + np.array([0, -.66, 0]); return p + revolution([(-.02, .07), (-.02, .16), (.05, .16), (.05, .07)], 14, "inox", ferme=True).T(repere(g, (0, 1, 0)))


'''
t = t[:i] + neuf + t[j:]; ecrit("pieces_capot.py", t)
t = lit("construire_moteur.py"); i = t.index("    p, q, ax, ang, L = P.tirant_porte(c);"); j = t.index('print("capot : %.1f s, %d objets"')
t = t[:i] + '''    p, t_, T_ = P.tirant_porte(c); q, ax, ang, L = T_["q"], T_["ax"], T_["ang"], T_["L"]
    pose(p, "TIRANT_" + nom, G, "Fût du tirant télescopique de la porte " + cote, "[V] cote gauche ; droite par symétrie [E]", LIB["PORTE_" + nom][1], "I", 1.0, "TIRANT_" + nom)
    pose(t_, "TIGE_" + nom, G, "Tige coulissante du tirant, son crochet, sa goupille et sa cordelette", "[V] cote gauche ; droite par symétrie [E]", LIB["PORTE_" + nom][1], "I", 1.0, "TIGE_" + nom)
    pose(P.ferrures_tirant(c), "FERRURE_TIRANT_" + nom, G, "Chape du tirant et agrafe de rangement, sur la porte " + cote, "[E]", LIB["PORTE_" + nom][1], "I", 1.0, "PORTE_" + nom)
    pose(P.crochet_tirant(c), "CROCHET_TIRANT_" + nom, G, "Embouchure du bâti où s'accroche le tirant de la porte " + cote, "[V]", (c * 8, 6, -50), "I", 1.0)
    TIR[c] = dict(pivot=list(map(float, q)), axe=list(map(float, ax)), angle=ang, longueur=L, direction=list(map(float, T_["d0"])), course=float(T_["course"]))
''' + t[j:]; ecrit("construire_moteur.py", t)
t = lit("articulations.py")
t = rem(t, '''plage=TIRANT, cote=n)
''', '''plage=TIRANT, cote=n)
        p = [a + b * 4 for a, b in zip(t["pivot"], t["direction"])]; out["TIGE_" + n] = dict(parent="TIRANT_" + n, repos=repere(p, t["direction"], t["axe"]), angle=0.0, course=t["course"], plage=TIRANT, cote=n)      # coulisse suivant Z local
'''); t = rem(t, "puis le tirant se deplie", "puis le tirant se deplie et s'allonge"); ecrit("articulations.py", t)
t = lit("finaliser_moteur.py"); a = '''    pilote(h, "rotation_euler", 2, "%.6f+%.6f*%s" % (z, math.radians(d["angle"]), lisse(*d["plage"])), "PORTE_GAUCHE" if d["cote"] == "G" else "PORTE_DROITE")
'''
t = rem(t, a, '''    prop = "PORTE_GAUCHE" if d["cote"] == "G" else "PORTE_DROITE"
    if d["angle"]:
        pilote(h, "rotation_euler", 2, "%.6f+%.6f*%s" % (z, math.radians(d["angle"]), lisse(*d["plage"])), prop)
    if d.get("course"):                                       # tige du tirant : glisse suivant son axe Z, exprime dans le repere de son parent
        k = (REPOS["AXE_" + d["parent"]].inverted() @ d["repos"]).to_3x3() @ Vector((0, 0, d["course"] * AR.IN))
        for i in range(3):
            pilote(h, "location", i, "%.6f%+.6f*%s" % (h.location[i], k[i], lisse(*d["plage"])), prop)
'''); ecrit("finaliser_moteur.py", t)
t = lit("exporter_moteur.py"); t = rem(t, 'math.radians(d["angle"]) * k, 4, "Z") @ R.inverted() @ M', 'math.radians(d["angle"]) * k, 4, "Z") @ Matrix.Translation((0, 0, d.get("course", 0) * .0254 * k)) @ R.inverted() @ M'); a = '''            anime(H2, "CAPOT_PORTE_" + c, lambda i, L=L, t=t: L @ Matrix.Rotation(math.radians(t["angle"]) * AR.lisse(*t["plage"], i), 4, "Z"))
'''
t = rem(t, a, a + '''            g = ART["TIGE_" + c]; L3 = t["repos"].inverted() @ g["repos"]; H3 = vide("TIGE_" + c, coll, H2, g["repos"], .1); groupe(["TIGE_" + c], "TIGE_%s_MESH" % c, coll, H3, g["repos"].inverted(), q, NIV_K)
            anime(H3, "CAPOT_PORTE_" + c, lambda i, L=L3, g=g: L @ Matrix.Translation((0, 0, g["course"] * .0254 * AR.lisse(*g["plage"], i))))
'''); ecrit("exporter_moteur.py", t)
t = lit("verifier_export_moteur.py"); t = rem(t, '"TIRANT_G", "TIRANT_D", "BOUCHON_HUILE"', '"TIRANT_G", "TIRANT_D", "TIGE_G", "TIGE_D", "BOUCHON_HUILE"'); t = rem(t, 't1 = g.sommets("TIRANT_%s_MESH" % c, image(100))[0] / IN', 't1 = g.sommets("TIGE_%s_MESH" % c, image(100))[0] / IN'); ecrit("verifier_export_moteur.py", t)
print("ok")
