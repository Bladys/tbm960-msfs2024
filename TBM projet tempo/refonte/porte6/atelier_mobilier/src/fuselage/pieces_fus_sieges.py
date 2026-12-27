# -*- coding: utf-8 -*-
"""Sieges de la cabine du TBM 960 : deux intermediaires tournes vers l'arriere, deux arriere tournes vers l'avant, accoudoirs, ceintures, pieds, rubans.

Les formes du cuir viennent de relief_sieges.py (la meme fonction donne la maille, la normale et le relief peint). Ici : maillage, depliage, jumeaux, quincaillerie.
Repere d'un siege (mm) : X vers la paroi, Y depuis la moquette, Z vers l'avant du siege (0 : pli du dossier ; 440 : bord avant). Une moitie est le miroir de l'autre, avec les memes UV : la planche S porte UN siege ; la rangee arriere est la jumelle de la rangee intermediaire.
Ordre des moities : d'abord celle dont le repere est direct (intermediaire DROIT, arriere GAUCHE), puis son miroir.
Apres la cuisson de la planche S : lancer relief_sieges.py <dossier de travail> (relief fin, teinte et ombres du cuir), puis peindre."""
import math
import numpy as np
import bpy
from mathutils.kdtree import KDTree
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
import geo, formes as X, rubans as RB, relief_sieges as RS
from geo import Piece, somme, revolution, tra, rot
from relief_sieges import u, lisse

DECORS, LIGNES, FEUX = [], [], []
IN = 25.4; MM = 1 / IN
RUBAN = "lisere"                                          # ruban et ses deux rangs de points (bande de rubans.py) : la couleur se change ici, ou dans la planche des bandes
LARGE = 26.0                                              # largeur posee de la bande du ruban : elle fait 20 mm dans la planche, le ruban sort a 6,6 mm et ses rangs a 16,9 mm l'un de l'autre, au pas inchange
SURPIQURE = "couture_claire"                              # coutures ton sur ton
SANGLE = "sangle_sombre"                                  # noire, comme sur les photos 11 et 20 du vrai 960 ; "sangle_claire" : SOFT MOON
EP_SANGLE = 2.0                                           # epaisseur d'une sangle, en mm
AXE = dict(MI=12.0, AR=10.1); AVANT = dict(MI=-192.7, AR=-213.5)


def pose(rang, cote):
    """Matrice : repere du siege, en POUCES -> repere H. cote : +1 gauche de l'avion, -1 droite."""
    s = 1.0 if rang == "AR" else -1.0; return np.array([[cote, 0, 0, cote * AXE[rang]], [0, 1, 0, RS.SOL], [0, 0, s, AVANT[rang] - s * 440 * MM], [0, 0, 0, 1.0]])


COTES = dict(MI=(-1, 1), AR=(1, -1))                      # moitie directe, puis miroir


def en_place(p, rang, cotes=None):
    """Piece dessinee pour un siege, posee sur les deux sieges de la rangee."""
    r = somme([p.T(pose(rang, c)) for c in (cotes or COTES[rang])]); r.sens = True; return r


# ================================================================== depliage d'une nappe
_UV = {}


def deplie(n):
    """UV (pouces) de chaque sommet de la grille : developpement presque isometrique, l'axe t vers le haut de la planche. Le cuir perfore reste d'aplomb, pour que ses trous suivent l'axe du siege."""
    if n.nom in _UV: return _UV[n.nom]
    T, Q, f = n.grille(); a, b = len(n.ts), len(n.qs); G = n.maille(T, Q).reshape(a, b, 3) * MM; lt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]; lq = np.concatenate([np.zeros((a, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); m = lq[:, b // 2]
    U = np.stack([lq - m[:, None], np.broadcast_to(lt[:, None], lq.shape)], 2).reshape(-1, 2)
    if n.grain != "CUIR_PERFORE" and n.genre not in ("", "dos"):
        P = G.reshape(-1, 3); clos = n.genre == "joue"; k = np.arange(a * b)
        if clos: k = k.reshape(a, b); k[-1] = k[0]; k[:, 0] = k[0, 0]; k = k.ravel(); c = P[k == k[0]].mean(0); r = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))][np.arange(a * b) % b]; an = 2 * math.pi * (T - n.ts[0]) / (n.ts[-1] - n.ts[0]); U = np.stack([r * np.cos(an), r * np.sin(an)], 1)
        uni, inv = np.unique(k, return_inverse=True); F = []; L = []
        for q in f:
            g = [inv[k[i]] for i in q]; h = [j for j in range(4) if g[j] != g[j - 1]]
            if len({g[j] for j in h}) >= 3: F.append([g[j] for j in h]); L += [q[j] for j in h]
        me = bpy.data.meshes.new("depli"); me.from_pydata(P[uni].tolist(), [], F); w = me.uv_layers.new(name="UVMap"); w.data.foreach_set("uv", U[L].astype(np.float32).ravel()); me.update(); o = bpy.data.objects.new("depli", me); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=False, margin=0, no_flip=True, iterations=60); bpy.ops.object.mode_set(mode="OBJECT")
        v = np.empty(2 * len(L), np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", v); v = v.reshape(-1, 2).astype(float); U = np.zeros((a * b, 2)); U[L] = v; 
        if clos: e = {int(k[i]): U[i] for i in L}; U = np.array([e[int(i)] for i in k])
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        q = f[:, [0, 1, 2]]; A3 = np.linalg.norm(np.cross(P[q[:, 1]] - P[q[:, 0]], P[q[:, 2]] - P[q[:, 0]]), axis=1).sum(); d1, d2 = U[q[:, 1]] - U[q[:, 0]], U[q[:, 2]] - U[q[:, 0]]; AU = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; U *= math.sqrt(A3 / max(np.abs(AU).sum(), 1e-9))
        if not clos: g = U.reshape(a, b, 2); d = (g[1:] - g[:-1]).sum((0, 1)); t = math.atan2(d[0], d[1]); R = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]); U = U @ R
    q = f[:, [0, 1, 2]]; d1, d2 = U[q[:, 1]] - U[q[:, 0]], U[q[:, 2]] - U[q[:, 0]]
    if (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() < 0: U = U * [-1, 1]
    U = U - U.min(0); _UV[n.nom] = U; return U


# ================================================================== maillage d'un ensemble de nappes
_PLAN = {}


def assemble(nappes, modele, cle, bouts=()):
    """Sommets (mm), faces, UV, normales, finitions et part de densite d'une moitie. La soudure est calculee sur le modele : la jumelle a exactement les memes faces, dans le meme ordre."""
    if cle not in _PLAN:
        P = np.concatenate([n.maille(*n.grille()[:2]) for n in modele]); t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P)]; t.balance(); r = np.arange(len(P))
        for i, p in enumerate(P):
            for _, j, _ in t.find_range(p, .02): r[i] = min(r[i], j)
        while (r[r] != r).any(): r = r[r]
        F, L, C = [], [], []; o = 0
        for m, n in enumerate(modele):
            T, Q, f = n.grille()
            for q in f + o:
                h = [j for j in range(4) if r[q[j]] != r[q[j - 1]]]
                if len({int(r[q[j]]) for j in h}) >= 3: F.append([int(r[q[j]]) for j in h]); L += [int(q[j]) for j in h]; C.append(m)
            if n.genre == "bras":                                                         # bouts plats au sommet des domes
                a, b = len(n.ts), len(n.qs)
                for i, s in ((0, -1), (a - 1, 1)):
                    q = [o + i * b + j for j in range(b - 1)]; q = q if (s > 0) == n.ret else q[::-1]; F.append([int(r[i_]) for i_ in q]); L += q; C.append(m)
            o += len(T)
        uni, inv = np.unique(r, return_inverse=True); k = {int(a): i for i, a in enumerate(uni)}; _PLAN[cle] = (uni, [[k[i] for i in f] for f in F], np.array(L), C)
    uni, F, L, C = _PLAN[cle]; P, N, U = [], [], []
    for n in nappes: T, Q, _ = n.grille(); P.append(n.maille(T, Q)); N.append(n.normale(T, Q, n.douce)); U.append(deplie(modele[len(P) - 1]) + [40.0 * len(P), 0])
    P, N, U = np.concatenate(P), np.concatenate(N), np.concatenate(U); N, U = N[L], U[L]; o = 0
    for f, c in zip(F, C):                                                                # bouts plats : leur propre normale et leur ilot
        k = len(f)
        if k > 4: q = P[uni[f]]; n = u(np.cross(np.roll(q, -1, 0) - q, np.roll(q, -2, 0) - np.roll(q, -1, 0)).sum(0)); N[o:o + k] = n; e = u(np.cross(n, [0, 0, 1.0] if abs(n[2]) < .8 else [1.0, 0, 0])); g = np.cross(n, e); U[o:o + k] = np.stack([q @ e, q @ g], 1) * MM + [900 + 10 * c + (o % 97) * .1, 0]
        o += k
    return P[uni], F, U, N, [nappes[c].fin for c in C], [nappes[c].place for c in C]


