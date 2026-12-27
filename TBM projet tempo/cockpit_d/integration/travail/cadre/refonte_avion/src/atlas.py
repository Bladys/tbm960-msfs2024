# -*- coding: utf-8 -*-
"""Rangement des ilots UV du moteur, de son entourage et du capot dans les atlas 4096 / 2048.
Les pieces arrivent avec des UV en pouces ; les ilots identiques d'une meme piece (vis, colliers) sont empiles."""
import math, time
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from geo import IN, deplie, matiere
from formes import repere, norme, A_S

CELLULE = 150.0                                      # pouces par case de travail, avant rangement
DENSITE = {"echappement_int": .55, "interieur_noir": .6}      # finitions peu visibles : moins de pixels


def coins(me):
    """Tableaux du maillage : sommet et UV de chaque coin, premier coin et nombre de coins par face, face de chaque coin."""
    nl, nf = len(me.loops), len(me.polygons); vi = np.zeros(nl, np.int32); me.loops.foreach_get("vertex_index", vi)
    uv = np.zeros(nl * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(np.float64)
    st = np.zeros(nf, np.int32); tt = np.zeros(nf, np.int32); mi = np.zeros(nf, np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("material_index", mi)
    a3 = np.zeros(nf); me.polygons.foreach_get("area", a3); fl = np.repeat(np.arange(nf), tt)
    suiv = np.arange(nl) + 1; suiv[st + tt - 1] = st; cr = uv[:, 0] * uv[suiv, 1] - uv[suiv, 0] * uv[:, 1]
    # aire UV par la formule des lacets, recentree pour rester precise loin de l'origine
    c0 = uv[st][fl]; u = uv - c0; cr = u[:, 0] * u[suiv, 1] - u[suiv, 0] * u[:, 1]; au = np.abs(np.bincount(fl, cr, nf)) / 2
    return dict(vi=vi, uv=uv, st=st, tt=tt, mi=mi, a3=a3 / IN**2, au=au, fl=fl, nl=nl, nf=nf)


def ilots(C):
    """Numero d'ilot UV de chaque face."""
    q = np.round(C["uv"] * 250).astype(np.int64); vi, st, fl = C["vi"], C["st"], C["fl"]; o = np.lexsort((q[:, 1], q[:, 0], vi)); K = np.c_[vi, q][o]
    node = np.empty(C["nl"], np.int64); node[o] = np.r_[0, np.cumsum(np.any(np.diff(K, axis=0) != 0, axis=1))]; lab = np.arange(node.max() + 1)
    while True:
        m = np.minimum.reduceat(lab[node], st); n = lab.copy(); np.minimum.at(n, node, m[fl]); n = n[n]
        if (n == lab).all():
            break
        lab = n
    return np.unique(lab[node[st]], return_inverse=True)[1]


def ecrit_uv(me, uv):
    me.uv_layers["UVMap"].data.foreach_set("uv", np.asarray(uv, np.float32).ravel()); me.update()


def range_atlas(nom, lots, x0, y0, cote, taille, marge_px=5, decors=2.3, forme="CONCAVE", bavard=6):
    """Range dans le carre (x0, y0, cote) d'une texture de taille donnee les faces des lots [(objet, masque de faces ou None)]."""
    t0 = time.time(); k = 0; total = 0.0; larg = 64; etir = []; part = {}
    for o, mq in lots:
        me = o.data; C = coins(me); uv = C["uv"]; comp = ilots(C); nc = comp.max() + 1; lc = comp[C["fl"]]
        garde = np.ones(C["nf"], bool) if mq is None else mq
        A3, AU, NB = np.bincount(comp, C["a3"], nc), np.bincount(comp, C["au"], nc), np.bincount(lc, minlength=nc); prem = np.full(nc, -1, np.int64); w = np.where(garde)[0][::-1]; prem[comp[w]] = w       # premiere face gardee de l'ilot (-1 : aucune) ; un ilot peut melanger peau et chants
        mn, mx = np.full((nc, 2), 1e18), np.full((nc, 2), -1e18)
        for i in (0, 1):
            np.minimum.at(mn[:, i], lc, uv[:, i]); np.maximum.at(mx[:, i], lc, uv[:, i])
        moy = np.stack([np.bincount(lc, uv[:, i], nc) / NB for i in (0, 1)], 1) - mn
        od = np.argsort(lc, kind="stable"); bo = np.searchsorted(lc[od], np.arange(nc + 1)); noms = [m.name for m in me.materials]; r = np.sqrt(np.maximum(A3, 1e-9) / np.maximum(AU, 1e-9)); cle = {}
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[C["vi"]] / IN; m3, M3 = np.full((nc, 3), 1e18), np.full((nc, 3), -1e18)
        for i in (0, 1, 2):
            np.minimum.at(m3[:, i], lc, co[:, i]); np.maximum.at(M3[:, i], lc, co[:, i])
        rl = np.linalg.norm(M3 - m3, axis=1) / np.maximum(np.linalg.norm(mx - mn, axis=1), 1e-6)      # rapport des longueurs : borne l'echelle des ilots degeneres
        s = np.where((r > .87) & (r < 1.15), 1.0, np.clip(r, .5 * rl, 1.3 * rl)); place = me.attributes.get("place"); pi_ = None       # attribut facultatif des faces : part de densite voulue (1 : normale) ; un ilot prend 1 des que 3 % de sa surface la demande
        if place is not None:
            w_ = np.zeros(C["nf"], np.float32); place.data.foreach_get("value", w_); pi_ = np.where(np.bincount(comp, C["a3"] * (w_ > .99), nc) > .03 * np.maximum(A3, 1e-9), 1.0, np.bincount(comp, C["a3"] * w_, nc) / np.maximum(A3, 1e-9))
        for i in range(nc):
            if prem[i] < 0:
                continue
            fin = noms[C["mi"][prem[i]]]; d = o["densite"] * (decors if fin.startswith("decor_") else DENSITE.get(fin, 1.0)) * (1.0 if pi_ is None else max(.05, float(pi_[i]))); e = (mx[i] - mn[i]) * s[i]
            if max(e) * d > CELLULE * .97:
                raise SystemExit("ilot trop grand : %s %s %s" % (o.name, fin, np.round(e, 1)))
            c = (fin, NB[i], *np.round(e, 2), *np.round(moy[i] * s[i], 1), round(float(A3[i]), 1), *np.round(mn[i], 0)) + (() if pi_ is None else (round(d, 3),)); j = cle.get(c)
            if j is None:
                j = cle[c] = k; k += 1; total += float(np.prod(np.maximum(e * d, .15))); part[o.name] = part.get(o.name, 0) + float(np.prod(e * d))
            q = od[bo[i]:bo[i + 1]]; uv[q] = (uv[q] - mn[i]) * s[i] * d / CELLULE + (j % larg, j // larg)
        ecrit_uv(me, uv); me.polygons.foreach_set("select", garde); me.update()
        f = (C["a3"] > .02) & garde; g = np.sqrt(np.maximum(C["au"], 1e-12) / np.maximum(C["a3"], 1e-12)) * s[comp]; mauvais = f & ((g < .6) | (g > 1.6))
        if C["a3"][mauvais].sum() > .04 * C["a3"][garde].sum():
            etir.append((round(100 * C["a3"][mauvais].sum() / C["a3"][garde].sum()), o.name))
    bpy.ops.object.select_all(action="DESELECT")
    for o, _ in lots:
        o.select_set(True)
    bpy.context.view_layer.objects.active = lots[0][0]; ts = bpy.context.scene.tool_settings; ts.use_uv_select_sync = True; ts.mesh_select_mode = (False, False, True); t1 = time.time()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=True, margin_method="FRACTION", margin=marge_px / cote, shape_method=forme, rotate_method="CARDINAL")
    bpy.ops.object.mode_set(mode="OBJECT"); dens = []; plein = 0.0
    for o, mq in lots:
        me = o.data; C = coins(me); garde = np.ones(C["nf"], bool) if mq is None else mq; lg = garde[C["fl"]]; uv = C["uv"]
        assert uv[lg].min() > -.001 and uv[lg].max() < 1.001, (o.name, uv[lg].min(), uv[lg].max())
        uv[lg] = (np.array([x0, y0]) + uv[lg] * cote) / taille; ecrit_uv(me, uv); f = garde & (C["a3"] > 1e-4); place = me.attributes.get("place")
        if place is not None:
            w_ = np.zeros(C["nf"], np.float32); place.data.foreach_get("value", w_); f = f & (w_ > .99) if (f & (w_ > .99)).any() else f
        dens.append(math.sqrt(C["au"][f].sum() / C["a3"][f].sum()) * cote / o["densite"])
    print("atlas %-10s %5d ilots  %6.0f in2  %.1f px/in  (rangement %.0f s, total %.0f s)" % (nom, k, total, float(np.median(dens)), time.time() - t1, time.time() - t0), flush=True)
    print("     encombrement :", {n: round(a) for n, a in sorted(part.items(), key=lambda x: -x[1])[:bavard]}, " UV etires (% d'aire) :", sorted(etir, reverse=True)[:12], flush=True)
    return float(np.median(dens))


# ================================================================== peau du capot
class Peau:
    """Reference exacte de la peau : donne station s, longueur l depuis le sommet et normale de tout point voisin."""

    @staticmethod
    def vers(q, c, k=.02):
        """Point decale de k pouce au plus vers le centre de la face."""
        v = c - q; return q + v * min(.04, k / max(np.linalg.norm(v), 1e-9))

    def __init__(self, PC):
        r = PC.RANGS_AV + PC.RANGS_AR; ri = [s for s in r if s >= 3.6]; self.V, self.F, self.Q, self.N = [], [], [], []
        Lh = {s: float(self._long(PC.haut(s))[-1]) for s in r}; self.lmax = 0.0; creux = {}
        for rangs, courbe, dec in ((r, PC.haut, None), (ri, PC.bas, Lh)):
            C = [courbe(s) for s in rangs]; n = len(C[0]); L = [self._long(q) + (dec[s] if dec else 0.0) for s, q in zip(rangs, C)]; self.lmax = max(self.lmax, max(q[-1] for q in L))
            for c in (1, -1):
                b = len(self.V); P = np.array([[(c * x, y, A_S - s) for x, y in q] for s, q in zip(rangs, C)])
                # normales lissees sur la grille ; sur l'axe (x = 0), et la seulement, elles restent dans le plan de symetrie
                du = np.gradient(P, axis=1); dv = np.gradient(P, np.array(rangs), axis=0); nn = np.cross(dv, du) * c
                for j in (0, n - 1):
                    nn[np.abs(P[:, j, 0]) < 1e-6, j, 0] = 0
                l_ = np.linalg.norm(nn, axis=2, keepdims=True); nn = nn / np.maximum(l_, 1e-9); m = P - np.array([0, -6.0, 0]); m[..., 2] = 0
                nn = np.where((nn * m).sum(2, keepdims=True).mean() < 0, -nn, nn); j = 0 if dec else n - 1      # fond du creux : bout de la nappe du haut, debut de celle du bas
                for i, s in enumerate(rangs):
                    if abs(P[i, j, 0]) > 1e-6: creux.setdefault((c, s), []).append((b + i * n + j, P[i, j], nn[i, j]))
                self.V += P.reshape(-1, 3).tolist(); self.N += nn.reshape(-1, 3).tolist()
                for i in range(len(rangs) - 1):
                    for j in range(n - 1):
                        self.F.append((b + i * n + j, b + i * n + j + 1, b + (i + 1) * n + j + 1, b + (i + 1) * n + j)); self.Q.append((rangs[i], rangs[i + 1], L[i][j], L[i][j + 1], L[i + 1][j], L[i + 1][j + 1], c))
        self.V = np.array(self.V); self.N = np.array(self.N)
        for q in creux.values():                          # les deux nappes se raccordent sans arete au fond du creux : une seule normale, la moyenne des deux
            if len(q) == 2 and np.linalg.norm(q[0][1] - q[1][1]) < 1e-3: self.N[[q[0][0], q[1][0]]] = norme(q[0][2] + q[1][2])
        self.arbre = BVHTree.FromPolygons(self.V.tolist(), self.F)

    @staticmethod
    def _long(q):
        return np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]

    def lit(self, P, Pc):
        """P : point ; Pc : point voisin, vers l'interieur de la face, qui choisit la maille. Rend s, l, cote, distance, normale lissee, normale de maille."""
        co, no, i, d = self.arbre.find_nearest(Vector(Pc)); s0, s1, a, b, e, f, c = self.Q[i]; A, B, D, E = (self.V[k] for k in self.F[i]); s = A_S - P[2]; t = (s - s0) / (s1 - s0)
        g, h = A + (E - A) * t, B + (D - B) * t; w = h - g; u = float((P - g) @ w / max(w @ w, 1e-12)); l = (a + (e - a) * t) * (1 - u) + (b + (f - b) * t) * u
        nA, nB, nD, nE = (self.N[k] for k in self.F[i]); T, U = min(max(t, 0), 1), min(max(u, 0), 1); n = (nA * (1 - T) + nE * T) * (1 - U) + (nB * (1 - T) + nD * T) * U
        return s, l, c, d, norme(n), np.array(no)


def _prepare(me, ngones=0):
    """Coupe le maillage dans le plan x = 0 ; triangule les grandes faces de chant."""
    bm = bmesh.new(); bm.from_mesh(me); g = list(bm.verts) + list(bm.edges) + list(bm.faces); bmesh.ops.bisect_plane(bm, geom=g, dist=1e-6, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
    if ngones:
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > ngones], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(me); bm.free()


def peau_capot(objs, PC, R, taille, marge=10):
    """Deplie la peau peinte a plat dans la moitie haute de l'atlas : nez en haut, cote gauche de l'avion a gauche.
    Rend {objet: masque des faces rangees ailleurs}, les pixels par pouce et le tableau de la peau."""
    ppi = min((taille / 2 - marge) / R.lmax, (taille / 2 - 2 * marge) / 73.6); out = {}; pose = {}; V, F = [], []
    for o in objs:
        _prepare(o.data, 5); b = len(V); V += [(v.co[0] / IN, v.co[2] / IN, -v.co[1] / IN) for v in o.data.vertices]; F += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
    tout = BVHTree.FromPolygons(V, F)

    def cache(P, c, lu):
        """Une face enfoncee, comme le plancher d'une ecope, passe-t-elle sous une autre peau ? Elle tomberait sur les memes pixels qu'elle."""
        if max(x[3] for x in lu) <= .3: return False
        n_ = Vector(norme(sum(x[4] for x in lu) * [1, 1, 0])); B = [q for i, q in enumerate(P) for q in (q, (q + P[i - 1]) / 2)]      # rayons vers le dehors dans le plan de la section, comme la carte, depuis tout le dessus de la face : une grande face peut n'etre couverte qu'au milieu
        return any(tout.ray_cast(Vector(c + (q - c) * t) + n_ * .03, n_, 4.0)[0] is not None for t in (.02, .35, .65, .97) for q in B)
    # bord avant roule : profil (recul derriere le plan du bord, profondeur sous la peau), du retour interieur a la peau ; il se deplie en un ruban par cote, longueur le long du bord et longueur developpee du profil
    r_ = PC.R_BORD; PROFIL = np.array([(.20, .71), (.12, .69), (.05, .64), (0, .56)] + [(r_ * (1 - math.sin(t)), r_ * (1 - math.cos(t))) for t in np.radians(np.arange(90, -1, -7.5))] + [(3.0, 0)]); PAS = np.diff(PROFIL, axis=0); LP = np.r_[0, np.cumsum(np.linalg.norm(PAS, axis=1))]

    def ruban(n, P, lu):
        """UV d'une face du bord roule ; None si elle est ailleurs, ou si c'est un chant de joint."""
        Q = np.array([(x[0] - float(PC.s_bord(q[0], q[1])), x[3]) for q, x in zip(P, lu)]); t = np.cross(lu[0][5], (0, 0, 1.0))
        if Q[:, 0].max() > r_ + .7 or Q[:, 0].min() < -.05 or Q[:, 1].max() > .75 or abs(float(n @ norme(t))) > .5: return None
        out = []
        for q, x in zip(Q, lu):
            k = np.clip(((q - PROFIL[:-1]) * PAS).sum(1) / (PAS ** 2).sum(1), 0, 1); i = int(np.linalg.norm(PROFIL[:-1] + k[:, None] * PAS - q, axis=1).argmin()); out.append((8000 + 100 * (lu[0][2] > 0) + x[1], LP[i] + k[i] * (LP[i + 1] - LP[i])))
        return out
    for o in objs:
        me = o.data
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN; uv = coins(me)["uv"]; reste = np.ones(len(me.polygons), bool); norm = [None] * len(me.loops)
        ext = {i for i, m in enumerate(me.materials) if m.name == "capot_ext"}
        for p in me.polygons:
            if p.material_index not in ext:
                continue
            I = list(p.vertices); P = co[I]; c = P.mean(0); n = np.array([p.normal[0], p.normal[2], -p.normal[1]]); lu = [R.lit(q, R.vers(q, c)) for q in P]
            if max(x[3] for x in lu) > 3.3 or min(abs(float(n @ x[5])) for x in lu) < .72 or (c[0] and any(x[2] != (1 if c[0] > 0 else -1) for x in lu)) or cache(P, c, lu):
                continue
            reste[p.index] = False
            for li, (s, l, sg, d, nl, nm) in zip(p.loop_indices, lu):
                uv[li] = (.5 - sg * l * ppi / taille, 1 - (marge + s * ppi) / taille)
                if d < .02:
                    norm[li] = (nl[0], -nl[2], nl[1])
        lg = coins(me)["fl"]; pose[o] = (uv[~reste[lg]].copy(), norm); out[o] = reste; autre = coins(me)["uv"]
        for p in me.polygons:                         # chants : bandes droites (longueur le long du bord, profondeur)
            if reste[p.index] and p.material_index in ext:
                n = np.array([p.normal[0], p.normal[2], -p.normal[1]]); P = co[list(p.vertices)]; c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]; bord = ruban(n, P, lu) if c[2] > -5 else None
                if bord:
                    for li, w in zip(p.loop_indices, bord):
                        autre[li] = w
                elif max(x[3] for x in lu) < .22 and max(abs(float(n @ x[5])) for x in lu) < .5:
                    k = 1 if abs(n[2]) > .7 else 0; b = 30 * math.floor(np.mean([x[k] for x in lu]) / 30); sg = lu[0][2]
                    for li, x in zip(p.loop_indices, lu):
                        autre[li] = (x[k] + 4000 + 500 * k + (1000 if sg > 0 else 0) + 100 * (b / 30), x[3] + 3 * round(c[1] if k == 0 else c[2]))
        ecrit_uv(me, autre)
    return out, pose, ppi


