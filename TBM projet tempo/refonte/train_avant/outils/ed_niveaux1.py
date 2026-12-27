import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("exporter_train.py", [
('''PHARE_TRAIN_LUMIERE : vide place devant le phare, axe Z du noeud (glTF) dans le sens du faisceau ; la lumiere du simulateur s'y accroche."""
''', '''PHARE_TRAIN_LUMIERE : vide place devant le phare, axe Z du noeud (glTF) dans le sens du faisceau ; la lumiere du simulateur s'y accroche.

Niveaux de detail (constat 23 du cahier des trains : a 13 m le jeu montrait un pneu troue, un ecrou en etoile, un bras et un compas brises). Chaque piece est allegee autant que possible tant que
son ecart avec la piece entiere, mesure dans les deux sens, reste sous ECART[niveau] ; ses normales sont celles de la piece entiere, prises au point le plus proche, donc la meme lumiere et le meme
relief a tous les niveaux. Un morceau ne disparait que si le morceau ENTIER (attribut "taille", ecrit par construire_train.py avant le retrait des faces cachees) est plus petit que PETIT[niveau].
Seuils : 60 % de la hauteur d'ecran (4,5 m) pour le niveau 0, 15,5 % (17 m) pour le niveau 1, puis 8, 2,5 et 0."""
'''),
('E = Export(PROJET, "TBM960_TRAIN.blend",', '''ECART = (0, .040, .16, .45, 1.6)                              # pouces : 1,0, 4, 11 et 40 mm, un demi-pixel a la distance ou chaque niveau apparait
PETIT = (0, .24, .75, 2.4, 7.0)                               # pouces : 6, 19, 61 et 178 mm
PLI = (0, 38, 45, 55, 65)                                     # degres : au-dela, deux faces voisines gardent chacune leur normale


def pyr(me):
    """Sommets (pouces), triangles, normales des coins des triangles d'un maillage."""
    co = lis(me.vertices, "co", 3).astype(float) / IN; t = tris(me); vi = lis(me.loops, "vertex_index", 1, np.int32); return co, vi[t], t


def arbre(co, F): return BVHTree.FromPolygons(co.tolist(), F.tolist())


class Niveaux(Export):
    """Export dont les niveaux 1 a 4 sont allegees piece par piece, a ecart controle."""
    TOL = {}                                                 # debut du nom d'une piece -> facteur de son ecart

    def allege(self, o, tol):
        """Le maillage le plus leger de la piece qui reste a moins de tol pouces de l'original, dans les deux sens (0,3 % de points toleres jusqu'a deux fois tol)."""
        me = o.data; co, F, _ = pyr(me); n0 = len(F)
        if n0 < 13: return
        A = arbre(co, F); u = np.unique(F); alea = np.random.default_rng(7); pts = co[u if len(u) < 5000 else alea.choice(u, 5000, replace=False)]; dg = bpy.context.evaluated_depsgraph_get(); m = o.modifiers.new("d", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.use_collapse_triangulate = True; lo, hi = max(4.0 / n0, .004), 1.0; bon = None

        def loin(t, P, d):
            q = [i for i, p in enumerate(P) if t.find_nearest(p, d)[0] is None]; return len(q) > .003 * len(P) or any(t.find_nearest(P[i], 2 * d)[0] is None for i in q)
        pts = [Vector(p) for p in pts]
        for _ in range(8):
            r = math.sqrt(lo * hi); m.ratio = r; dg.update(); e = o.evaluated_get(dg); x = e.to_mesh(preserve_all_data_layers=True, depsgraph=dg); c, f, _t = pyr(x); e.to_mesh_clear(); ok = len(f) > 0
            if ok:
                g = np.linalg.norm(np.cross(c[f[:, 1]] - c[f[:, 0]], c[f[:, 2]] - c[f[:, 0]]), axis=1) > 1e-7; f = f[g]; ok = len(f) > 0 and not loin(arbre(c, f), pts, tol)
                if ok: a = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); a = np.unique(a, axis=0); q = np.concatenate([c[f].mean(1), c[a].mean(1)]); q = q if len(q) < 6000 else q[alea.choice(len(q), 6000, replace=False)]; ok = not loin(A, [Vector(p) for p in q], tol)
            if ok: bon = r; hi = r
            else: lo = r
            if hi / lo < 1.06: break
        if bon is None: o.modifiers.remove(m); return
        m.ratio = bon; applique(o)

    def normales(self, me, s, angle):
        """Normales de l'original s au plus pres de chaque coin ; a un sommet, les coins qui se suivent a moins de angle degres partagent la leur."""
        co, F, _ = pyr(s); A = arbre(co, F); S = np.empty(len(s.loops) * 3, np.float32); s.corner_normals.foreach_get("vector", S); S = S.reshape(-1, 3)[tris(s)]; c, f, t = pyr(me); nl = len(me.loops); N = np.zeros((nl, 3)); P = c[f]; G = P.mean(1); w = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(w, axis=1); w /= np.maximum(l, 1e-12)[:, None]
        for i in range(len(f)):
            for k in range(3):
                n = w[i]; h = A.find_nearest(Vector(P[i, k] + .15 * (G[i] - P[i, k]) + n * .004))
                if h[0] is not None and h[1].dot(Vector(n)) > .35:
                    a, b, d = co[F[h[2]]]; u, v, z = b - a, d - a, np.array(h[0]) - a; d00, d01, d11, d20, d21 = u @ u, u @ v, v @ v, z @ u, z @ v; j = max(d00 * d11 - d01 * d01, 1e-18); y, x = (d11 * d20 - d01 * d21) / j, (d00 * d21 - d01 * d20) / j; q = S[h[2]][0] * (1 - y - x) + S[h[2]][1] * y + S[h[2]][2] * x; q = q / max(np.linalg.norm(q), 1e-9); n = q if q @ n > .3 else n
                N[t[i, k]] = n
        vi = lis(me.loops, "vertex_index", 1, np.int32); nb = np.bincount(vi); o = np.argsort(vi, kind="stable"); d = np.cumsum(np.r_[0, nb])[:-1]; k = nb[vi[o]]; i = np.repeat(np.arange(nl), k); j = np.repeat(d[vi[o]], k) + np.arange(len(i)) - np.repeat(np.cumsum(np.r_[0, k])[:-1], k); i, j = o[i], o[j]; aire = np.zeros(nl); aire[t.ravel()] = np.repeat(np.sqrt(l), 3); M = N.copy(); z = math.cos(math.radians(angle))
        for _ in range(3): g = (M[i] * M[j]).sum(1) > z; R = np.stack([np.bincount(i[g], M[j[g], a] * aire[j[g]], nl) for a in range(3)], 1) + 1e-9 * M; M = R / np.maximum(np.linalg.norm(R, axis=1), 1e-12)[:, None]
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(np.round(M, 3).tolist()); me.update()

    def morceau(self, nom, q, niv):
        """Une piece au niveau q. Les plaques gardent leurs faces, un peu decollees au loin."""
        o = self.SRC[nom]; n = self.partie(nom, self.VIS[nom]); me = n.data; dernier = int(o.get("niv", 0))
        if not q: return [n]
        if dernier and q >= dernier and dernier < 5: return []
        if dernier < 5 and "taille" in me.attributes:
            a = np.zeros(len(me.polygons), np.float32); me.attributes["taille"].data.foreach_get("value", a); garde_faces(me, a >= PETIT[q])
        elif dernier < 5: sans_petits(me, PETIT[q])
        so = self.sorte(me); out = []
        for k in np.unique(so):
            x = bpy.data.objects.new("t_" + nom, me.copy()); self.TMP.objects.link(x); garde_faces(x.data, so == k); out.append(x)
            if k == 1:
                if q > 1: c, nn = lis(x.data.vertices, "co", 3), lis(x.data.vertices, "normal", 3); c += nn * .10 * IN; x.data.vertices.foreach_set("co", c.ravel()); x.data.update()
                continue
            s = x.data.copy(); self.allege(x, ECART[q] * next((v for p, v in self.TOL.items() if nom.startswith(p)), 1.0)); l = self.SRC[nom]["atlas"]
            if len(x.data.polygons) < len(s.polygons):
                if l in self.MASQUE: self.abimes += self.MASQUE[l].repare(x.data, self.PPI[l])
                self.normales(x.data, s, PLI[q])
            bpy.data.meshes.remove(s)
        return out


E = Niveaux(PROJET, "TBM960_TRAIN.blend",'''),
('''E.visibilite([([(n, None) for n in L if not E.SRC[n]["atlas"] in "VL"], [(n, None) for n in L if E.SRC[n]["atlas"] != "V"]) for L in G.values() if L], 48)
''', '''if E.SC.get("cachees"): E.VIS = {n: np.ones(len(o.data.polygons), bool) for n, o in E.SRC.items()}; print("faces cachees deja retirees par construire_train.py")
else: E.visibilite([([(n, None) for n in L if not E.SRC[n]["atlas"] in "VL"], [(n, None) for n in L if E.SRC[n]["atlas"] != "V"]) for L in G.values() if L], 48)
'''),
('''NIV = dict(seuils=(93, 28, 8, 2.5, 0), petit=(0, .45, 1.3, 3.2, 8), surface=(0, .25, 2.2, 14, 60), arete=(0, .55, 1.35, 3.2, 7.0), mini=(1, .16, .035, .010, .003))
NIV_JANTE = dict(NIV, petit=(0, .45, .8, 3.2, 6), surface=(0, .25, .9, 3, 12), arete=(0, .55, .80, 3.2, 4.0), mini=(1, .16, .035, .05, .02))      # une jante a six pans se voyait au troisieme niveau, un pneu bancal au dernier
''', '''NIV = dict(seuils=(60, 15.5, 8, 2.5, 0)); Niveaux.TOL = {"PHARE_OPTIQUES": .30, "ROUE_": .75}      # facettes du phare ; une jante a pans se voyait au troisieme niveau
'''),
('coll=E.TMP, mat=MR) if G["ROUE"] else None\n', 'segments=32, coll=E.TMP, mat=MR) if G["ROUE"] else None\n'),
('''    if q > 1:
        simplifie(x, (1, 1, .55, .30, .14)[q])
''', '''    if q: simplifie(x, (1, .60, .35, .20, .10)[q])
'''),
('E.groupe(G["ROUE"], "ROUE_DETAIL", coll, V["ROUE"], q, NIV_JANTE);', 'E.groupe(G["ROUE"], "ROUE_DETAIL", coll, V["ROUE"], q, NIV);'),
])
edite("construire_train.py", [
('def met_a_part(R):\n', '''def tailles():
    """Ecrit sur chaque face la diagonale (pouces) du morceau entier dont elle fait partie : un niveau allege ne retire un morceau que s'il est petit pour de vrai, pas parce que ses faces cachees sont parties."""
    from niveaux import composantes, lis
    for o in PIECES:
        me = o.data
        if not len(me.polygons): continue
        l = composantes(me); co = lis(me.vertices, "co", 3) / IN; lo = np.full((len(l), 3), 1e9); hi = -lo; np.minimum.at(lo, l, co); np.maximum.at(hi, l, co); d = np.linalg.norm(hi - lo, axis=1); a = me.attributes.get("taille") or me.attributes.new("taille", "FLOAT", "FACE"); a.data.foreach_set("value", np.array([d[l[p.vertices[0]]] for p in me.polygons], np.float32))


def met_a_part(R):
'''),
('    if OPT.get("cachees", "1" if set(TOUS) <= set(MODULES) else "0") == "1":\n        B = met_a_part(cherche_cachees());', '    tailles()\n    if OPT.get("cachees", "1" if set(TOUS) <= set(MODULES) else "0") == "1":\n        SC["cachees"] = 1; B = met_a_part(cherche_cachees());'),
])