def cuir(nappes, modele, cle, nom, rang, cotes=None):
    """Objet Blender : la moitie directe et son miroir, normales exactes des formes lisses."""
    V, F, U, N, fin, pl = assemble(nappes, modele, cle); VV, FF, UU, NN, M, PL = [], [], [], [], [], []; o = 0
    for c in cotes or COTES[rang]:
        A = pose(rang, c); H = V * MM @ A[:3, :3].T + A[:3, 3]; n = N @ A[:3, :3].T; VV.append(np.stack([H[:, 0], -H[:, 2], H[:, 1]], 1) * .0254); n = np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1); i = 0
        for f in F:
            k = len(f); s = list(range(k)) if np.linalg.det(A[:3, :3]) > 0 else [0] + list(range(1, k))[::-1]; FF.append([f[j] + o for j in s]); UU.append(U[i:i + k][s]); NN.append(n[i:i + k][s]); i += k
        M += fin; PL += pl; o += len(V)
    me = bpy.data.meshes.new(nom); me.from_pydata(np.concatenate(VV).tolist(), [], FF); w = me.uv_layers.new(name="UVMap"); w.data.foreach_set("uv", np.concatenate(UU).astype(np.float32).ravel()); noms = list(dict.fromkeys(M)); [me.materials.append(geo.matiere(m)) for m in noms]; me.polygons.foreach_set("material_index", [noms.index(m) for m in M]); me.polygons.foreach_set("use_smooth", [True] * len(FF))
    if min(PL) < 1: me.attributes.new("place", "FLOAT", "FACE").data.foreach_set("value", np.array(PL, np.float32))
    me.update(); me.normals_split_custom_set(np.concatenate(NN).tolist()); me.update(); ob = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(ob); ob["normales"] = "champ"; return ob


# ================================================================== bandes posees exactement sur les facettes du cuir
Peau = RS.Peau


def bande_sur(S, chemin, bande, large=None, n=1, leve=.12, u0=0.0, droit=False):
    """chemin : [(t, s), ...] sur la peau S. droit : les bords restent sur les lignes de la maille (bande parallele au profil) ; sinon ils sont a la vraie distance geodesique du chemin. Rend une Piece en pouces dans le repere du siege."""
    l = large or RB.B[bande]["haut_mm"]; C = np.asarray(chemin, float); t, y = C[:, 0], C[:, 1]; St, Ss, N = S.base(t, y); d = u(np.gradient(S(t, y), axis=0)); E0 = np.cross(N, d); m = n if n % 2 == 0 else 2 * n; k = max(1, int(math.ceil(l / m / 3.0))); G = {0: (t, y)}
    if droit:
        sg = 1.0 if (E0 * Ss).sum() > 0 else -1.0
        for i in range(1, m // 2 + 1):
            for e in (1, -1): G[e * i] = (t, y + sg * e * i * l / m)
    else:
        for sg in (1, -1):
            a, b, E = t.copy(), y.copy(), E0 * sg
            for i in range(m // 2):
                for _ in range(k):
                    A, B, N = S.base(a, b); E = u(E - (E * N).sum(1, keepdims=True) * N); aa, ab, bb = (A * A).sum(1), (A * B).sum(1), (B * B).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-6); x, z = (A * E).sum(1), (B * E).sum(1); h = l / m / k; a, b = a + h * (x * bb - z * ab) / D, b + h * (z * aa - x * ab) / D
                G[sg * (i + 1)] = (a, b)
    c = sorted(G); c = c if n % 2 == 0 else [c[0]] + [x for x in c[1:-1] if (x - c[0]) % 2 == 0] + [c[-1]]; T, Y = (np.stack([G[x][j] for x in c], 1) for j in (0, 1)); f = lambda A: A.reshape(T.shape + (3,)); N = f(S.base(T.ravel(), Y.ravel())[2]); P = f(S(T.ravel(), Y.ravel())) + N * leve; w = [(a, b) for a in (0, .2, .4, .6, .8, 1) for b in (0, .2, .4, .6, .8, 1)]
    for _ in range(6):                                    # aucune facette du cuir ne perce la bande : on souleve juste ce qu'il faut
        z = np.zeros(T.shape)
        for a, b in w: B = lambda A: (1 - a) * (1 - b) * A[:-1, :-1] + a * (1 - b) * A[1:, :-1] + (1 - a) * b * A[:-1, 1:] + a * b * A[1:, 1:]; t, y = B(T), B(Y); g = ((S(t.ravel(), y.ravel()).reshape(t.shape + (3,)) - B(P)) * u(B(N))).sum(-1) + .5 * leve; g = np.maximum(g, 0); z[:-1, :-1] = np.maximum(z[:-1, :-1], g); z[1:, :-1] = np.maximum(z[1:, :-1], g); z[:-1, 1:] = np.maximum(z[:-1, 1:], g); z[1:, 1:] = np.maximum(z[1:, 1:], g)
        if z.max() < .02: break
        P = P + N * np.minimum(z, .8)[..., None]
    return bande_g(P, bande, u0)


def bande_g(G, bande, u0=0.0, fin=None):
    """Grille (m, n, 3) en mm, de droite a gauche quand on avance, normale vers soi -> Piece en pouces, UV de la bande."""
    b = RB.B[bande]; m, n = G.shape[:2]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1))] / b["tuile_mm"] + u0; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))]; h = max(b["haut_mm"], d[-1]); v = b["v0"] + (b["v1"] - b["v0"]) * np.clip(.5 + (d - d[-1] / 2) / h, 0, 1); F, UV = [], []
    for i in range(m - 1):
        for t in range(n - 1): F.append((i * n + t, (i + 1) * n + t, (i + 1) * n + t + 1, i * n + t + 1)); UV.append([(L[i], v[t]), (L[i + 1], v[t]), (L[i + 1], v[t + 1]), (L[i], v[t + 1])])
    p = Piece().ajoute(G.reshape(-1, 3) * MM, F, UV, fin or ("couture" if b["decal"] else "bande")); p.sens = True; return p


# ================================================================== le cuir
def pieces_cuir():
    L = []; NM = {}
    for rang in ("MI", "AR"):
        a, na = RS.nappes_assise(rang); d, nd = RS.nappes_dossier(rang); t, nt = RS.nappes_tete(rang); NM[rang] = dict(a=a, d=d, t=t, n={n.nom: n for n in na + nd + nt})
    f = lambda r, g: [n for n in NM[r]["n"].values() if (n.grain == "CUIR_PERFORE") == g]
    for rang, noms, txt in (("MI", ("CABINE_SIEGES_PASSAGERS", "CABINE_SIEGES_PASSAGERS_PERFORE"), "intermédiaires"), ("AR", ("CABINE_SIEGES_ARRIERE", "CABINE_SIEGES_ARRIERE_PERFORE"), "arrière")):
        for g, nom in enumerate(noms):
            k = {} if rang == "MI" else dict(jumeau=("CABINE_SIEGES_PASSAGERS", "CABINE_SIEGES_PASSAGERS_PERFORE")[g]); L.append(dict(p=cuir(f(rang, bool(g)), f("MI", bool(g)), "cuir%d" % g, nom, rang), nom=nom, libelle=("Sièges %s : assise, dossier et appuie-tête en cuir" if not g else "Panneaux de cuir perforé des sièges %s") % txt, ref="[P] [M]", eclate=(0, 12, 0), atlas="S", detail="CUIR_PERFORE" if g else "CUIR", ouvert=1, **k))
    dos, nd = RS.nappe_dos("MI"); L.append(dict(p=cuir([nd], [nd], "dos", "CABINE_SIEGES_DOS", "MI"), nom="CABINE_SIEGES_DOS", libelle="Dos cousus des sièges intermédiaires", ref="[P] [E]", eclate=(0, 12, 6), atlas="S", detail="CUIR", ouvert=1))
    b = RS.nappes_bras(); L.append(dict(p=cuir([b[0]], [b[0]], "bras", "CABINE_ACCOUDOIRS_SIEGES", "MI"), nom="CABINE_ACCOUDOIRS_SIEGES", libelle="Accoudoirs des sièges intermédiaires, relevés contre les dossiers", ref="[P] [E]", eclate=(0, 15, 0), atlas="S", detail="CUIR"))
    L.append(dict(p=cuir([b[1]], [b[1]], "central", "CABINE_ACCOUDOIR_CENTRAL", "AR", (1,)), nom="CABINE_ACCOUDOIR_CENTRAL", libelle="Accoudoir central arrière, relevé entre les deux dossiers", ref="[P] [E]", eclate=(0, 15, 0), atlas="S", detail="CUIR"))
    return L, NM, (dos, nd), b


