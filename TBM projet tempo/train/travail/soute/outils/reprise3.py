p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def bloc_(debut,fin,neuf):
    global s
    i=s.index(debut); j=s.index(fin,i+1); s=s[:i]+neuf+s[j:]
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:90]))
    s=s.replace(a,b)
r("d = norm = norme(b - a); f =","d = norme(b - a); f =")
# ---- ventre : echancrures devant les charnieres, bord replie moins haut sur les cotes
bloc_("def _contour_ouverture():","def ventre():",'''def _contour_ouverture():
    """Bord de l'ouverture du ventre, de l'avant gauche a l'avant droit, puis le point correspondant du bord exterieur ; nc = points de chaque cote. Echancrure de 0,2 devant la charniere arriere des trappes [P]."""
    a9 = K.A_PUITS_AR; x9 = K.paroi_puits(-90.0); q0, q1 = (K.A_AVANT + f * (K.A_ARRIERE - K.A_AVANT) for f in K.CHARNIERES[2]); L = [(A0V, 0), (-79.3, 0), (q0 + .26, 0), (q0 + .10, .20), ((q0 + q1) / 2, .20), (q1 - .10, .20), (q1 - .26, 0), (-87.6, 0), (-89.3, 0), (a9 + RV, 0)]
    C = [(K.paroi_puits(a) + d, a) for a, d in L]; E = [(XV, a) for a in np.linspace(A0V, -93.4, len(L))]
    for i, t in enumerate((18, 36, 54, 72)): t = math.radians(t); C.append((x9 - RV + RV * math.cos(t), a9 + RV - RV * math.sin(t))); E.append([(XV, -95.2), (XV, A1V), (12.9, A1V), (10.6, A1V)][i])
    for x, xe in zip((x9 - RV, 4.4, 2.8, 1.4), (8.4, 6.0, 3.9, 1.9)): C.append((x, a9)); E.append((xe, A1V))
    C.append((0.0, a9)); E.append((0.0, A1V)); C += [(-x, a) for x, a in C[-2::-1]]; E += [(-x, a) for x, a in E[-2::-1]]; return np.array(C), np.array(E), len(L)


''')
r("C, E = _contour_ouverture(); n = len(C);","C, E, nc = _contour_ouverture(); n = len(C);")
r("N[0] = (1, 0); N[-1] = (-1, 0);","N[:nc] = (1, 0); N[-nc:] = (-1, 0);")
r("R = [(.035, .012), (.008, .045), (0, .09), (0, .27), (.02, .29), (.08, .29), (.10, .27)]; k = len(R)                                  # bord replie : (retrait dans le plan, hauteur)",
  "R = [(.035, .012), (.008, .045), (0, .09), (0, .18), (.02, .20), (.08, .20), (.10, .18)]; k = len(R)                                  # bord replie : (retrait dans le plan, hauteur) ; 0,09 de plus au bord arriere, ou aucune corniere ne passe")
r("for q, h in R: x, a = C[t] + q * N[t]; a = min(a, A0V) if t in (0, n - 1) else a; V.append(v_(x, y_peau(x, a) + h, a))",
  "for q, h in R: x, a = C[t] + q * N[t]; a = min(a, A0V) if t in (0, n - 1) else a; V.append(v_(x, y_peau(x, a) + h + (.09 * float(np.interp(-C[t, 1], [91.0, 91.6], [0, 1])) if h > .1 else 0), a))")
# ---- purge : tours plus legers, bouton
r("T = courbe([tuple(q) for q in C], 2, False); p = p + balaye([point_peau(x, a, .004) for x, a in T], .055, 6, MASTIC, aplat=(.45, 1.0, (0, 1, 0)))",
  "p = p + balaye([point_peau(x, a, .004) for x, a in courbe([tuple(q) for q in C], 2, False)], .055, 5, MASTIC, aplat=(.45, 1.0, (0, 1, 0)))")
r("(.0, .865), (-.36, .84), (-.36, 0)], 28, NOIR, seuil=40).T(Mp)","(.0, .865), (-.36, .84), (-.36, 0)], 24, NOIR, seuil=40).T(Mp)")
r('''(.085, .27), (.06, .245), (-.02, .235), (-.02, 0)], 28, "peinture_blanche").T(Mp) + revolution([(-.05, 0), (-.05, .19), (.045, .19), (.065, .165), (.065, 0)], 16, "gris_boitier").T(Mp)''',
  '''(.085, .27), (.06, .245), (-.02, .235), (-.02, 0)], 24, "peinture_blanche").T(Mp)''')
