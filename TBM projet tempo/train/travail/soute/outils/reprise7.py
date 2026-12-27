p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
def bloc_(debut,fin,neuf):
    global s
    i=s.index(debut); j=s.index(fin,i+1); s=s[:i]+neuf+s[j:]
bloc_("def feston(","def joint_lace():",'''def feston(r=.062):
    """Une maille du lacage : boucle en V arrondi, pointe vers -v ; les deux brins passent sous la maille suivante. Peinte comme les matelas [V]."""
    return balaye([(-.250, .21, -.03), (-.225, -.08, .060), (-.095, -.37, .108), (.095, -.37, .108), (.225, -.08, .060), (.250, .21, -.03)], r, 4, KAKI, aplat=(1.35, .8, (0, 0, 1)))


''')
r("def rivet(r=.085, h=.035, fin=KAKI, n=8)","def rivet(r=.085, h=.035, fin=KAKI, n=7)")
r("X = np.array([-5.75, -4.6, -3.0, -1.5, 0, 1.5, 3.0, 4.6, 5.75]); a0 = -45.00","X = np.array([-5.75, -4.0, -2.0, 0, 2.0, 4.0, 5.75]); a0 = -45.00")
r("((xd, d0, .345, -83.3), (xd, d0, .345, -87.9), (xg, d1, .43, -80.9), (xg, d1, .43, -86.0))","((xd, d0, .345, -84.6), (xg, d1, .43, -80.9), (xg, d1, .43, -86.0))")
r("for x, a in courbe([tuple(q) for q in C], 2, False)], .055, 5, MASTIC","for x, a in C], .055, 5, MASTIC")
r("for s in (-.95, -.05, .5, 1.0, 1.5, 2.0, L - .10): c, t","for s in (-.95, 0, .48, .95, 1.43, 1.90, 2.38, L - .20, L - .08): c, t")
r("for s in (1.25, .5, -.25): c, t","for s in (1.7, .8, -.25): c, t")
r("p = p + revolution([(-.24, G_R - .04), (-.24, G_R + .05), (-.20, G_R + .08), (.20, G_R + .08), (.24, G_R + .05), (.24, G_R - .04)], 30","p = p + revolution([(-.24, G_R - .04), (-.24, G_R + .05), (-.21, G_R + .08), (.21, G_R + .08), (.24, G_R + .05), (.24, G_R - .04)], 28")
r("for k in range(6): p = p + six_pans(.25, .15, fin=VISS).T(B @ rot(\"Z\", 60 * k + 30)","for k in range(4): p = p + six_pans(.25, .15, fin=VISS).T(B @ rot(\"Z\", 90 * k + 45)")
r("revolution([(-.17, 0), (-.12, .12), (0, .17), (.12, .12), (.17, 0)], 10, VISS, seuil=60)","revolution([(-.17, 0), (-.147, .085), (-.085, .147), (0, .17), (.085, .147), (.147, .085), (.17, 0)], 10, VISS, seuil=60)")
r("    d = lambda p, nom, lib, ref, ecl, **k: dict(p=propre(p), nom=nom, os_=\"FIXE\", libelle=lib, ref=ref, eclate=ecl, atlas=\"S\", **k)\n",
  "    d = lambda p, nom, lib, ref, ecl, angle=35.0, **k: dict(p=lisse(propre(p), angle), nom=nom, os_=\"FIXE\", libelle=lib, ref=ref, eclate=ecl, atlas=\"S\", **k)\n")
r('"PUITS_JOINT_LACE", "Joint transversal lacé entre les deux matelas du caisson", "[V] paroi droite ; plafond et gauche [E]", (0, 10, -9), densite=1.2, niv=2)','"PUITS_JOINT_LACE", "Joint transversal lacé entre les deux matelas du caisson", "[V] paroi droite ; plafond et gauche [E]", (0, 10, -9), 95, densite=1.2, niv=2)')
r('"[V] à droite ; [E] à gauche", (0, 3, -9), densite=.8, niv=2)','"[V] à droite ; [E] à gauche", (0, 3, -9), 60, densite=.8, niv=2)')
r('"[V] ; profondeur et attaches [E]", (6, 3, 6), densite=1.2, niv=2)','"[V] ; profondeur et attaches [E]", (6, 3, 6), 62, densite=1.2, niv=2)')
r('"[P] [V]", (-6, 3, -11), densite=1.1)','"[P] [V]", (-6, 3, -11), 40, densite=1.1)')
r('"[P] ; profondeur et attache [E]", (-4, 6, 3), densite=1.1, niv=3)','"[P] ; profondeur et attache [E]", (-4, 6, 3), 40, densite=1.1, niv=3)')
r('"[V]", (-5, 1, -3), densite=1.0, niv=1)','"[V]", (-5, 1, -3), 62, densite=1.0, niv=1)')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