# ================================================================== rubans et surpiqures
def surpiqures(NM, dos, bras):
    """Tout en decalcomanies (planche U), le long des chemins de RS.traces : le ruban entre ses deux rangs, l'ourlet du bas des flancs, la double couture de l'appuie-tete, celles du dos et des accoudoirs."""
    O = dict(MI=[], AR=[], C=[]); u0 = 0.0
    for rang in ("MI", "AR"):
        for e in RS.traces(rang, *(NM[rang][k] for k in "adtn"), dos, bras):
            r = e["genre"] == "ruban"; p = bande_sur(e["S"], e["ch"], RUBAN if r else SURPIQURE, LARGE if r else None, e["n"], e["leve"], u0 if e.get("suite") else 0.0, e["droit"]); O["C" if e["nappe"] == "accoudoir_central" else rang].append(p); u0 = p.uv[-1][1][0]
    return somme([en_place(somme(O["MI"]), "MI"), en_place(somme(O["AR"]), "AR"), en_place(somme(O["C"]), "AR", (1,))])


# ================================================================== petites formes, en mm dans le repere du siege
def mm(C): return [tuple(float(a) * MM for a in p) for p in C]


def blo(C, z0, z1, c=.8, fin="noir_satin", bas=0.0, trous=(), fin_haut=None): return X.bloc(mm(C), z0 * MM, z1 * MM, c * MM, fin, bas * MM, [mm(t) for t in trous], fin_haut)


def tourne(profil, n, fin, **k): return revolution(mm(profil), n, fin, **k)


def rep(p, z, x=None): return X.repere(np.asarray(p, float) * MM, z, x)


def rec(l, h, r=0.0, cx=0.0, cy=0.0, pas=45): return X.rect(l, h, r, cx, cy, pas)


def cote_x(x, s):
    """Repere d'une plaque de cote : contour (z, y), epaisseur vers s.X."""
    return np.array([[0, 0, s, x * MM], [0, 1, 0, 0], [-s, 0, 0, 0], [0, 0, 0, 1.0]])


def plaque_x(C, x, s, e, c=.8, fin="noir_satin", trous=(), **k):
    f = lambda K: [(-s * z, y) for z, y in K]; return blo(f(C), 0, e, c, fin, trous=[f(t) for t in trous], **k).T(cote_x(x, s))


def fut(S, fin, bouts=(True, True)):
    """Volume tendu entre des sections (contours 3D en mm, meme nombre de points)."""
    S = [np.asarray(c, float) * MM for c in S]; k = len(S[0]); V = np.concatenate(S); l = np.mean([np.linalg.norm(np.roll(c, -1, 0) - c, axis=1) for c in S], 0); a = np.r_[0, np.cumsum(l)]; h = np.r_[0, np.cumsum([np.linalg.norm(S[i + 1] - S[i], axis=1).mean() for i in range(len(S) - 1)])]; F, UV = [], []
    for i in range(len(S) - 1):
        for j in range(k): m = (j + 1) % k; F.append((i * k + j, i * k + m, (i + 1) * k + m, (i + 1) * k + j)); UV.append([(a[j], h[i]), (a[j + 1], h[i]), (a[j + 1], h[i + 1]), (a[j], h[i + 1])])
    for b, i, sg in ((bouts[0], 0, -1), (bouts[1], len(S) - 1, 1)):
        if b: c = S[i]; e = u(c[1] - c[0]); n = u(np.cross(c[1] - c[0], c[2] - c[1])); g = np.cross(n, e); q = [i * k + j for j in range(k)]; q = q if sg > 0 else q[::-1]; F.append(tuple(q)); UV.append([(200 + 40 * sg + float((V[z] - c[0]) @ e), float((V[z] - c[0]) @ g)) for z in q])
    return Piece().ajoute(V, F, UV, fin)


def pan(l, h, c, x, y, z):
    """Contour a pans coupes, horizontal : l en X, h en Z, chanfrein c, centre (x, z), hauteur y."""
    a, b = l / 2, h / 2; return [(x + p, y, z + q) for p, q in ((-a + c, b), (a - c, b), (a, b - c), (a, -b + c), (a - c, -b), (-a + c, -b), (-a, -b + c), (-a, b - c))]


def pose_piece(p, M): return p.T(M)


# ================================================================== ceintures
W5 = np.array([-24.0, -12.0, 0.0, 12.0, 24.0])


def hauteur(c, XX, ZZ):
    """Hauteur Y du dessus de l'assise a la verticale des points (X, Z)."""
    k = int(np.argmax(c.E.q[:, 0])); T = np.interp(ZZ, c.E.q[:k, 0], c.E.s[:k]); q = np.linspace(0, 2.6, 261); Y = np.empty(XX.shape)
    for i in np.ndindex(XX.shape): P = c.dessus(np.full(261, T[i]), q * (1 if XX[i] >= 0 else -1), 0); Y[i] = np.interp(abs(XX[i]), np.abs(P[:, 0]), P[:, 1])
    return Y


def tranche(G, N, e):
    """Ajoute les deux chants d'une sangle : G (m, 5, 3), N normales, e epaisseur par ligne."""
    e = np.broadcast_to(np.asarray(e, float), len(G))[:, None]; return np.concatenate([(G[:, 0] - N * e)[:, None], G, (G[:, -1] - N * e)[:, None]], 1)


def sangle(G, N, e=EP_SANGLE, u0=0.0, bouts=(False, False)):
    """Sangle pleine : dessus G (m, 5, 3) en mm, N (m, 3) vers celui qui regarde, epaisseur e ; chants arrondis, dessous, et bouts coupes si demande. Le sens des faces est mesure, jamais suppose."""
    G = np.asarray(G, float); N = u(np.asarray(N, float)); m = len(G); e = np.broadcast_to(np.asarray(e, float), m)[:, None]; E = u(G[:, 4] - G[:, 0]); a, b = G[:, 0], G[:, 4]; r = np.minimum(.6, .3 * e); L = [a + E * r, G[:, 1], G[:, 2], G[:, 3], b - E * r, b - N * r, b - N * (e - r), b - E * r - N * e, a + E * r - N * e, a - N * (e - r), a - N * r]
    Q = np.stack(L, 1); x = np.array([-23.4, -12, 0, 12, 23.4, 23.8, 23.8, 23.4, -23.4, -23.8, -23.8]); B = RB.B[SANGLE]; v = B["v0"] + (B["v1"] - B["v0"]) * (.5 + x / 48.0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 2], axis=0), axis=1))] / B["tuile_mm"] + u0; F, UV = [], []
    for i in range(m - 1):
        for j in range(11): k = (j + 1) % 11; F.append((i * 11 + j, (i + 1) * 11 + j, (i + 1) * 11 + k, i * 11 + k)); UV.append([(s[i], v[j]), (s[i + 1], v[j]), (s[i + 1], v[k]), (s[i], v[k])])
    V = Q.reshape(-1, 3); q = np.array([F[i * 11 + j] for i in range(m - 1) for j in (1, 2)]); n = np.cross(V[q[:, 1]] - V[q[:, 0]], V[q[:, 3]] - V[q[:, 0]]); sg = float((n * np.repeat((N[:-1] + N[1:]) / 2, 2, 0)).sum())
    for i, o in ((0, -1), (m - 1, 1)):
        if bouts[0 if i == 0 else 1]: f = [i * 11 + j for j in range(11)][::o]; F.append(tuple(f)); UV.append([(s[i] + .004 * (k % 11 > 5), v[k % 11]) for k in f])
    if sg < 0: F = [f[::-1] for f in F]; UV = [w[::-1] for w in UV]
    p = Piece().ajoute(V * MM, F, UV, "bande"); p.sens = True; return p


