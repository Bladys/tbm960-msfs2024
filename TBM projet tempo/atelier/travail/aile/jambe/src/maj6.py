# anneau cale, trajet du flexible devant la fourche, bagues, libelles
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
r("PATTE, LEVIER, MV.ANNEAU, MV.T_ANNEAU)]","PATTE, LEVIER, MV.GUIDE, MV.AXE_GUIDE, MV.R_GUIDE, MV.L_GUIDE)]")
i=s.index("        A, t = MV.ANNEAU * P(-1, 1, 1), norme(MV.T_ANNEAU * P(-1, 1, 1));"); j=s.index("        L_ = coude(LEVIER, .5, 20);",i)
s=s[:i]+'''        A, t = MV.GUIDE * P(-1, 1, 1), norme(MV.AXE_GUIDE * P(-1, 1, 1)); (ri, re), l = MV.R_GUIDE, MV.L_GUIDE / 2
        for q in (2.72, 3.00, 3.24): f = union(f, capsule(P(-2.12 + .37 * q - .02, q, .06), P(-1.62, q, .44), .20, .15), r=.10)
        f = union(moins(f, cylindre(A - t, A + t, ri, .01)), moins(cylindre(A - t * l, A + t * l, re, .04), cylindre(A - t, A + t, ri, .01), r=.03), r=.07)
'''+s[j:]
r("(-3.5, -.95, -2.8), (2.3, 5.95, 1.5), \"JAMBE_COMPAS_HAUT\"","(-3.5, -.95, -2.8), (2.3, 5.95, 1.75), \"JAMBE_COMPAS_HAUT\"")
i=s.index("def _chemin_fourche():"); j=s.index("def p_flexible_bas():",i)
s=s[:i]+'''def _chemin_fourche():
    """du collier P au raccord du frein, devant la fourche [M] photo Daher b (visee) et AOPA de face (cote u)"""
    e = lambda u, h, d: P(u, h + HE, d); R = loc(G.RACCORD_FREIN); t = norme(MV.T_PINCE); bas = [e(4.09, 5.3, 3.72), e(4.10, 3.9, 3.95)] if R[1] - HE < 3.4 else []
    return np.array([MV.PINCE - t * .10, MV.PINCE + t * .35, e(3.60, 10.95, 3.26), e(3.80, 9.9, 3.11), e(3.98, 8.4, 3.10), e(4.06, 6.8, 3.36)] + bas + [R + P(0, 1.35, -.10), R + P(0, .75, -.02), R])


'''+s[j:]
i=s.index("def p_bagues():"); j=s.index("# ================================================================== 6. compas : pieces",i)
s=s[:i]+'''def p_bagues():
    """bagues bleue et jaune et plaquette marquee du flexible [M] hauteurs : photo Daher b"""
    Q = souple(_chemin_fourche(), .15); q = Piece()
    for h, fin, l, ep in ((6.57, "silicone_bleu", .30, .02), (6.18, "jaune_vif", .44, .018), (5.86, "alu_brosse", .17, .03)): i = int(np.argmin(np.abs(Q[:, 1] - (h + HE)))); q = q + bague(Q[i], norme(Q[i + 1] - Q[i - 1]), .225, l, fin, 14, ep, .006)
    return q


'''+s[j:]
r('q = bague(A, t, .245, .46, "caoutchouc_noir", 18, .085, .025) + bague(A, t, .30, .24, "inox", 18, .06)','q = bague(A, t, .245, .70, "caoutchouc_noir", 18, .125, .035) + bague(A, t, .345, .28, "inox", 18, .05)')
r('"Boîtier du contacteur avion au sol et son embase", "[M] AOPA de face ; [E] profondeur, forme arrière"','"Équerre du contacteur avion au sol, vissée derrière le fût", "[M] AVEX arrière, AOPA de face ; [E] position avant-arrière à .4 in près"')
r('"Poussoir du contacteur, touché par le levier du compas quand l\'amortisseur est détendu", "[P] photo Daher e ; [E] détail"','"Contacteur avion au sol : le levier du compas touche son poussoir quand l\'amortisseur est détendu", "[P] photos Daher b et e, AVEX arrière ; [E] détail"')
r('"[P] photo Daher b ; [E] trajet au-dessus de la fenêtre"','"[M] photo Daher b ; [E] trajet au-dessus de la fenêtre"')
r('"Bagues bleue et jaune et bride du flexible", "[P] photo Daher b ; [E] bride"','"Bagues bleue et jaune du flexible et sa plaquette", "[M] photo Daher b"')
r('"[M] photo Daher b ; [P] photo Daher e ; [E] levier"','"[M] photo Daher b ; [P] levier : photo Daher e"')
r('"Flexible de frein le long de la fourche et son embout serti", "[P] photo Daher b"','"Flexible de frein devant la fourche et son embout serti", "[M] photo Daher b"')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
