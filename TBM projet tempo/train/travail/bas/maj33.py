p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
# ------------------------------------------------ usinages exacts
r('def coulee(L, nom, fin="train_blanc", M=None, pas=.045, zones=(), nettes=True, plaques=(), soin=(), force=.006, biais=None):\n    """Piece de fonderie en un ou plusieurs volumes : [(champ, lo, hi, triangles)]. Chaque volume a sa boite et son budget ; plaques : [(Piece, champ)] ajoutees telles quelles. Aretes usinees nettes.\n',
  '''def _taille(V, F, outils):
    """Retire d'un maillage ferme les outils d'usinage, Pieces fermees : cercles et chanfreins exacts, poses apres la reduction."""
    T = []
    for v, t in [(V, F)] + [_triangles(q) for q in outils]:
        me = bpy.data.meshes.new("u"); me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(t).tolist()); o = bpy.data.objects.new("u", me); bpy.context.scene.collection.objects.link(o); T.append(o)
    booleen(T[0], T[1:]); jette(*T[1:]); me = T[0].data; me.calc_loop_triangles(); A = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", A); B = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", B); jette(T[0]); return A.reshape(-1, 3), B.reshape(-1, 3).astype(np.int64)


def foret(profil, M, n):
    """Usinage de revolution : profil [(z, rayon)] ferme par l'axe Z du repere M. Rend (Piece, champ)."""
    return revolution(profil, n, "train_blanc").T(M), tourne(profil, M)


def poche(c, M, fond, g, ch=.02, bas=.03, haut=.60):
    """Usinage d'une poche : contour c du plan XY de M, fond plat a z = fond, ouverte vers +z a travers la surface g = 0 ; pan coupe au pied, chanfrein du bord qui suit la surface. Rend (Piece, champ)."""
    M = np.array(M, float); C = [tuple(q) for q in c]; C = C if aire(C) > 0 else C[::-1]; n = len(C); I = np.linalg.inv(M); pol = fd._polygone(C); Z = fond + np.linspace(0, haut, 121)

    def leve(D, cible):                                                                               # hauteur ou la surface decalee de cible passe au-dessus de chaque point
        H = np.stack([g(np.c_[np.array(D), np.full(n, z)] @ M[:3, :3].T + M[:3, 3]) - cible for z in Z], 1); k = np.clip((H > 0).argmax(1), 1, len(Z) - 1); i = np.arange(n); a, b = H[i, k - 1], H[i, k]; return Z[k - 1] + (Z[k] - Z[k - 1]) * np.clip(-a / np.maximum(b - a, 1e-9), 0, 1)
    D, E = rentre(C, -ch), rentre(C, -3 * ch); z1 = np.maximum(leve(C, -ch), fond + bas + .002); z2 = np.maximum(leve(D, 0.0), z1 + .002); z3 = np.maximum(leve(E, 2 * ch), z2 + .002); e = np.ones(n); zh = float(z3.max()) + .20
    V = np.vstack([np.c_[np.array(q), z] for q, z in ((rentre(C, bas), fond * e), (C, (fond + bas) * e), (C, z1), (D, z2), (E, z3), (E, zh * e))]); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(5) for i in range(n)] + [tuple(range(n))[::-1], tuple(5 * n + i for i in range(n))]

    def f(P):
        q = P @ I[:3, :3].T + I[:3, 3]; d, z = pol(q[:, :2]), q[:, 2]; return np.maximum(np.minimum(np.maximum(np.maximum(d, fond - z), (d + bas + fond - z) * .7071), np.maximum((d - ch - g(P)) * .7071, fond - z)), z - zh)
    return Piece().ajoute(V, F, [[(0.0, 0.0)] * len(q) for q in F], "train_blanc").T(M), f


def coulee(L, nom, fin="train_blanc", M=None, pas=.045, zones=(), nettes=True, plaques=(), soin=(), force=.006, biais=None, outils=()):
    """Piece de fonderie en un ou plusieurs volumes : [(champ, lo, hi, triangles)]. Chaque volume a sa boite et son budget ; outils : usinages exacts [(Piece, champ)] retires au premier volume apres sa reduction ; plaques : [(Piece, champ)] ajoutees telles quelles. Aretes usinees nettes.
''')
r('m0 = fd.maille; M = K.T2H if M is None else M; f = union(*[q[0] for q in L], *[q[1] for q in plaques])', 'm0 = fd.maille; M = K.T2H if M is None else M; f = union(moins(L[0][0], *[q[1] for q in outils]), *[q[0] for q in L[1:]], *[q[1] for q in plaques])')
r('v, t = _reduit(_aretes(g, v, t, pas) if nettes else v, t, n, soin, force); V.append(v)', 'v, t = _reduit(_aretes(g, v, t, pas) if nettes else v, t, n, soin, force); v, t = _taille(v, t, [q for q, _g in outils]) if outils and not k else (v, t); V.append(v)')
# ------------------------------------------------ tete de fourche : percages et poches exacts
r('FENETRE = dict(x=(-.52, .56), y=(8.74, 9.28))     # fenetre avant de la tete [P]',
  'FENETRE = [(-.533, 8.750), (.553, 8.750), (.553, 9.290), (-.533, 9.290)], [.115, .215, .235, .100], 2.900      # poche avant de la tete : coins, rayons, fond ; contour releve a la camera de face [P], profondeur [E]')
