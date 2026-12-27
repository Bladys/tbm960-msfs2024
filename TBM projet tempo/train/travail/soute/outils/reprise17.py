p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
i=s.index("def seuil():"); j=s.index("# ================================================================== ventre\n")
s=s[:i]+'''def seuil():
    """Traverse blanche du bord avant de l'ouverture, juste devant le bord : les trappes fermees arrivent a K.A_AVANT - 0,06.
    Son joint porte sur le bord replie du capot (0,28 au-dessus de la peau) ; l'aile passe au-dessus des ecrous des fixations du capot (0,50)."""
    X = np.array([-5.75, -4.0, -2.0, 0, 2.0, 4.0, 5.75]); a0, am = K.A_AVANT + .05, K.A_AVANT + .25; S = lambda q: [[(x, y_peau(x, am) + h, a0 + d) for d, h in q] for x in X]
    p = anneaux(S([(0, .52), (.52, .52), (.52, .605), (.13, .605), (.09, .64), (.09, 1.32), (.12, 1.355), (.42, 1.355), (.42, 1.42), (.03, 1.42), (0, 1.39)]), BLANC) + anneaux(S([(.02, .292), (.12, .292), (.12, .55), (.02, .55)]), CAOUT)
    for x in np.linspace(-5.0, 5.0, 6): p = p + vis_croix(.14, .03, VISS).T(repere((x, y_peau(x, am) + .98, a0), (0, 0, -1), (1, 0, 0)) @ rot("Z", 47 * x))
    return p


'''+s[j:]
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