def ventrale(c, dy):
    """Sangle de hanche : elle sort en biais du pli cote paroi, passe le bourrelet, s'affaisse dans le creux de l'assise puis remonte vers la languette. Rend (Piece, centre de la fente, axe)."""
    R_ = RS.Courbe([(178, -34), (163, -14), (145, 5), (122, 23), (92, 37), (52, 43), (10, 40), (-30, 32), (-70, 24)]); l_ = np.r_[0, 9, 18, 27, 36, 46, 57, 69, 82, 96, 112, 130, 148, 166, 184, 202, 219, 235, 249, 261, R_.L]; K_ = R_.P(l_); xs, zc = K_[:, 0], K_[:, 1]; T = R_.T(l_); Wd = np.stack([T[:, 1], -T[:, 0]], 1)
    XX, ZZ = xs[:, None] + W5 * Wd[:, :1], zc[:, None] + W5 * Wd[:, 1:]; Y = hauteur(c, XX, ZZ); b = (Y * W5).sum(1) / (W5 * W5).sum(); a = Y.mean(1); a = a + np.maximum((Y - a[:, None] - b[:, None] * W5).max(1), 0)      # la sangle reste droite en travers
    d = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(a)))]; H = a.copy()
    for i in range(1, len(a) - 1): H[i] = max(a[i], max(a[p] + (a[q] - a[p]) * (d[i] - d[p]) / (d[q] - d[p]) for p in range(i) for q in range(i + 1, len(a))))
    f = .42 * H + .58 * a
    for _ in range(3): f[1:-1] = .25 * f[:-2] + .5 * f[1:-1] + .25 * f[2:]; f = np.maximum(f, a)
    f = f + EP_SANGLE + .3; S0 = np.array([-71.5, 394.0 + dy, 24.0]); j = xs < 50; x1 = 45.0; y1 = float(np.interp(-x1, -xs, f)); p1 = float((np.interp(-x1 - 8, -xs, f) - np.interp(-x1 + 8, -xs, f)) / 16); t = (x1 - xs[j]) / (x1 + 71.5); L = x1 + 71.5; h = (1 + 2 * t) * (1 - t) ** 2 * y1 + t * (1 - t) ** 2 * p1 * L + t * t * (3 - 2 * t) * S0[1] + t * t * (t - 1) * .42 * L; f[j] = np.maximum(h, a[j] + EP_SANGLE + .3); b[j] = b[j] * (1 - lisse(t, 0, .6))
    G = np.stack([XX, f[:, None] + b[:, None] * W5 + .45 * (1 - (W5 / 24) ** 2), ZZ], -1); D = u(np.gradient(G[:, 2], axis=0)); E = u(G[:, 4] - G[:, 0]); N = u(np.cross(E, D)); N = N * np.sign(N[:, 1:2]); e = EP_SANGLE + 1.0 * lisse(xs, -28, -36)      # doublee par la couture pres de la languette
    der = G[-1:] + u(G[-1:, 2] - G[-2:-1, 2])[:, None] * 2.5 - np.array([0, 3.2, 0]); G = np.concatenate([G, der]); N = np.vstack([N, N[-1:]]); e = np.r_[e, .8]; p = sangle(G, N, e, bouts=(True, True))
    return p, S0


def boucle(S0):
    """Boucle : manchon noir raide qui sort du pli cote allee, corps chrome a poussoir, languette d'inox dont la fente tient la sangle. S0 : centre de la fente."""
    e1 = u([1, .09, .31]); n = u(np.array([0, 1.0, 0]) - e1[1] * e1); Pb = S0 - e1 * 65.5; M = rep(Pb, n, np.cross(e1, n)); p = blo(rec(45, 48, 7, 0, 24), -8, 8, 2.4, "chrome", 2.2).T(M) + blo(rec(33, 31, 4, 0, 27), 7.4, 8.4, .4, "noir_satin").T(M) + blo(rec(26, 17, 3, 0, 31), 8.0, 10.6, 1.1, "plastique_noir").T(M)
    C = X.adouci([(-15, 44), (15, 44), (15, 54), (30, 57.5), (30, 75), (-30, 75), (-30, 57.5), (-15, 54)], [1, 1, 5, 5, 6, 6, 5, 5], 30); p += blo(C, -1.4, 1.4, .5, "inox_poli", .4, [rec(51, 7, 3.2, 0, 65.5)]).T(M); e0 = u([.80, .54, .26]); P1 = Pb - e1 * 4 - e0 * 2; P0 = P1 - e0 * 86
    p += blo(rec(35, 21, 6), 0, 86, 2.6, "plastique_noir", 2.6).T(rep(P0, e0, np.cross(e0, n))) + blo(rec(27, 5, 1.5), 82, 100, .5, "cuir_noir").T(rep(P0, e0, np.cross(e0, n))); return p, M