bloc_("def drains():","def vis_ventre():",'''def drains():
    """Bouton noir en champignon au centre de la purge, et petit tube derriere le panneau : vus de profil sous un TBM 960 (F-HAHF) [P], et a la meme place d'en dessous [V]. Tailles [E]."""
    p = revolution([(-.05, 0), (-.05, .10), (.09, .10), (.13, .235), (.155, .272), (.20, .28), (.255, .25), (.30, .16), (.31, 0)], 16, "acier_phosphate", seuil=50).T(sur_peau(*PURGE, .022)); M = sur_peau(9.85, -92.57)
    p = p + revolution([(-.10, .085), (-.10, .13), (.36, .13), (.375, .115), (.375, .095), (.36, .085)], 14, "acier_phosphate", ferme=True).T(M @ rot("X", -14)) + revolution([(.03, 0), (.03, .10), (.05, .10), (.05, 0)], 14, NOIR).T(M @ rot("X", -14))
    return p + revolution([(-.05, 0), (-.05, .27), (.015, .27), (.04, .235), (.06, .16), (.06, 0)], 14, CAOUT, seuil=50).T(M)


''')
r("P.append(vis_croix(r, .03).T(sur_peau(x, a, d) @ rot(\"Z\", 53 * x + 29 * a)))","P.append(vis_croix(r, .03, n=8).T(sur_peau(x, a, d) @ rot(\"Z\", 53 * x + 29 * a)))")
r("pose(c * (K.paroi_puits(a) + .45), a)","pose(c * (K.paroi_puits(a) + (.62 if -85.5 < a < -81.2 else .45)), a)")
r('''
    P.append(revolution([(-.03, 0), (-.03, .13), (.012, .13), (.012, 0)], 12, NOIR).T(sur_peau(9.60, -92.62))); return somme(P)''','''
    return somme(P)''')
r("le long de l'ouverture, du joint avant et du panneau ; petit trou rond noir [V].","le long de l'ouverture, du joint avant et du panneau [V].")
# ---- visserie : pas de rivets caches sous la semelle du support du verin
r("    for u, v, w in Q: P += [r.T(MPD @ tra(u, v, w)), r.T(SYM @ MPD @ tra(u, v, w))]\n","    for u, v, w in Q:\n        if not (77.0 < u < 83.0 and -22.1 < v < -16.7) and not (86 < u < 88 and -18.9 < v < -13.2): P.append(r.T(MPD @ tra(u, v, w)))                    # place de la semelle du support du verin et de la platine des raccords\n        P.append(r.T(SYM @ MPD @ tra(u, v, w)))\n")
# ---- liste
bloc_("def pieces():","    return [",'''def pieces():
    d = lambda p, nom, lib, ref, ecl, **k: dict(p=propre(p), nom=nom, os_="FIXE", libelle=lib, ref=ref, eclate=ecl, atlas="S", **k)
''')
r('''"Panneau derrière la cloison pare-feu, autour de l'ouverture du puits, et son liseré clair", "[V] ; bas suivant la cloison"''','''"Panneau derrière la cloison pare-feu, autour de l'ouverture du puits", "[V] ; contour suivant la cloison"''')
r('''"Jambes blanches vissées de l'encadrement de l'ouverture", "[V] ; tracé [E]"''','''"Encadrement de l'ouverture : cornière rivée et liseré clair du bord supérieur", "[V] liseré ; cornière [E]"''')
r('''"Grosse gaine en silicone orange, bouche ouverte vers le bas, avec son collier et son embout métallique", "[V] ; diamètre et place réduits, embout [E]", (5, 8, 5), densite=1.0),
''','''"Grosse gaine en silicone orange, bouche ouverte vers l'arrière, avec son collier et son embout métallique", "[V] ; diamètre et place réduits, embout [E]", (5, 8, 5), densite=1.0),
        d(cable_gaine(), "PUITS_CABLE", "Petit câble clair et son embout, sous la gaine", "[V] ; profondeur et attaches [E]", (6, 3, 6), densite=1.2, niv=2),
''')
r('''"Trois petits tuyaux de drain sous le ventre", "[V] ; places [E]"''','''"Bouton de purge et petit tube sous le ventre", "[P] TBM 960 ; tailles [E]"''')
r('"[P] ; étendue de la membrane [E]"','"[P] ; forme allongée pour le débattement du tube [E]"')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