def interieur_capot(objs, R):
    """Faces interieures des panneaux : UV reprises de la peau, en pouces (longueur depuis le sommet, station)."""
    for o in objs:
        me = o.data; ok = {i for i, m in enumerate(me.materials) if m.name == "composite_int"}; _prepare(me, 8); uv = coins(me)["uv"]
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN
        for p in me.polygons:
            if p.material_index in ok:
                n = np.array([p.normal[0], p.normal[2], -p.normal[1]]); P = co[list(p.vertices)]; c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]
                if max(x[3] for x in lu) < 1.6 and min(abs(float(n @ x[5])) for x in lu) > .6 and not any(x[2] != (1 if c[0] > 0 else -1) for x in lu if abs(c[0]) > .01):
                    for li, x in zip(p.loop_indices, lu):
                        uv[li] = (-x[2] * x[1] + 6000, x[0])
        ecrit_uv(me, uv)


def finit_peau(o, reste, pose):
    """Remet les UV de la peau apres le rangement du reste, et lisse ses normales sur la surface de reference."""
    me = o.data; C = coins(me); uv = C["uv"]; uv[~reste[C["fl"]]] = pose[0]; ecrit_uv(me, uv); n = np.zeros(C["nl"] * 3); me.corner_normals.foreach_get("vector", n); n = n.reshape(-1, 3)
    for i, x in enumerate(pose[1]):
        if x is not None:
            n[i] = x
    me.normals_split_custom_set(n.tolist()); me.update()