def bretelle(d, rang):
    """Bretelle rangee comme sur la photo 11 du vrai 960 : elle sort du renvoi chrome au sommet de l'epaule, cote paroi, passe la crete, tient une boucle de reglage chromee d'ou pend la languette, puis descend souplement sur le bourrelet, doublee jusqu'a son passant noir, et rentre dans le pli de l'assise a cote de la sangle de hanche. Rend (sangle, metal)."""
    e = d.E; h = lambda v: e.ou(1, v); f = lambda v: e.ou(0, v, h(480)); V = lambda P: RS.dossier_vers_siege(P, rang); XL = np.linspace(-24, 24, 9); hs = np.array([0, 60, 150, 260, 345, 372, 520.0]); x_ = lambda v: np.interp(v, hs, [157, 157, 156, 154, 151.5, 151, 151])
    def peau_(t, x):                                      # points du cuir (ce que la maille suit), aux abscisses t et aux distances x de l'axe du siege
        t = np.asarray(t, float); q = np.linspace(1, 2, 121); P = d.dessus(t[:, None], q[None], 1); k = np.array([np.interp(a, r[:, 0], q) for a, r in zip(x, P)]) if x.ndim == 2 else None; return V(d.dessus(np.repeat(t, x.shape[1]), k.ravel(), 1)).reshape(x.shape + (3,))
    def pose_(ts, haut, tend=.5, large=1.0, vague=None):
        """Dessus d'une sangle posee sur le cuir : droite ou presque en travers, tendue en long au-dessus des creux. Rend G (m, 5, 3), N."""
        ts = np.asarray(ts, float); x0 = x_(np.array([e.P(t)[1] if t < h(480) else 520.0 for t in ts])); S = peau_(ts, x0[:, None] + XL[None] * large); E = u(S[:, -1] - S[:, 0]); mid = S[:, 4]; D = u(np.gradient(mid, axis=0)); N = u(np.cross(E, D)); C = V(np.array([[0, 300.0, 0], [0, 300.0, 100]])); N = N * np.sign(N[0] @ (C[1] - C[0])); y = ((S - mid[:, None]) * N[:, None]).sum(-1)
        cb = np.array([np.polyfit(XL, r, 2)[0] for r in y]); cb = .7 * np.clip(cb, -.012, .012); pt = np.array([np.polyfit(XL, r, 1)[0] for r in y]); z = (y - pt[:, None] * XL - cb[:, None] * XL ** 2).max(1)      # la plus basse place ou rien ne perce
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; Q = mid + N * z[:, None]; H = np.zeros(len(ts))                                                                                                       # corde tendue par-dessus les creux
        for i in range(1, len(ts) - 1):
            for a in range(max(0, i - 7), i):
                for b in range(i + 1, min(len(ts), i + 8)): w = (l[i] - l[a]) / (l[b] - l[a]); H[i] = max(H[i], (Q[a] * (1 - w) + Q[b] * w - Q[i]) @ N[i])
        H = np.minimum(H, 9.0) * tend
        for _ in range(2): H[1:-1] = np.maximum(.25 * H[:-2] + .5 * H[1:-1] + .25 * H[2:], 0)
        z = z + H + np.asarray(haut, float) + (0 if vague is None else vague); X5 = W5 * large; return mid[:, None] + E[:, None] * X5[None, :, None] + N[:, None] * (z[:, None] + pt[:, None] * X5 + cb[:, None] * X5 ** 2 + .25 * (1 - (X5 / 24) ** 2))[..., None], N
    ep = EP_SANGLE; tb = h(372.0); o = tb - 12
    # 1. de l'epaule a la barre haute de la boucle, et retour cousu par-dessus
    ts = np.array([tb - 1.5, tb + 2, tb + 6, tb + 12, tb + 20, h(400), h(416), h(432), h(448), h(463), h(476), h(488), f(-45), f(-56), f(-68), f(-77), f(-84), f(-88)]); G, N = pose_(ts, ep + np.array([4.0, 4.2, 3.4, 1.6, .5] + [.3] * 11 + [1.4, -2.0]), .3); s = sangle(G, N, bouts=(True, True))
    t2 = np.array([tb - 1.0, tb + 3, tb + 9, tb + 18, tb + 32, tb + 46]); G, N = pose_(t2, 2 * ep + np.array([5.4, 4.6, 3.0, 1.4, .7, .6]), .3, .97); s += sangle(G, N, u0=.37, bouts=(True, True))
    # 2. le brin qui descend : tendu sur le bourrelet, un peu de mou au-dessus du pli
    ts = np.r_[o - 11, o - 15, o - 21, np.linspace(o - 32, h(40), 19), h(28), h(16), h(4), h(-8), h(-20)]; v = (o - ts) / (o - h(40)); mou = 1.5 * np.sin(math.pi * np.clip(v, 0, 1)) ** 2 + 1.6 * RS.cloche(v, .72, .2) + 1.0 * RS.cloche(v, .38, .16); hh = np.full(len(ts), ep + .3); hh[:3] += [3.6, 3.0, 1.2]; hh[-1] -= 1.5; G, N = pose_(ts, hh, .5, vague=mou); s += sangle(G, N, u0=.11, bouts=(True, True))
    n2 = 9; G2 = G[:n2] + N[:n2, None] * (ep + .25); G2[:, :] = G2[:, 2:3] + (G2 - G2[:, 2:3]) * .965; s += sangle(G2, N[:n2], u0=.53, bouts=(True, True))      # sangle doublee, de la boucle au passant
    def ici(G, N, i, dz): ex = u(G[i, 4] - G[i, 0]); y = u(np.cross(N[i], ex)); return rep(G[i, 2] + N[i] * dz, np.cross(ex, y), ex)
    # 3. boucle de reglage : cadre chrome a deux fentes et barre, sur le nu du cuir
    x0 = float(x_(np.array(372.0))); P = np.array([peau_(np.array([o + k, o + k + .01]), np.full((2, 9), x0) + XL)[0] for k in (-6, 6)]); y = u(P[1].mean(0) - P[0].mean(0)); ex = u(P[0][-1] - P[0][0]); z = u(np.cross(ex, y)); C = V(np.array([[0, 300.0, 0], [0, 300.0, 100]])); z = z * np.sign(z @ (C[1] - C[0])); ex = np.cross(y, z); c0 = P.reshape(-1, 3).mean(0); c0 = c0 + z * (((P.reshape(-1, 3) - c0) @ z).max() + .6); M = rep(c0, z, ex)
    m = blo(rec(63, 36, 7, pas=30), 0, 4.2, 1.2, "chrome", .6, [rec(50.5, 7.5, 2.6, 0, 9.5), rec(50.5, 7.5, 2.6, 0, -9.5)]).T(M) + blo(rec(52, 6.5, 2.6, pas=30), 4.0, 6.2, 1.0, "chrome").T(M)
    # 4. languette d'inox posee sur la sangle, sous la boucle : semelle a fente, col, plaque percee
    k = 3; Ml = ici(G2, N, k, .5); C_ = X.adouci([(-29, 15), (29, 15), (29, -1), (15.5, -8), (15.5, -36), (-15.5, -36), (-15.5, -8), (-29, -1)], [4, 4, 5, 5, 4, 4, 5, 5], 30); m += blo(C_, 0, 2.4, .7, "inox_poli", .3, [rec(48, 5.5, 2.4, 0, 8.0), rec(14, 13, 1.8, 0, -24)]).T(Ml) + blo(rec(56, 9, 3, 0, -.5, pas=30), 2.2, 5.4, 1.6, "plastique_noir").T(Ml)
    # 5. passant noir qui serre les deux epaisseurs
    Mp = ici(G2, N, n2 - 2, .0); m += (blo(rec(55, 15, 3.0, pas=30), -.2, 2.0, .8, "plastique_noir") + blo(rec(3.0, 15, .8, 26.0, 0), -5.2, .4, .4, "plastique_noir") + blo(rec(3.0, 15, .8, -26.0, 0), -5.2, .4, .4, "plastique_noir")).T(Mp)
    # 6. renvoi d'epaule
    t = f(-86); P = np.array([V(d.dessus(np.array([t + k]), np.array([1.5]), 0))[0] for k in (-4, 4)]); g = peau_(np.array([t, t + .01]), np.array([[151.0], [151.0]]))[0, 0]; y = u(P[1] - P[0]); ex = np.array([1.0, 0, 0]); M = rep(g, np.cross(ex, y), ex)
    m += blo(rec(66, 25, 7, pas=30), -1.5, 2.6, 1.0, "chrome", 0, [rec(52, 9, 4)]).T(M) + blo(rec(56, 13, 2), -2.2, -.2, .3, "noir_mat").T(M); return s, m


def rouleau():
    """Fin de sangle enroulee sous le coin arriere de l'assise (photo 20)."""
    n = 40; a = np.linspace(0, 3.3 * 2 * math.pi, n); r = 7.5 + 9.0 * a / a[-1]; o = np.array([219.0, 262.0]); P = np.stack([o[0] + r * np.sin(a + 1.2), o[1] - r * np.cos(a + 1.2)], 1); P = np.vstack([P, P[-1] + np.array([[-3, 14], [-9, 30]])]); z = np.array([-50.0, -2.0]); G = np.stack([np.stack([np.repeat(p[0], 2), np.repeat(p[1], 2), z], 1) for p in P]); return bande_g(G, SANGLE) + bande_g(G[:, ::-1], SANGLE)


# ================================================================== charnieres, pieds, sacoche, facade
def charniere(rang, s):
    """Bras noir a chant poli qui tient le dossier, avec son pivot et son moyeu a trois vis (photo 20). s : +1 cote paroi, -1 cote allee."""
    (z, y), (zp, yp) = dict(AR=((-75, 323), (-98, 405)), MI=((-54, 262), (-80, 336)))[rang]; C = X.enveloppe([(zp, yp, 13), (z + 29, y + 8, 5), (z - 40, y + 24, 5), (z - 17, y - 36, 5), (z, y - 47, 5)], 12); x = 200.0; p = plaque_x(C, s * x, s, 6.0, 1.3, "alu_poli_ext", fin_haut="noir_satin"); M = lambda a, b: cote_x(s * (x + 6.0), s) @ tra(-s * a * MM, b * MM, 0)
    p += tourne([(0, 15.5), (1.7, 15.0), (1.7, 4.8), (-1.2, 4.4), (-1.2, 0)], 18, "inox_poli", fins=["inox_poli", "inox_poli", "noir_mat", "noir_mat"]).T(M(z, y)); vis = [((s * (x + 7.8), y + 9.8 * math.sin(a), z + 9.8 * math.cos(a)), (s, 0, 0)) for a in (.5, 2.6, 4.7)]
    if rang == "AR": p += tourne([(0, 10.8), (1.5, 10.3), (1.5, 8.4), (.5, 8.2), (.5, 6.2), (1.9, 5.6), (1.9, 2.4), (.9, 0)], 14, "chrome", fins=["chrome", "chrome", "noir_mat", "noir_mat", "chrome", "chrome", "noir_mat"]).T(M(zp, yp))
    return p, vis


