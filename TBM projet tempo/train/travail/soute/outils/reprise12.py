p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
i=s.index("def seuil():"); j=s.index("# ================================================================== ventre\n")
s=s[:i]+'''def seuil():
    """Traverse blanche du bord avant de l'ouverture, posee sur le capot juste devant le bord : les trappes fermees arrivent a a -45,11.
    Le joint est en marche : il porte sur le bord replie du capot (0,28 au-dessus de la peau) puis sur sa tole interieure (0,15)."""
    X = np.array([-5.75, -4.0, -2.0, 0, 2.0, 4.0, 5.75]); a0 = -45.00; q = [(0, .43), (.52, .43), (.52, .515), (.13, .515), (.09, .55), (.09, 1.23), (.12, 1.265), (.42, 1.265), (.42, 1.33), (.03, 1.33), (0, 1.30)]; S = [[(x, y_peau(x, -44.8) + h, a0 + d) for d, h in q] for x in X]; p = anneaux(S, BLANC)
    S = [[(x, y_peau(x, -44.8) + h, a0 + d) for d, h in ((.02, .292), (.12, .292), (.14, .162), (.46, .162), (.46, .46), (.02, .46))] for x in X]; p = p + anneaux(S, CAOUT)
    for x in np.linspace(-5.0, 5.0, 6): p = p + vis_croix(.14, .03, VISS).T(repere((x, y_peau(x, -44.8) + .89, a0), (0, 0, -1), (1, 0, 0)) @ rot("Z", 47 * x))
    return p


'''+s[j:]
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
