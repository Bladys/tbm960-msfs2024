R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/src/fuselage/"
def patch(f, L):
    b = open(R + f, "rb").read(); crlf = b"\r\n" in b; s = b.decode("utf-8").replace("\r\n", "\n")
    for a, n in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, n)
    open(R + f, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8")); print(f, len(L), "remplacements")

patch("pieces_fus_vitrage.py", [
# joint des hublots : sens des faces
("""    k, c = tour_hublot(nom); return bandes(anneau(k, c, JOINT_H, ["joint_noir", GRIS, "joint_noir"]), 3, (0, 1), len(c))
""",
"""    k, c = tour_hublot(nom); p = bandes(anneau(k, c, JOINT_H, ["joint_noir", GRIS, "joint_noir"]), 3, (0, 1), len(c)); V = p.v; f = p.f[0]
    if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ k.normale(c[:1])[0] < 0: p.f, p.uv = [tuple(q[::-1]) for q in p.f], [u[::-1] for u in p.uv]          # objet ouvert, sens garde tel quel : la face noire regarde dehors et la tranche grise regarde la glace, sinon le joint ne se voit pas du dehors et le chant vert de la peau se voit du dedans
    return p
"""),
# glace droite : l'embrasure touche le dos du joint
("""tete = np.stack([np.stack([-.05 * un, -.10 * un], 1), np.stack([-.11 * un, -.37 * un], 1), np.stack([-lev, -.50 * un], 1)], 1); suite""",
"""tete = np.stack([np.stack([-.03 * un, -.042 * un], 1), np.stack([-.11 * un, -.37 * un], 1), np.stack([-lev, -.50 * un], 1)], 1); suite"""),
# montant du pare-brise
("""    for e, d in ((w - .08, 0 * a - .11), (w + .10, 0 * a - .56), (w + .16, 0 * a - .62),""",
"""    for e, d in ((w - .06, 0 * a - .07), (w + .15, 0 * a - .355), (w + .155, 0 * a - .56), (w + .17, 0 * a - .62),"""),
("""np.stack([np.roll(R, -1, 1), np.repeat(a[:, None], 12, 1)], 2), np.roll(H, -1, 1), [CREME] * 9 + [NOIR, CREME, NOIR], ferme=False)      # premier point decale : les deux bouts sont clairs""",
"""np.stack([np.roll(R, -2, 1), np.repeat(a[:, None], 14, 1)], 2), np.roll(H, -2, 1), [CREME] * 9 + [NOIR, NOIR, CREME, NOIR, NOIR], ferme=False)      # deux premiers points decales : les deux bouts sont clairs ; la tranche noire touche le dos du joint de la glace, plus de lisere vert entre les deux"""),
])

patch("pieces_fus_cabine.py", [
("""    for G in L: p += feuille(G, G + [.5, 0, 0], "garniture_noire")
    return p""",
"""    for G in L: p += feuille(G, G + [.5, 0, 0], "garniture_noire")
    R_ = (YP + .02, -12.5, -9.0, -5.0, -1.0, 2.0, 4.5); G = np.array([[(_peau_x(v, -113.45, 1, d), v, -113.50) for d in (-2.66, -1.6, -.64)] for v in R_]); p += feuille(G, G + [0, 0, .12], "garniture_noire")          # retour en travers, du panneau vers la peau, devant le montant avant de la porte pilote
    A = (-113.40, -115.5, -117.7); G = np.array([[(_peau_x(YP - .3, a, 1, -2.0) - .25, YP + .05, a) for a in A]] + [[(_peau_x(v, a, 1, -1.25), v, a) for a in A] for v in (YP + .05, -14.0, -12.35)]); p += feuille(G, G + np.array([[[0, -.04, 0]], [[.10, -.04, 0]], [[.10, 0, 0]], [[.10, 0, 0]]]), "garniture_noire")          # bas du meme montant : du bord du plancher au seuil de la porte
    k, c = F.contour("pilote"); q = k.point(c); q = q[(q[:, 2] < -137.5) & (q[:, 1] < 12.4)]; q = q[np.argsort(q[:, 1])]; G = np.array([[(_peau_x(v, a, 1, -.25), v, a) for a in np.linspace(float(np.interp(v, q[:, 1], q[:, 2])) - (.55 if v < -1 else .40), -147.4, 3)] for v in (-4.0, -2.5, -1.0, 1.0, 3.0, 5.0, 7.0, 9.0, 10.4, 11.4)]); p += feuille(G, G + [.08, 0, 0], "garniture_noire")          # doublure mince contre la peau, derriere l'encadrement de la porte : le vert se voyait sous l'habillage du montant arriere
    return p"""),
# soute : plancher sous la paroi ; marche jusque sous le plancher de la cabine
("""    w = lambda a: _peau_x(YP + 5.8, a, 1, -2.0); A = [244.0,""", """    w = lambda a: _peau_x(YP + 5.8, a, 1, -1.65); A = [244.0,"""),
("""X.bloc(rc(2 * w, 6.38, .05), 0, .16, .03, "moquette").T(X.repere((0, YP + 3.22, -244.12), (0, 0, 1), (1, 0, 0)))""",
"""X.bloc(rc(2 * w, 6.56, .05), 0, .16, .03, "moquette").T(X.repere((0, YP + 3.13, -244.12), (0, 0, 1), (1, 0, 0)))"""),
])