def patin(x, z, s=1):
    """Patin serre sur le rail, avec son verrou chrome."""
    p = blo(rec(36, 72, 6), 0, 13, 2.2, "noir_satin").T(rep((x, 3.0, z), (0, 1, 0), (1, 0, 0))); return p + tourne([(0, 5.5), (17.0, 5.5), (18.0, 4.5), (18.0, 0)], 10, "chrome").T(rep((x, 3.0, z + 24 * s), (0, 1, 0), (1, 0, 0)))


def coussinet(L, H, b, n, m, fin, M):
    """Panneau garni : bombe de b mm, bords roules ; repere M (x en largeur, y en hauteur, z vers soi), en mm."""
    x = np.r_[-1, -.985, -.95, np.linspace(-.86, .86, n), .95, .985, 1]; y = np.r_[-1, -.96, -.86, np.linspace(-.62, .62, m), .86, .96, 1]; Xg, Yg = np.meshgrid(x, y, indexing="ij"); d = np.minimum((1 - np.abs(Xg)) * L / 2, (1 - np.abs(Yg)) * H / 2); Z = b * (1 - Xg ** 4) * (1 - Yg ** 4) + 7.0 * np.sqrt(np.clip(1 - (1 - np.clip(d / 7.0, 0, 1)) ** 2, 0, 1)); P = np.stack([Xg * L / 2, Yg * H / 2, Z], -1); a, c = Xg.shape; V = P.reshape(-1, 3) * MM; F, UV = [], []
    for i in range(a - 1):
        for j in range(c - 1): q = (i * c + j, (i + 1) * c + j, (i + 1) * c + j + 1, i * c + j + 1); F.append(q); UV.append([(float(V[k][0]), float(V[k][1])) for k in q])
    p = Piece().ajoute(V, F, UV, fin); return p.T(M)


def base_mi():
    """Socle d'un siege intermediaire (photo 03) : flanc noir et flasque polie cote allee, jambes effilees, patins sur les deux rails. Rend (metal, cuir, vis)."""
    p = Piece(); vis = []; xa, xb = -176.5, 80.0
    p += plaque_x([(-14, 17), (292, 17), (292, 262), (-14, 262)], -193.0, -1, 3.5, .8, "noir_satin") + plaque_x([(-14, 17), (292, 17), (292, 262), (-14, 262)], 97.0, 1, 3.5, .8, "noir_satin")
    fl = X.adouci([(-10, 262), (330, 262), (330, 214), (306, 192), (58, 192), (-10, 218)], [2, 2, 10, 14, 14, 8], 30); lo = rec(46, 36, 5, 150, 228, 30); p += plaque_x(fl, -196.5, -1, 2.4, .7, "alu_poli_ext", [lo]) + plaque_x(rec(52, 42, 4, 150, 228), -190.0, -1, 1.0, .2, "noir_mat") + plaque_x(rec(9, 27, 2.5, 150, 230), -191.0, -1, 7.5, 1.6, "inox_poli") + plaque_x(rec(30, 6, 1.5, 150, 219), -191.0, -1, 4.5, .8, "chrome")
    vis += [((-198.9, y, z), (-1, 0, 0)) for z, y in ((8, 236), (92, 206), (288, 210))]
    for x0, x1, c in ((-196.6, xa, 1), (xb + 20.1, xb, -1)):                         # jambes avant : larges en haut, effilees, aretes a pans coupes
        a, b = (x0 + c * 38, x0 + c * 27); p += fut([pan(54, 50, 9, x0 + c * 27, 14, 306), pan(60, 52, 9, x0 + c * 30, 60, 307), pan(76, 56, 9, a, 212, 309), pan(78, 60, 9, x0 + c * 39, 246, 311)], "noir_satin")
        p += fut([pan(40, 44, 7, x1, 14, 40), pan(44, 50, 7, x1, 246, 44)], "noir_satin", (False, False)) + patin(x1, 306, 1) + patin(x1, 40, -1)
    p += blo(rec(300, 26, 4, -49, 0), 0, 26, 1.5, "noir_satin").T(rep((0, 214, 300), (0, 0, -1), (-1, 0, 0)) @ tra(0, 0, 0)) + blo(rec(214, 160, 5, 0, 0), 0, 2, .4, "noir_mat").T(rep((-48, 105, 60), (0, 0, 1), (1, 0, 0)))
    # sacoche de cuir noir entre les jambes : caisse souple, bord haut borde, rabat
    cx, l, y0, y1 = -48.5, 180.0, 24.0, 168.0; M = rep((cx, (y0 + y1) / 2, 296), (0, 0, 1), (1, 0, 0)); q = coussinet(l, y1 - y0, 11, 5, 4, "cuir_noir", M)
    for sg in (-1, 1): q += fut([[(cx + sg * (l / 2 - 1), y0 + 2, 300), (cx + sg * l / 2, y1, 300), (cx + sg * (l / 2 - 5), y1 + 3, 236), (cx + sg * (l / 2 - 5), y0 + 2, 236)], [(cx + sg * (l / 2 - 5), y0 + 3, 299), (cx + sg * (l / 2 - 5), y1 - 1, 299), (cx + sg * (l / 2 - 9), y1 + 1, 237), (cx + sg * (l / 2 - 9), y0 + 3, 237)]], "cuir_noir")
    x = np.linspace(-1, 1, 9); b = 11 * (1 - x ** 4); R = [np.stack([cx + x * (l / 2 - 2), np.full(9, y1 + 6 - 2.5 * (1 - x * x)), np.full(9, 238.0)], 1), np.stack([cx + x * (l / 2 - 1), np.full(9, y1 + 5 - 1.5 * (1 - x * x)), 285 + .3 * b], 1), np.stack([cx + x * l / 2, np.full(9, y1 + 2.5), 301 + .7 * b], 1), np.stack([cx + x * l / 2, np.full(9, y1 - 5.0), 306.5 + b], 1), np.stack([cx + x * l / 2, y1 - 24 - 5 * (1 - x * x), 307 + b], 1), np.stack([cx + x * l / 2, y1 - 40 - 9 * (1 - x ** 4), 306 + b], 1), np.stack([cx + x * l / 2, y1 - 41 - 9 * (1 - x ** 4), 303.5 + b], 1)]
    G = np.stack(R); V = G.reshape(-1, 3) * MM; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 4], axis=0), axis=1))] * MM; F, UV = [], []
    for i in range(6):
        for j in range(8): F.append((i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1)); UV.append([(x[j] * l / 2 * MM, -lv[i]), (x[j] * l / 2 * MM, -lv[i + 1]), (x[j + 1] * l / 2 * MM, -lv[i + 1]), (x[j + 1] * l / 2 * MM, -lv[i])])
    r = Piece().ajoute(V, F, UV, "cuir_noir"); q += r; bord = lambda k, dz: np.stack([cx + x * l / 2 * .985, y1 - 35 - 9 * (1 - x ** 4) + k, 306.6 + b + dz], 1); cout = [(bord(0, .4)[::-1], (0, 0, 1), "couture_sombre")]
    return p, q, vis, cout


