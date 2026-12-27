# ajoute les films de derive a pieces_fus_immat.py ; remplacement ou arret
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
r('0,215 po par pouce des deux cotes [M]. L\'inclinaison est donnee par la surface : le texte du simulateur est droit. Sens de lecture de gauche a droite, vu de l\'exterieur, de chaque cote."""',
  '0,215 po par pouce des deux cotes [M]. L\'inclinaison est donnee par la surface : le texte du simulateur est droit. Sens de lecture de gauche a droite, vu de l\'exterieur, de chaque cote.\n\n'
  'Seconde place, au pied de la derive (materiau Registration_Number_Derive, [VPainting02]), pour la livree toute noire : lettres droites de 12 po au ras du fuselage, a cheval sur la fente de la\n'
  'direction, comme sur la photo de l\'avion noir [M]. Un film sur la derive, un autre sur la gouverne, qui le suit quand elle tourne ; le meme cadre de 62 x 15,5 po donne la meme taille de lettres que sur les flancs."""')
r("import surface_fuselage as S\nfrom geo import matiere\n", "import surface_fuselage as S\nfrom geo import matiere\nfrom mathutils import Vector\nfrom mathutils.bvhtree import BVHTree\n")
r("DECORS, LIGNES, FEUX = [], [], []\n", "D_AV, D_AR, D_BAS, D_HAUT = -303.5, -365.5, 29.35, 44.85                        # cadre de l'image au pied de la derive : lettres de y 31 a 43, centrees a a = -334.5 [M]\nDECORS, LIGNES, FEUX = [], [], []\n")
r("def pieces():\n", '''def film_derive(cote, mobile, nu=30, nv=9):
    """partie fixe ou gouverne. Les points sont pris sur les toles memes, par lancer de rayons ; o["cadre"] dit quelle part de l'image couvre ce film."""
    import pieces_fus_empennage as E
    if not hasattr(film_derive, "toles"): film_derive.toles = {m: BVHTree.FromPolygons(np.vstack([q.v for q in L]).tolist(), [tuple(int(i) + d for i in f) for q, d in zip(L, np.r_[0, np.cumsum([len(q.v) for q in L])]) for f in q.f]) for m, L in ((0, [E.derive(), E.arete_dorsale()]), (1, [E.direction()]))}
    T = film_derive.toles[mobile]; f_ = lambda y: E.fente(y); y = np.linspace(30.75, 43.40, nv + 1); a0, a1 = (f_(y) - .62, np.minimum(-359.6, E.ligne_tab_dir(y) + .9)) if mobile else (np.full(nv + 1, -308.4), f_(y) + .10)
    if mobile: a1 = np.maximum(np.full(nv + 1, -359.9), E.ligne_tab_dir(y) + .6)
    P = np.zeros((nu + 1, nv + 1, 3)); U = np.zeros((nu + 1, nv + 1, 2))
    for i, t in enumerate(np.linspace(0, 1, nu + 1)):
        for j in range(nv + 1):
            a = a0[j] + t * (a1[j] - a0[j]); q, n, _, _ = T.ray_cast(Vector((cote * 14.0, y[j], a)), Vector((-cote, 0, 0))); assert q is not None, ("film hors de la tole", cote, mobile, y[j], a); n = n if n.x * cote > 0 else -n; P[i, j] = np.array(q) + DEHORS * np.array(n); U[i, j] = (a - D_AV) / (D_AR - D_AV), (y[j] - D_BAS) / (D_HAUT - D_BAS)
    if cote < 0: U[..., 0] = 1 - U[..., 0]
    k = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); F = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); P, U = P.reshape(-1, 3), U.reshape(-1, 2); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 0]])
    if (n[:, 0] * cote).mean() < 0: F = F[:, ::-1]
    nom = "IMMAT_%s_%s" % ("GOUVERNE" if mobile else "DERIVE", "G" if cote > 0 else "D"); me = bpy.data.meshes.new(nom); me.from_pydata((np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * IN).tolist(), [], F.tolist()); q = me.uv_layers.new(name="UVMap"); q.data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel()); me.materials.append(matiere("autocollant_blanc")); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o["normales"] = "champ"; o["ouvert"] = 1; o["cadre"] = [float(x) for x in (*U.min(0), *U.max(0))]; return o


def pieces():
''')
r(' for c, n, t in ((1, "IMMAT_G", "gauche"), (-1, "IMMAT_D", "droit"))]', ' for c, n, t in ((1, "IMMAT_G", "gauche"), (-1, "IMMAT_D", "droit"))] + [\n'
  '        dict(p=film_derive(c, m), nom="IMMAT_%s_%s" % (q, k), os_=g, libelle="Immatriculation %s, côté %s (livrée toute noire)" % (l, t), ref="M photo de l\'avion noir", eclate=(c * 8.0, 0, 0), atlas="J", densite=1.0, coupe=0, niv=3)\n'
  '        for m, q, g, l in ((0, "DERIVE", "FUSELAGE", "sur la dérive"), (1, "GOUVERNE", "QUEUE_DIRECTION", "sur la gouverne")) for c, k, t in ((1, "G", "gauche"), (-1, "D", "droit"))]')
r('    if mobile: a1 = np.maximum(np.full(nv + 1, -359.9), E.ligne_tab_dir(y) + .6)\n', '')
r("(f_(y) - .62, np.minimum(-359.6, E.ligne_tab_dir(y) + .9)) if mobile", "(f_(y) - .62, np.maximum(-359.9, E.ligne_tab_dir(y) + .6)) if mobile")
open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", nl)); print("films de derive ajoutes")