def normales_ponderees(o):
    m = o.modifiers.new("n", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 60; m.mode = "FACE_AREA_WITH_ANGLE"
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); v = o.data; n = v.name; o.data = me
    if v.users == 0:
        bpy.data.meshes.remove(v)
    me.name = n


# ================================================================== decors plaques sur les pieces
def pose_decor(o, d, M):
    """Plaque un decor sur la piece o : grille projetee sur la surface suivant l'axe Z du repere M. Rend l'objet cree."""
    me = o.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN; t = BVHTree.FromPolygons(co.tolist(), [tuple(p.vertices) for p in me.polygons])
    l, h, z = d["l"], d["h"], M[:3, 2]; forme = d.get("forme", "rect"); V, F, U = [], [], []

    def sommet(x, y):
        V.append((x, y)); U.append((x / l + .5, y / h + .5))
    if forme == "disque":
        sommet(0, 0); n = 48; r = l / 2 * .985
        for k in (.5, 1.0):
            for i in range(n):
                a = 2 * math.pi * i / n; sommet(r * k * math.cos(a), r * k * math.sin(a))
        F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    elif forme == "goutte" and d.get("pointe"):      # pointe ronde : enveloppe de deux cercles, un grand en haut, un petit de rayon « pointe » en bas
        r, p = l / 2 - .012, d["pointe"] - .012; yc, yp = h / 2 - l / 2, d["pointe"] - h / 2; a = math.asin((r - p) / (yc - yp)); n = 40; sommet(0, yc); C = []      # a : angle des deux droites tangentes
        for i in range(n + 1): u = -a + (math.pi + 2 * a) * i / n; C.append((r * math.cos(u), yc + r * math.sin(u)))
        for i in range(17): u = math.pi + a + (math.pi - 2 * a) * i / 16; C.append((p * math.cos(u), yp + p * math.sin(u)))
        for x, y in C: sommet(x, y)
        F = [(0, 1 + i, 1 + (i + 1) % len(C)) for i in range(len(C))]
    elif forme == "goutte":
        r = l / 2 - .012; yc = h / 2 - l / 2; b = yc + h / 2 - .02; a = math.acos(r / b); n = 40; sommet(0, yc)
        for i in range(n + 1):
            u = a + (2 * math.pi - 2 * a) * i / n; sommet(r * math.sin(u), yc - r * math.cos(u))
        sommet(0, yc - b); F = [(0, 1 + i, 2 + i) for i in range(n)] + [(0, n + 1, n + 2), (0, n + 2, 1)]
    elif d.get("coin"):      # rectangle a coins arrondis de rayon « coin »
        c, e = d["coin"], .003; X, Y = [[-m / 2 + e] + [(-.5 + i / k) * (m - 2 * c) for i in range(k + 1)] + [m / 2 - e] for m, k in ((l, max(2, round(l / .28))), (h, max(2, round(h / .28))))]; nx, ny = len(X), len(Y)
        for y in Y:
            for x in X: sommet(x, y)
        for j in range(ny - 1):
            for i in range(nx - 1):
                q = [j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i]
                if i in (0, nx - 2) and j in (0, ny - 2):      # coin : quart de disque autour du sommet interieur
                    sx, sy = (-1 if i == 0 else 1), (-1 if j == 0 else 1); k = {(-1, -1): 0, (1, -1): 1, (1, 1): 2, (-1, 1): 3}[sx, sy]; cx, cy = V[q[(k + 2) % 4]]; A_ = [q[(k + 1) % 4]]; g = len(V); a0 = math.atan2(V[A_[0]][1] - cy, V[A_[0]][0] - cx); a1 = math.atan2(V[q[(k + 3) % 4]][1] - cy, V[q[(k + 3) % 4]][0] - cx); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
                    for t_ in range(1, 5): sommet(cx + (c - e) * math.cos(a0 + da * t_ / 5), cy + (c - e) * math.sin(a0 + da * t_ / 5))
                    B_ = A_ + list(range(g, g + 4)) + [q[(k + 3) % 4]]; F += [(q[(k + 2) % 4], B_[t_], B_[t_ + 1]) if da > 0 else (q[(k + 2) % 4], B_[t_ + 1], B_[t_]) for t_ in range(5)]
                else: F.append(tuple(q))
        u_ = sorted({x for f_ in F for x in f_}); m_ = {x: i for i, x in enumerate(u_)}; V[:] = [V[x] for x in u_]; U[:] = [U[x] for x in u_]; F = [tuple(m_[x] for x in f_) for f_ in F]      # les quatre pointes du rectangle ne servent plus
    else:
        nx, ny = max(2, round(l / .28)), max(2, round(h / .28)); e = .006
        for j in range(ny + 1):
            for i in range(nx + 1):
                sommet((i / nx - .5) * (l - e), (j / ny - .5) * (h - e))
        F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    H = []
    for x, y in V:
        p = M @ np.array([x, y, 2.5, 1]); q = t.ray_cast(Vector(p[:3]), Vector(-z), 6.0)
        if q[0] is None:
            raise SystemExit("decor hors de la piece : %s %s" % (d["nom"], (round(x, 2), round(y, 2))))
        H.append(2.5 - q[3])
    H = np.array(H); ec = float(np.ptp(H)); H = np.full(len(H), H.max() if d["plat"] == "haut" else np.median(H)) if d.get("plat") else H
    W = [(M @ np.array([x, y, k + d.get("pose", .010), 1]))[:3] for (x, y), k in zip(V, H)]; nom = "decor_" + d["nom"]; m = bpy.data.meshes.new(nom); m.from_pydata([(p[0] * IN, -p[2] * IN, p[1] * IN) for p in W], [], F)
    u0, u1 = m.uv_layers.new(name="UVMap"), m.uv_layers.new(name="DECOR"); m.materials.append(matiere(nom))
    for p in m.polygons:
        p.use_smooth = True
        for li, v in zip(p.loop_indices, p.vertices):
            u0.data[li].uv = (V[v][0] + 5000, V[v][1]); u1.data[li].uv = U[v]
    r = bpy.data.objects.new(nom, m); bpy.context.scene.collection.objects.link(r); print("   decor %-24s relief %.3f in  hauteur %.2f" % (d["nom"], ec, H.mean())); return r