def garni(profil, L, b, nx, fin, R=0.0, roule=6.0, pas=60.0):
    """Panneau garni de cuir : profil (z, y) parcouru l'exterieur a droite, coins arrondis au rayon R, tendu sur la largeur L, bombe de b mm, bords roules."""
    Q = np.array(RS.conge(profil, R, 14)); C = RS.Courbe(Q, lisse_=False); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.unique(np.concatenate([np.linspace(p, q, max(1, int(math.ceil((q - p) / pas))) + 1) for p, q in zip(t[:-1], t[1:])])); x = np.r_[-1, -.985, -.94, np.linspace(-.8, .8, nx), .94, .985, 1]; T, Xg = np.meshgrid(t, x, indexing="ij"); d = (1 - np.abs(Xg)) * L / 2; e = np.minimum(T, C.L - T); z = b * (1 - Xg ** 4) * RS.lisse(e, 0, 25) + roule * np.sqrt(np.clip(1 - (1 - np.clip(d / roule, 0, 1)) ** 2, 0, 1)); m = -u(C.N(np.clip(T - 1.5, 0, C.L)) + C.N(np.clip(T + 1.5, 0, C.L))); P = C.P(T) + m * z[..., None]
    n, k = Xg.shape; V = np.stack([Xg * L / 2, P[..., 1], P[..., 0]], -1).reshape(-1, 3) * MM; F, UV = [], []
    for i in range(n - 1):
        for j in range(k - 1): q = (i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j); F.append(q); UV.append([(float(V[a][0]), float(T[a // k, a % k]) * MM) for a in q])
    return Piece().ajoute(V, F, UV, fin)


def glissiere(x, s):
    """Glissiere au sol d'un siege arriere : capot de la couleur du cuir, bout arrondi, dessus noir a rainures (photo 22, harmonie Oslo)."""
    c = X.adouci([(-26, -158), (26, -158), (26, 154), (-26, 154)], [3, 3, 15, 15], 24); M = rep((x, 6.0, 138.0), (0, 1, 0), (1, 0, 0)); cap = blo([(p, -q) for p, q in c], 0, 53, 4.0, "cuir_clair").T(M); D = [(-18, 0), (-18, 2.0), (-17, 2.8)]
    for g in (-6, 6): D += [(g - 1.7, 2.8), (g - 1.2, .4), (g + 1.2, .4), (g + 1.7, 2.8)]
    D += [(17, 2.8), (18, 2.0), (18, 0)]; r = fut([[(x + a, 58.6 + b, z) for a, b in D[::-1]] for z in (-14.0, 283.0)], "anodise_noir"); return cap, r


def base_ar():
    """Socle d'un siege arriere (photos 20, 22, 23) : flasques polies sous le cuir, flancs noirs qui descendent vers l'avant, caisson garni pose au sol entre deux glissieres rainurees. Rend (metal, cuir, vis)."""
    p = Piece(); q = Piece(); vis = []; fl = X.adouci([(-20, 300), (335, 300), (338, 196), (300, 190), (-20, 246)], [3, 3, 6, 10, 3], 30)
    for s, bas in ((1, [(340, 58), (322, 46), (-46, 202)]), (-1, [(340, 140), (-46, 206)])):      # cote paroi le flanc descend presque jusqu'au sol ; cote allee, un longeron
        p += plaque_x(fl, s * 199.0, s, 2.2, .6, "alu_poli_ext"); lon = X.adouci([(340, 193)] + bas + [(-46, 252)], [5, 12, 16, 6, 5] if s > 0 else [5, 8, 6, 5], 45); p += plaque_x(lon, s * 185.0, s, 13.0, 1.6, "noir_satin", bas=1.6); vis += [((s * 201.3, y, z), (s, 0, 0)) for z, y in ((2, 262), (322, 214), (160, 236))]
        cap, r = glissiere(s * 143.0, s); q += cap; p += r
        p += fut([pan(32, 40, 6, s * 146, 57, 6), pan(32, 40, 6, s * 149, 80, 4), pan(24, 38, 5, s * 187, 190, -12), pan(20, 34, 5, s * 189, 236, -16)], "noir_satin", (False, False)) + fut([pan(32, 34, 6, s * 146, 57, 232), pan(32, 34, 6, s * 150, 78, 232), pan(22, 32, 5, s * 184, 150, 230), pan(18, 30, 5, s * 188, 196, 230)], "noir_satin", (False, False))
        q += blo(X.rect(58, 60, 9, 0, 0, 30), 0, 82, 5.0, "cuir_clair").T(rep((s * 160, 190, 292), (0, 1, 0), (1, 0, 0)))      # sabots garnis sous l'avant du coussin
    q += garni([(281, 7), (283, 116), (40, 119)], 230, 4.0, 7, "cuir_clair", 26.0); p += blo(rec(226, 96, 3), 0, 30, 1.0, "noir_mat").T(rep((0, 58, 225), (0, 0, 1), (1, 0, 0))); return p, q, vis


def interrupteur(c, x, y):
    """Chauffage du siege, en bas du bord avant cote allee : cadre chrome pose sur le cuir, platine noire, bascule. Rend (Piece, repere de la platine)."""
    t = c.E.ou(1, y, c.E.ou(0, 430)); q = np.linspace(1, 2, 200); k = float(np.interp(-x, -c.dessus(np.full(200, t), -q, 0)[:, 0], q)); f = lambda a, b: c.dessus(np.array([t + a]), np.array([-k + b]), 0)[0]; P = f(0, 0); n = u(np.cross(f(3, 0) - f(-3, 0), f(0, .05) - f(0, -.05))); n = n * np.sign(n[2]); ex = u(np.array([1.0, 0, 0]) - n[0] * n); M = rep(P + n * .2, n, ex)
    p = blo(rec(48, 32, 5.5, pas=30), -2.5, 3.2, 1.3, "chrome", 0, [rec(39, 23, 2.5)]).T(M) + blo(rec(41, 25, 2.5), -2.0, 1.2, .2, "noir_mat").T(M); C = [(-6.2, 1.0), (6.2, 1.0), (6.2, 3.0), (3.4, 4.2), (0, 3.0), (-3.4, 4.2), (-6.2, 3.0)]; Mb = M @ tra(0, 3.4 * MM, 0) @ rot("Y", 90) @ rot("Z", 90); p += X.bloc(mm(C), -14 * MM, 14 * MM, .5 * MM, "plastique_noir", .5 * MM).T(Mb); return p, M


def chape():
    """Chape noire de l'accoudoir central, entre les deux assises, avec son axe chrome."""
    x0 = -10.1 * IN; p = plaque_x(X.adouci([(22, 398), (66, 398), (58, 352), (44, 306), (4, 306), (6, 344)], [2, 2, 10, 8, 8, 12], 30), x0 - 12, 1, 24.0, 2.4, "noir_satin")
    for s in (1, -1): p += tourne([(0, 9.5), (1.6, 9.5), (2.6, 8.4), (2.6, 0)], 16, "chrome").T(cote_x(x0 + s * 12.0, s) @ tra(-s * 38 * MM, 366 * MM, 0))
    return p


def capuchon(b):
    """Embout chrome de l'accoudoir central, avec son insert noir (photo 20)."""
    B = b.i["b"]; L = B.L; P = np.linspace(0, 2 * math.pi, 33)[:-1]; P = np.array(sorted([a for k in range(4) for a in k * math.pi / 2 + np.radians([0, 30, 40, 45, 50, 60])])); ts = [L - 40, L - 39, L - 5.0, L - 1.6, L - .3]; e = [.4, 1.5, 1.5, 1.4, .9]; S = []
    for t, d in zip(ts, e): K = B.F(np.full(len(P), t), P); m = K.mean(0); r = K - m; w = np.linalg.norm(r, axis=1, keepdims=True); K = m + r * (w + d) / w + np.array([0, 1.0, 0]) * (.9 if t > L - 1 else 0); S.append(RS.dossier_vers_siege(K, "AR"))
    p = fut(S, "chrome", (False, True)); x = np.linspace(-.72, .72, 7); I = []
    for t in (L - 33, L - 32.4, L - 8.6, L - 8): a = 1.5 * math.pi + x * .55; K = B.F(np.full(7, t), a); m = B.F(np.full(24, t), P).mean(0); r = K - m; w = np.linalg.norm(r, axis=1, keepdims=True); I.append(RS.dossier_vers_siege(m + r * (w + (1.95 if L - 32.6 < t < L - 8.2 else 1.45)) / w, "AR"))
    G = np.stack(I); V = G.reshape(-1, 3) * MM; F = [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(3) for j in range(6)]; l = np.linalg.norm(G[1, -1] - G[1, 0]) * MM; h = np.array([0, .6, 24.4, 25]) * MM; UV = [[(300 + l * j / 6, h[i]), (300 + l * (j + 1) / 6, h[i]), (300 + l * (j + 1) / 6, h[i + 1]), (300 + l * j / 6, h[i + 1])] for i in range(3) for j in range(6)]; n = np.cross(V[1] - V[0], V[7] - V[0]); sgn = n[2] > 0; F = F if sgn else [f[::-1] for f in F]; UV = UV if sgn else [w[::-1] for w in UV]; q = Piece().ajoute(V, F, UV, "noir_brillant"); return p, q


def coque():
    """Coque de carbone des dossiers arriere : le panneau du dos, decale de 2,5 mm, avec un retour sur les cotes et dessous, a l'ourlet des flancs. UV en pouces (planche X repetee)."""
    c = RS.dossier("AR"); D = RS.Dos(c, "AR", 2.5); o = lambda v: D.C.ou(1, v, D.C.ou(0, -100)); ts = np.array([o(75), o(80), o(150), o(240), o(330), o(420), o(449), o(460), D.C.ou(0, -97, o(456)), D.C.ou(0, -80, o(456))]); x = np.array([-1, -.975, -.90, -.6, -.2, .2, .6, .90, .975, 1.0]); T, Q = np.meshgrid(ts, x, indexing="ij"); G = D.F(T, Q); G = np.concatenate([G[:1] + np.array([0, -2.5, 26.0]), G[:1] + np.array([0, -2.5, 3.0]), G]); G = np.concatenate([G[:, :1] + np.array([-1.2, 0, 16.0]), G, G[:, -1:] + np.array([1.2, 0, 16.0])], 1); G = RS.dossier_vers_siege(G, "AR"); a, b = G.shape[:2]; V = G.reshape(-1, 3) * MM; lt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 5], axis=0), axis=1))] * MM; lx = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[4], axis=0), axis=1))] * MM; F, UV = [], []
    for i in range(a - 1):
        for j in range(b - 1): F.append((i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j)); UV.append([(lx[j], lt[i]), (lx[j + 1], lt[i]), (lx[j + 1], lt[i + 1]), (lx[j], lt[i + 1])])
    k = 4 * (b - 1) + 5; q = F[k]; n = np.cross(V[q[1]] - V[q[0]], V[q[3]] - V[q[0]])
    if n[2] > 0: F = [f[::-1] for f in F]; UV = [w[::-1] for w in UV]
    p = Piece().ajoute(V, F, UV, "composite_noir"); p.sens = True; return p