i = s.index("    if not perce: return f\n    f = moins(f, cylindre((2, YE, ZE), (6, YE, ZE)"); j = s.index("    x, y = BOULON_AR; c = [(.285 * math.cos(t) - x")
s = s[:i] + s[j:]
r("def champ_fourche(perce=True):", "def champ_fourche():\n    \"\"\"Corps moule de la demi-fourche ; percages et poches rondes sont retires ensuite, exacts.\"\"\"")
r("def fourche():\n    x0, x1 = FENETRE[\"x\"]; y0, y1 = FENETRE[\"y\"]; fond = pave(repere(((x0 + x1) / 2, (y0 + y1) / 2, 2.935), UZ, UX), x1 - x0 - .06, y1 - y0 - .06, .05, 0)\n",
  '''def fourche():
    g = champ_fourche(); c, rc, zf = FENETRE; c = adouci(c, rc, 15); ra = K.MOYEU["axe_r"] + .015; AXEX = repere((0, YE, ZE), UX, UY); fond = prisme(rentre(c, .01), np.eye(4), zf - .02, zf + .015, 0)
    outils = [poche(c, np.eye(4), zf, g, .02, .045),                                                                                    # fenetre du boulon de tete
              foret([(Y0F - .3, 0), (Y0F - .3, 1.365), (Y0F + .02, 1.045), (Y0F + .22, 1.045), (Y0F + .22, 0)], AXEY, 44),                 # dessous ouvert
              foret([(8.5, 0), (8.5, RT + .03), (Y1F - .07, RT + .03), (Y1F - .07, 1.335), (Y1F - .035, 1.335), (Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 44),      # lamage ou se loge le joint racleur en butee, alesage du tube
              foret([(X0M - .3, 0), (X0M - .3, ra + .32), (X0M + .02, ra), (X1M - .02, ra), (X1M + .3, ra + .32), (X1M + .3, 0)], AXEX, 26),          # alesage de l'essieu
              poche([(4.47 + .425 * math.cos(t), YE + .04 + .425 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)], np.eye(4), ZE + .965, g, .015, .02)]      # lamage du boulon d'essieu
''')
r('return coulee([(champ_fourche(), (-1.613,', 'return coulee([(g, (-1.613,')
r('5600)], "BAS_FOURCHE", pas=.05, plaques=[croissant()], force=.018, zones=[(fond, "soute_blanc")], soin=[(((x0 + x1) / 2, (y0 + y1) / 2, 3.0), .60), ((4.47, YE + .04, ZE + .97), .48), ((.06, 8.92, -1.45), .50)])',
  '4500)], "BAS_FOURCHE", pas=.05, plaques=[croissant()], outils=outils, force=.012, zones=[(fond, "soute_blanc")], soin=[((.06, 8.92, -1.45), .50)])')
# ------------------------------------------------ mastic de la tete : contour releve
r("(P - [.03, 8.985, 3.06]) / [.335, .285, .33]", "(P - [.012, 9.015, 3.06]) / [.338, .315, .33]"); r("plan((0, 8.762, 0), (0, -1.0, .0)), r=.05)", "plan((0, 8.722, 0), (0, -1.0, .0)), r=.05)")
r("cylindre((.03, 8.985, 2.90), (.03, 8.985, 3.05), .27, .02)", "cylindre((.012, 9.0, 2.87), (.012, 9.0, 3.05), .24, .02)")
r("fil = boudin([(-1.10, 8.56, 3.00), (-1.105, 8.40, 2.88), (-1.10, 8.27, 2.72)], [.030, .026, .018])", "fil = boudin([(-1.105, 8.56, 3.00), (-1.115, 8.42, 2.905), (-1.112, 8.31, 2.79)], [.030, .028, .024])")
r("(-.45, 8.55, 2.8), (.5, 9.6, 3.5), 460)", "(-.45, 8.55, 2.8), (.5, 9.6, 3.5), 560)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
