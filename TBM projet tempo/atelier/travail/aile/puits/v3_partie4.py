# -*- coding: utf-8 -*-
"""col arriere de la porte basse parallele a l'ouverture, bande noire sous la levre du joint des deux portes"""
p = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits/essai_puits.py"; s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
rep("[(49.36, -151.93), (XH, -152.32), (XH, -163.95), (49.6, -164.02)] + L[i + 2:], float)", "[(49.36, -151.93), (XH, -152.32), (XH, -164.27), (48.54, -164.12), (47.28, -163.50)] + L[i + 4:], float)")
rep("m = (P[:, 0] < 49.0) & (r > 9.5);", "m = (P[:, 0] < 49.0) & (r > 9.5) & (r < 10.4);")
i = s.index("def p_joints():"); j = s.index("DOUBLEUR = [", i); s = s[:i] + '''def p_joints():
    """filet noir en saillie sur le chant ; le haut de la porte basse, cache sous la levre, porte une bande noire : le joint entre les deux portes est un trait noir plus epais que les autres [M] vue officielle en vol"""
    P = [(-.012, -.034), (.016, -.021), (-.012, -.008)]; k = dict(ferme=False, boucle=False); C = contour_basse(); v = C[C[:, 0] < -50.2][:, 1]; v = lin(v.min(), v.max(), 9); v[[0, -1]] += (.03, -.03)
    bande = T.moulure(G.PEAU, np.stack([np.full(9, -50.38), v], 1), [(.108, .010), (0, -.088), (-.28, -.088)], "joint_noir", bord=(1.9, 1.9), **k)
    return garde_sens(T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)).T(J_)), garde_sens((T.moulure(G.PEAU, _sans_haut(C, 50.24)[1], P, "joint_noir", bord=(1.9, 1.9), **k) + bande).T(B_))


''' + s[j:]
open(p, "w", encoding="utf-8").write(s); print("ok partie 4")