def quincaillerie(NM, bras):
    """Ceintures, charnieres, socles, interrupteurs, embout : une moitie dessinee, l'autre en miroir, memes UV."""
    S, B, C, F_, Q, I, vis, cout = ([] for _ in range(8)); ET = []
    for rang in ("MI", "AR"):
        c, d = NM[rang]["a"], NM[rang]["d"]; dy = 0.0 if rang == "MI" else -9.0; v, S0 = ventrale(c, dy); b, Mb = boucle(S0); s, m = bretelle(d, rang); sg = v + s
        if rang == "AR": sg += rouleau()
        S.append(en_place(sg, rang)); B.append(en_place(b + m, rang)); h = [charniere(rang, k) for k in (1, -1)]; C.append(en_place(somme([x[0] for x in h]), rang)); V = [y for x in h for y in x[1]]
        if rang == "MI": p, q, w, ct = base_mi(); cout = ct
        else: p, q, w = base_ar()
        F_.append(en_place(p, rang)); Q.append(en_place(q, rang)); V += w; i, Mi = interrupteur(c, *((-150, 262) if rang == "MI" else (-168, 262))); I.append(en_place(i, rang)); vis.append(en_place(RB.pastille([(np.array(p_) * MM, n_) for p_, n_ in V], "vis_inox", 7.5, .004), rang)); ET.append((rang, Mb, Mi))
    k = somme([RB.ruban(P * MM, n, bd, leve=.004) for P, n, bd in cout]); vis.append(en_place(k, "MI")); cap, ins = capuchon(bras[1]); cap = en_place(cap + ins + chape(), "AR", (1,)); co = en_place(coque(), "AR"); return somme(S), somme(B), somme(C), F_, Q, somme(I), somme(vis), cap, co, ET


def etiquettes(ET):
    """Marquages : PRESS sur les boucles, HI OFF LOW sur les interrupteurs chauffants. Toujours lisibles : leur sens de lecture est recalcule pour chaque siege."""
    DECORS[:] = []
    for rang, Mb, Mi in ET:
        for cote in COTES[rang]:
            A = pose(rang, cote); nm = "%s%s" % (dict(MI="i", AR="a")[rang], "g" if cote > 0 else "d")
            for M, dx, dyy, nom, sur, l, h, lib in ((Mb, 0, 31, "siege_press", "CABINE_CEINTURES_PASSAGERS", 18, 6, "PRESS : ouverture de la boucle"), (Mi, 0, -7.2, "siege_chauffage", "CABINE_INTERRUPTEURS_SIEGES", 36, 7, "Chauffage du siège : HI, OFF, LOW")):
                o = (A @ M @ np.array([dx * MM, dyy * MM, 0, 1]))[:3]; n = u(A[:3, :3] @ M[:3, 2]); h_ = np.array([0, 1.0, 0]) if abs(n[1]) < .8 else np.array([0, 0, 1.0 if rang == "MI" else -1.0]); x = u(np.cross(h_, n)); DECORS.append(dict(nom=nom, sur=sur, o=tuple(o + n * (12 * MM)), n=tuple(n), x=tuple(x), l=l * MM, h=h * MM, libelle=lib, ref="[P] [E]"))


def pieces():
    L, NM, dos, bras = pieces_cuir(); s = surpiqures(NM, dos, bras); s.sens = True; s.angle = 60; S, B, C, F_, Q, I, vis, cap, co, ET = quincaillerie(NM, bras); etiquettes(ET); vis.sens = True; f = lambda p, nom, lib, atlas="S", ref="[P] [E]", **k: L.append(dict(dict(p=p, nom=nom, libelle=lib, ref=ref, atlas=atlas, eclate=(0, 6, 0)), **k))
    L.append(RB.dict_ruban("CABINE_SURPIQURES_PASSAGERS", "FUSELAGE", s, RUBAN, "Rubans et surpiqûres des sièges passagers", "[P] [M]", eclate=(0, 13, 0), ouvert=1))      # decalcomanie posee a 0,2 mm : une nappe, bords ouverts voulus
    L.append(RB.dict_ruban("CABINE_VIS_SIEGES", "FUSELAGE", vis, "vis_inox", "Vis des socles et des charnières des sièges, couture des sacoches", "[P] [E]", eclate=(0, 6, 0), ouvert=1))
    S.sens = True; S.angle = 50; L.append(RB.dict_ruban("CABINE_SANGLES_PASSAGERS", "FUSELAGE", S, SANGLE, "Sangles de hanche et bretelles des ceintures passagers", "[P] [E]", eclate=(0, 16, 0), ouvert=1))
    f(B, "CABINE_CEINTURES_PASSAGERS", "Boucles à poussoir, languettes, œillets et renvois d'épaule des ceintures passagers", eclate=(0, 16, 0), densite=1.0); f(C, "CABINE_CHARNIERES_SIEGES", "Bras de dossier à chant poli, pivots et moyeux", densite=.6, ouvert=1)      # moyeux et pivots : pas de face arriere, plaquee contre le bras
    f(F_[0], "CABINE_PIEDS_PASSAGERS", "Socles des sièges intermédiaires : flasques polies, jambes, patins poses dans la moquette", densite=.42, ouvert=1); f(F_[1], "CABINE_PIEDS_ARRIERE", "Socles des sièges arrière : flasques polies, longerons, jambes, glissières", densite=.42, ouvert=1)      # pieds : dessus des jambes et dos des capots ouverts, caches sous le coussin et dans la moquette
    for q, nom, lib in ((Q[0], "CABINE_SACOCHES_SIEGES", "Sacoches de cuir noir sous les sièges intermédiaires"), (Q[1], "CABINE_FACADES_SIEGES", "Façades garnies sous le bord avant des sièges arrière")): q.sens = True; q.angle = 60; q.uv = [[(a * .62, b * .62) for a, b in w] for w in q.uv]; f(q, nom, lib, detail="CUIR", ouvert=1)      # sous les sieges, dans l'ombre : 1,6 pixel par mm suffit, la place va aux cuirs que l'on regarde
    f(I, "CABINE_INTERRUPTEURS_SIEGES", "Interrupteurs chauffants LOW OFF HI", densite=1.2); f(cap, "CABINE_EMBOUT_ACCOUDOIR", "Embout chromé de l'accoudoir central", densite=1.0, eclate=(0, 15, 0), ouvert=1); f(co, "CABINE_COQUES_ARRIERE", "Coques de carbone des dossiers arrière", "X", ouvert=1, eclate=(0, 12, -6))
    for d in L: d.setdefault("os_", "FUSELAGE")
    return L
