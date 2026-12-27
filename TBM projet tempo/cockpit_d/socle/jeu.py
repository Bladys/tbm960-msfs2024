# -*- coding: utf-8 -*-
"""jeu.py : export du poste detaille vers le jeu (glTF 2.0, regles MSFS 2024), a partir des formes basses assemblees.

blender -b --factory-startup -t 4 --python jeu.py -- [zones=a,b] [niveaux=0,1,2,3,4]
Sortie dans socle/jeu/ : model/TBM960_COCKPIT_LOD0..4.gltf et .bin, texture/ (copie des cartes), animations.json (positions en pour cent), noeuds.json (ce que contient chaque noeud), TBM960_COCKPIT_NIVEAUX.xml.
Regles tenues : repere du jeu (x gauche, y haut, z vers le nez, metres), normales DirectX, un noeud au repos n'a qu'une translation, chaque noeud porte ASOBO_unique_id, le nom de l'animation est celui du noeud, pieces fixes fondues par zone, dernier niveau a la taille entiere et sous 500 sommets, PANEL_COLLISION et occulteur au niveau 0 seulement."""
import builtins, functools, json, math, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *
import assemble as AS, gravures as G, matieres as MA, grains as GR
from gltf_ecrit import Doc
print = functools.partial(builtins.print, flush=True)
PO = .0254; DUREE = 100 / 30.0; JEU = os.path.join(ICI, "jeu"); NOM = "TBM960_COCKPIT"; RACINE = NOM
SEUILS = (60.0, 16.0, 5.0, 1.8, 0.0)                     # taille a l'ecran (%), niveaux 0 a 4
#          part gardee, plus petite piece gardee (mm), noeuds mobiles gardes a part (diagonale, mm)
NIVEAUX = {1: (.34, 14, 90), 2: (.11, 45, 160), 3: (.030, 150, 1e9), 4: (None, 300, 1e9)}
OPPOSEES = {}
ECHELLES = {}                                            # matiere a grain -> repetitions du carreau, mesurees a l'export
B2J = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)      # Blender -> jeu


def grille(p): return np.round(np.asarray(p, float) * 32768) / 32768      # 0,03 mm : exact en simple precision, l'axe reste au centre des boutons


def lit(o):
    """matiere -> (positions jeu en m, normales, UV glTF, triangles), sommets fusionnes."""
    me = o.data; me.calc_loop_triangles(); nl, nt = len(me.loops), len(me.loop_triangles); co, vi, no, uv, tl, tm = np.zeros(len(me.vertices) * 3, np.float32), np.zeros(nl, np.int32), np.zeros(nl * 3, np.float32), np.zeros(nl * 2, np.float32), np.zeros(nt * 3, np.int32), np.zeros(nt, np.int32); me.vertices.foreach_get("co", co); me.loops.foreach_get("vertex_index", vi); me.corner_normals.foreach_get("vector", no); me.loop_triangles.foreach_get("loops", tl); me.loop_triangles.foreach_get("material_index", tm)
    if me.uv_layers: me.uv_layers[0].data.foreach_get("uv", uv)
    W = np.array(o.matrix_world, float); K = W[:3, :3]; P = (co.reshape(-1, 3).astype(float) @ K.T + W[:3, 3]) @ B2J.T; N = no.reshape(-1, 3) @ np.linalg.inv(K) @ B2J.T; N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; U = uv.reshape(-1, 2).copy(); U[:, 1] = 1 - U[:, 1]; T = tl.reshape(-1, 3); T = T[:, ::-1] if np.linalg.det(K) < 0 else T; out = {}; g = np.cross(P[vi[T[:, 1]]] - P[vi[T[:, 0]]], P[vi[T[:, 2]]] - P[vi[T[:, 0]]]); a = np.linalg.norm(g, axis=1); vrai = a > 1e-10
    for k in range(3): z = np.zeros(nl, bool); z[T[:, k]] = True; z &= np.linalg.norm(N, axis=1) < .5; f = np.zeros((nl, 3)); f[T[:, k]] = g / np.maximum(a, 1e-30)[:, None]; N[z] = f[z]      # normale absente : celle de la face
    k = 0
    for i in range(3): c = T[:, i]; b = vrai & ((N[c] * g).sum(1) < 0); N[c[b]] = g[b] / a[b][:, None]; k += int(b.sum())      # coin tourne vers l'arriere de sa face : il sortirait noir
    if k > 3: OPPOSEES[o.name] = OPPOSEES.get(o.name, 0) + k
    for i, m in enumerate(list(me.materials) or [None]):
        t = T[(tm == i) & vrai]                             # triangles nuls ecartes
        if not len(t): continue
        L = np.unique(t); q = np.column_stack([vi[L], np.round(N[L] * 2000).astype(np.int64), np.round(U[L] * 65536).astype(np.int64)]); _, pr, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); num = np.zeros(nl, np.int64); num[L] = inv; s = L[pr]; nom = m.name if m else "CKP_COQUE"; out.setdefault(nom, []).append((P[vi[s]], N[s], U[s].astype(np.float32), num[t]))
    return {k: fond(v) for k, v in out.items()}


def fond(L):
    """Plusieurs morceaux de meme matiere -> un seul."""
    if len(L) == 1: return L[0]
    d = np.r_[0, np.cumsum([len(x[0]) for x in L])[:-1]]; return tuple(np.concatenate([x[i] for x in L]) for i in range(3)) + (np.concatenate([x[3] + k for x, k in zip(L, d)]),)


class Noeud:
    def __init__(s, nom, pivot, parent=None): s.nom, s.pivot, s.parent, s.prims, s.objets = nom, grille(pivot), parent, {}, []

    def met(s, o):
        s.objets.append(o.name)
        for m, x in lit(o).items():
            u = x[2]
            if m in COMMUNES and len(u) and (u.min() < -1e-3 or u.max() > 1.001): u = (u - u.min(0)) / max(float((u.max(0) - u.min(0)).max()), 1e-9); x = (x[0], x[1], u.astype(np.float32), x[3])      # vitre laissee en mm : ramenee dans le carre 0..1
            s.prims.setdefault(m, []).append(x)

    def tris(s): return sum(len(x[3]) for L in s.prims.values() for x in L)

    def taille(s): P = np.vstack([x[0] for L in s.prims.values() for x in L]) if s.prims else np.zeros((1, 3)); return float(np.linalg.norm(P.max(0) - P.min(0)) * 1000)


SANS_FIN = {"CEN_028"}                                      # molettes sans fin dont les positions ne s'appellent pas REPOS et CRAN


def a_part():
    """Noeuds fixes que l'agent des comportements demande de garder separes (zones de clic) : comportements/noeuds_a_part.json, une liste de noms ou un dictionnaire."""
    f = os.path.join(D, "comportements", "noeuds_a_part.json")
    if not os.path.exists(f): return set()
    j = json.load(open(f, encoding="utf-8")); return set(j.get("noeuds", j) if isinstance(j, dict) else [x["noeud"] if isinstance(x, dict) else x for x in j])


def noeuds(Z, M):
    """Repartit les objets : mobiles, voyants et vitres gardent leur noeud ; le reste est fondu dans COCKPIT_<ZONE>, ou dans la piece mobile qui le porte."""
    O = {o.name: o for L in Z.values() for o in L}; mob = ({m["noeud"] for m in M} | a_part()) & set(O); X = {}; pere = lambda o: o.get("attache") or (o.parent.name if o.parent else None)

    def porteur(o):
        p, k = pere(o), 0
        while p and k < 12:
            if p in mob: return p
            p = pere(O[p]) if p in O else None; k += 1
        return None
    piv = lambda o: B2J @ np.array(o.matrix_world.translation, float)
    for z, L in Z.items():
        for o in L:
            n = o.name; p = porteur(o)
            if n in mob or "LUM_" in n or n.endswith("_LUM") or n.endswith("_VERRE") or (o.data.materials and all(m and (m.name == "CKP_VERRE" or m.name in ECRANS) for m in o.data.materials)): X.setdefault(n, Noeud(n, piv(o), p)); X[n].parent = p; X[n].met(o)
            elif n.endswith("_GRAVURES"): X.setdefault(n, Noeud(n, (0, 0, 0))).met(o)
            elif p: X.setdefault(p, Noeud(p, piv(O[p]), porteur(O[p]))).met(o)
            else: X.setdefault("COCKPIT_" + z.upper(), Noeud("COCKPIT_" + z.upper(), (0, 0, 0))).met(o)
    return X


def ancre(X, mini=20.0, fond_=22.0):
    """Le jeu efface les tres petits objets separes, meme au niveau 0. Un triangle de 0,2 mm, cache 22 mm derriere la tole, agrandit la sphere des voyants plus petits que 20 mm sans rien changer a l'image. Rend le nombre de noeuds touches."""
    k = 0
    for n, a in X.items():
        if set(a.prims) != {"CKP_VOYANTS"} or a.taille() >= mini: continue
        p, gros = a.parent, False
        while p in X: gros = gros or X[p].taille() > 150; p = X[p].parent
        if gros: continue                                  # voyant porte par une grande piece mobile (volant, manette) : le triangle ressortirait derriere elle
        V, N, U, T = fond(a.prims["CKP_VOYANTS"]); F = V[T]; g = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); s = np.linalg.norm(g, axis=1); w = g.sum(0) / max(np.linalg.norm(g.sum(0)), 1e-12); c = (F.mean(1) * s[:, None]).sum(0) / s.sum() - w * fond_ * .001; u = np.cross(w, [0, 1.0, 0]); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .1 else np.array([1.0, 0, 0]); v = np.cross(w, u); e = .0002
        a.prims["CKP_VOYANTS"].append((np.array([c, c + u * e, c + v * e]), np.tile(w, (3, 1)), np.repeat(U[:1], 3, 0), np.array([[0, 1, 2]]))); k += 1
    return k


# ------------------------------------------------------------------ matieres
def matiere(nom):
    b = {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extras": {}, "name": nom}; T = lambda s: {"index": nom + s}
    if nom == "CKP_GRAVURES": b.update(alphaMode="BLEND", emissiveFactor=[400, 400, 390], emissiveTexture=T("_EMIS"), extensions={"ASOBO_material_geometry_decal": {"mode": "default", "normalBlendFactor": 0, "emissiveBlendFactor": 1, "occlusionBlendFactor": 0, "decalChan0": True, "decalChan1": False, "decalChan2": True}, "ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "baseColorTexture": T("_ALBD"), "metallicFactor": 0, "roughnessFactor": .5})
    elif nom == "CKP_VOYANTS": b.update(emissiveFactor=[5000, 5000, 5000], emissiveTexture=T("_EMIS"), extensions={"ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [.05, .05, .05, 1], "baseColorTexture": T("_ALBD"), "metallicFactor": 0, "roughnessFactor": .6})      # .3 refletait le ciel : voyants eteints gris dans le jeu (planche_centre, 25/12)
    elif nom == "CKP_VERRE": b.update(alphaMode="BLEND", extensions={"ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [.93, .95, .97, .04], "metallicFactor": 0, "roughnessFactor": .03})
    elif nom == "TBM960_IMMAT_POSTE": b.update(alphaMode="BLEND", extensions={"ASOBO_material_geometry_decal": {"mode": "default", "normalBlendFactor": 0, "emissiveBlendFactor": 0, "occlusionBlendFactor": 0, "decalChan0": True, "decalChan1": False, "decalChan2": True}, "ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": .5})      # le jeu y ecrit l'immatriculation du joueur (reglages d'integration, 25/12)
    elif nom.startswith("TBM960_ECRAN"): b.update(emissiveFactor=[20000, 20000, 20000], extensions={"ASOBO_tags": {"tags": ["Collision"]}, "ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [0, 0, 0, 1], "metallicFactor": .85, "roughnessFactor": .25})      # valeurs mesurees dans le jeu (essai_2312/notes.md)
    elif nom == "CKP_COLLISION": b.update(extensions={"ASOBO_material_invisible": {"enabled": True}, "ASOBO_tags": {"tags": ["Collision"]}}, pbrMetallicRoughness={"baseColorFactor": [1, 0, 1, 1], "metallicFactor": 0, "roughnessFactor": 1})
    elif nom == "CKP_OCCULTEUR": b.update(extensions={"ASOBO_material_environment_occluder": {"enabled": True}}, pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1})
    else: T = lambda s: {"index": GR.base(nom) + s}; b.update(normalTexture=dict(T("_NORM"), scale=1), occlusionTexture=T("_COMP"), pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "baseColorTexture": T("_ALBD"), "metallicFactor": 1, "metallicRoughnessTexture": T("_COMP"), "roughnessFactor": 1})
    if GR.grain(nom): b["extensions"] = {"ASOBO_material_detail_map": GR.extension(GR.grain(nom), ECHELLES.get(nom, 1.0))}
    return b


def renvois(j):
    """Les textures citees par nom deviennent des indices."""
    def suit(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "index" and isinstance(v, str):
                    N = [i["name"] for i in j["images"]]
                    if v not in N: j["images"].append({"mimeType": "image/png", "name": v, "uri": "../texture/%s.png" % v}); j["textures"].append({"sampler": 0, "source": len(j["images"]) - 1}); N.append(v)
                    x[k] = N.index(v)
                else: suit(v)
        elif isinstance(x, list): [suit(v) for v in x]
    j["samplers"] = j["samplers"] or [{"magFilter": 9729, "minFilter": 9987}]; suit(j["materials"])


# ------------------------------------------------------------------ mouvements -> animations
def quat(a, d): a = np.asarray(a, float) / np.linalg.norm(a); t = math.radians(d) / 2; return [float(x) for x in a * math.sin(t)] + [math.cos(t)]


def pistes(M, X):
    """Une animation par mouvement. Rend la liste (nom, noeud vise, chemin, temps, valeurs) et la table des positions en pour cent. Deux rotations du meme noeud : la seconde passe par un cadre intermediaire."""
    P, table, vus = [], {}, {}
    for m in M:
        n = m["noeud"]
        if n not in X: print("  mouvement sans noeud :", n); continue
        vals = {k: float(v) for k, v in m["positions"].items()}; lo, hi = min(vals.values()), max(vals.values())
        if hi - lo < 1e-6: lo, hi = (0.0, 360.0) if m["genre"] == "rotation" else (0.0, max(hi, 1.0))                                # molette sans fin : un tour complet
        if m["genre"] == "rotation" and (n in SANS_FIN or set(vals) == {"REPOS", "CRAN"}): lo, hi = 0.0, 360.0; vals = {q: v % 360 for q, v in vals.items()}      # molette sans fin : le gabarit du jeu fait defiler un tour complet
        if abs(hi) < 1e-9 and lo < 0: lo, hi = hi, lo                       # poussoir : 0 % = relache, comme le veulent les gabarits du jeu
        k = vus.setdefault(n, []); cible = n; ch = m["genre"]
        if ch == "rotation" and "rotation" not in k and m.get("pivot"): a = np.asarray(m["axe"], float); a = a / np.linalg.norm(a); e = X[n].pivot - np.asarray(m["pivot"], float) * PO; X[n].pivot = grille(X[n].pivot - (e - a * (e @ a)))      # l'origine du noeud vient sur l'axe
        if ch in k: cible = n + "_CADRE" + ("" if n + "_CADRE" not in X else str(len(k))); c = Noeud(cible, np.asarray(m["pivot"], float) * PO if m.get("pivot") else X[n].pivot, X[n].parent); X[cible] = c; X[n].parent = cible
        nom = n if not k else n + {"rotation": "_ROTATION", "translation": "_TRANSLATION"}[ch] + ("" if ch not in k else str(k.count(ch) + 1)); k.append(ch); pas = max(1, math.ceil(abs(hi - lo) / 45)) if ch == "rotation" else 1; V = np.linspace(lo, hi, pas + 1); t = np.linspace(0, DUREE, len(V)); a = np.asarray(m["axe"], float)      # H et jeu ont les memes axes
        P.append((nom, cible, ch, t, [quat(a, x) for x in V] if ch == "rotation" else [a / np.linalg.norm(a) * x * .001 for x in V])); table[nom] = dict(noeud=n, genre=ch, bas=round(lo, 4), haut=round(hi, 4), repos=round(100 * (0 - lo) / (hi - lo), 3) + 0.0, rappel=bool(m.get("rappel")), pour_cent={q: round(100 * (v - lo) / (hi - lo), 3) + 0.0 for q, v in vals.items()})
    return P, table


def reperes(X):
    """Reperes des mains et collisions des volants pour la realite virtuelle (zones/*/sortie/reperes_vr.json), niveau 0 seulement."""
    k = 0
    for z in ZONES:
        f = os.path.join(D, "zones", z, "sortie", "reperes_vr.json")
        if not os.path.exists(f): continue
        j = json.load(open(f, encoding="utf-8"))
        for r in j.get("noeuds", []):
            if r["parent"] in X: X[r["nom"]] = Noeud(r["nom"], np.array(r["H"], float) * PO, r["parent"]); k += 1
        for r in j.get("collisions", []):
            if r["parent"] not in X: continue
            o = np.array(r["origine_H"], float) * PO; V = np.array(r["sommets_mm"], float) * .001 + o; T = np.array(r["triangles"], int); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
            for i in range(3): np.add.at(N, T[:, i], g)
            n = Noeud(r["nom"], o, r["parent"]); n.prims["CKP_COLLISION"] = [(V, N / np.maximum(np.linalg.norm(N, axis=1), 1e-20)[:, None], np.zeros((len(V), 2), np.float32), T)]; X[r["nom"]] = n; k += 1
    return k


VIB = ("COCKPIT_VIB_X", "COCKPIT_VIB_Y"); VIB_MM = 5.0


def vibration(X, P):
    """Deux noeuds emboites sous la racine, qui portent tout le poste (sauf collisions et occulteur) : translations de -5 a +5 mm, 50 % = repos."""
    Y = {VIB[0]: Noeud(VIB[0], (0, 0, 0)), VIB[1]: Noeud(VIB[1], (0, 0, 0), VIB[0])}
    for n, a in X.items():
        if n not in VIB: Y[n] = a; a.parent = a.parent or VIB[1]
    if not any(p[0] == VIB[0] for p in P):
        for v, e in zip(VIB, np.eye(3)): P.append((v, v, "translation", np.array([0, DUREE]), [-e * VIB_MM * .001, e * VIB_MM * .001]))
    return Y


def lampes(X):
    """Noeuds sans maille qui portent les lumieres du poste (comportements/lampes.json) : place et orientation au repos, absolues ; +Z = axe du faisceau."""
    f = os.path.join(D, "comportements", "lampes.json")
    for r in json.load(open(f, encoding="utf-8"))["noeuds"] if os.path.exists(f) else ():
        n = Noeud(r["nom"], np.array(r["position_m"], float), r["parent"] if r["parent"] in X else VIB[1]); n.rotation = [float(v) for v in np.array(r["quaternion"], float) / np.linalg.norm(r["quaternion"])]; X[r["nom"]] = n
    return X


# ------------------------------------------------------------------ niveaux de detail
def maille_de(x, nom="tmp"):
    """Morceau (positions, normales, UV, triangles) -> maille Blender soudee par position."""
    P, N, U, T = x; q, inv = np.unique(np.round(P * 1e6).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1); V = np.zeros((len(q), 3)); V[inv] = P; F = inv[T]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, t = F[ok], T[ok]; me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 3, 3, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 3, np.int32)); me.uv_layers.new(name="UVMap").data.foreach_set("uv", U[t.ravel()].astype(np.float32).ravel()); me.update(calc_edges=True); return me


def relit(me):
    n = len(me.polygons)
    if not n: return None
    me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", T); vi, no, uv, co = np.zeros(len(me.loops), np.int32), np.zeros(len(me.loops) * 3, np.float32), np.zeros(len(me.loops) * 2, np.float32), np.zeros(len(me.vertices) * 3, np.float32); me.loops.foreach_get("vertex_index", vi); me.corner_normals.foreach_get("vector", no); me.uv_layers[0].data.foreach_get("uv", uv); me.vertices.foreach_get("co", co); no, uv, co = no.reshape(-1, 3), uv.reshape(-1, 2), co.reshape(-1, 3); q = np.column_stack([vi, np.round(no * 200).astype(int), np.round(uv * 32768).astype(int)]); _, pr, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); return co[vi[pr]].astype(float), no[pr], uv[pr], inv.reshape(-1)[T.reshape(-1, 3)]


def allege(x, part, petit, texture=4096):
    """Retire les morceaux plus petits que petit (mm), puis simplifie a la part demandee. Les triangles dont la texture deborde de leur ilot prennent la teinte d'un seul point."""
    import niveaux as NV
    me = maille_de(x); l = NV.composantes(me); co = NV.lis(me.vertices, "co", 3); lo = np.full((len(l), 3), 1e9); hi = -lo; np.minimum.at(lo, l, co); np.maximum.at(hi, l, co); d = np.linalg.norm(hi - lo, axis=1)[l] * 1000; NV.garde_faces(me, np.array([d[p.vertices[0]] >= petit for p in me.polygons], bool) if len(me.polygons) else np.zeros(0, bool)); r = None
    if len(me.polygons):
        o = bpy.data.objects.new("tmp", me); bpy.context.scene.collection.objects.link(o); u = NV.uvs(me); mq = NV.Masque([o], texture, 1024) if len(u) and u.min() > -.05 and u.max() < 1.05 else None      # zone pas encore mise a plat : pas de masque
        if part and part < 1: NV.simplifie(o, part, 40)
        else: NV.adoucit(o.data, 40)
        if mq: mq.repare(o.data, 1e9)
        r = relit(o.data); me = o.data; bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me); return r


def niveau(X, q, M):
    """Copie allegee des noeuds pour le niveau q : les petites pieces mobiles sont fondues dans la zone fixe."""
    part, petit, grand = NIVEAUX[q]; Y = {}; mob = {m["noeud"] for m in M}

    def garde_a_part(n): return n in mob and X[n].prims and X[n].taille() >= grand

    def vers(n):
        while n and not garde_a_part(n): n = X[n].parent if n in X else None
        return n
    for n, a in X.items():
        if not a.prims or set(a.prims) == {"CKP_COLLISION"} or "LUM_" in n or n.endswith("_LUM") or (q > 1 and n.endswith(("_GRAVURES", "_VERRE"))): continue
        k = vers(n) or (n if n.endswith(("_GRAVURES", "_VERRE")) or any(m in ECRANS for m in a.prims) else n if n.startswith("COCKPIT_") else "COCKPIT_MOBILES")
        if k not in Y: Y[k] = Noeud(k, X[k].pivot if k in X else (0, 0, 0), vers(X[k].parent) if k in X else None)
        for m0, L in a.prims.items():
            m = GR.base(m0)                                 # le grain fin ne se voit que de pres : fondu dans la matiere de la zone des le niveau 1, sinon la simplification ouvrirait des fentes entre matieres
            if q > 1 and m in ("CKP_GRAVURES", "CKP_VOYANTS"): continue
            Y[k].prims.setdefault(m, []).extend(L)
    for k, a in list(Y.items()):
        for m in list(a.prims):
            if m in ("CKP_GRAVURES", "CKP_VERRE") or m in ECRANS: continue
            r = allege(fond(a.prims[m]), part, petit)
            if r is None: del a.prims[m]
            else: a.prims[m] = [r]
        if not a.prims: del Y[k]
    return Y


@functools.lru_cache(maxsize=None)
def reduite(nom, n=512):
    """Carte de couleur reduite a n x n (valeurs sRVB 0..1), lignes du haut vers le bas."""
    f = os.path.join(JEU, "texture", nom + "_ALBD.png")
    if not os.path.exists(f): return None
    im = bpy.data.images.load(f, check_existing=False); im.scale(n, n); a = np.zeros(n * n * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(n, n, 4)[::-1, :, :3]


def dernier(X, base="CKP_COQUE", vise=200):
    """Niveau tres leger : une seule maille et une seule matiere. Chaque zone y prend une teinte unie, lue dans la carte de la coque a l'endroit le plus proche de sa couleur moyenne."""
    L = [(GR.base(m), x) for a in X.values() for m, l in a.prims.items() if m not in ("CKP_GRAVURES", "CKP_VERRE", "CKP_VOYANTS") and m not in ECRANS for x in l]
    if base not in {m for m, _ in L}: base = max({m for m, _ in L}, key=lambda m: sum(len(x[3]) for k, x in L if k == m))
    tot = sum(len(x[3]) for _, x in L); cible = reduite(base); R_ = []; col = {}
    for m in {m for m, _ in L}:
        im = reduite(m); U = np.concatenate([x[2][x[3]].mean(1) for k, x in L if k == m]); col[m] = np.array([.5, .5, .5]) if im is None else im[np.clip((U[:, 1] * len(im)).astype(int), 0, len(im) - 1), np.clip((U[:, 0] * len(im)).astype(int), 0, len(im) - 1)].mean(0)
    for petit in (200, 60, 0):                           # d'abord les grosses pieces seules ; tout si le modele est petit
        reste = [(m, r) for m, r in ((m, allege(x, min(1, vise / tot), petit)) for m, x in L) if r]
        if reste: break
    for m, r in reste:
        if cible is None: uv = (.5, .5)
        else: k = int(((cible - col[m]) ** 2).sum(2).argmin()); uv = ((k % len(cible) + .5) / len(cible), (k // len(cible) + .5) / len(cible))
        q, inv = np.unique(np.round(r[0] * 1e5).astype(np.int64), axis=0, return_inverse=True); P = q / 1e5; T_ = inv.reshape(-1)[r[3]]; T_ = T_[(T_[:, 0] != T_[:, 1]) & (T_[:, 1] != T_[:, 2]) & (T_[:, 0] != T_[:, 2])]; g = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); T_ = T_[np.linalg.norm(g, axis=1) > 1e-11]; g = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); N = np.zeros_like(P)      # tout lisse : un sommet par point, sinon le compte depasse 500
        for k_ in range(3): np.add.at(N, T_[:, k_], g)
        l = np.linalg.norm(N, axis=1); N[l < 1e-20] = (0, 1, 0); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-20)[:, None]; U = np.array(uv) + np.stack([P[:, 0] + .37 * P[:, 2], P[:, 1] + .61 * P[:, 2]], 1) * 1e-4; R_.append((P, N, U.astype(np.float32), T_))
    aire = lambda r: float(np.linalg.norm(np.cross(r[0][r[3][:, 1]] - r[0][r[3][:, 0]], r[0][r[3][:, 2]] - r[0][r[3][:, 0]]), axis=1).sum()); R_.sort(key=aire, reverse=True); tot0 = len(R_)
    while len(R_) > 1 and sum(len(r[0]) for r in R_) > 340: R_.pop()      # les plus petites pieces partent : il faut de la place pour les sommets doubles de face_au_jour
    print("  dernier niveau : %d pieces gardees sur %d" % (len(R_), tot0))
    n = Noeud("COCKPIT_LOIN", (0, 0, 0)); n.prims[base] = [face_au_jour(*fond(R_))]; return {"COCKPIT_LOIN": n}


def face_au_jour(P, N, U, T, plafond=495):
    """Triangles dont la normale lissee regarde a l'oppose (pieces minces, tout lisse) : ils prennent leurs propres sommets, normale de la face, tant que le compte reste sous le plafond."""
    P, N, U, T = np.asarray(P, float), np.asarray(N, float), np.asarray(U), np.array(T); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-20)[:, None]; mal = np.flatnonzero((g * N[T].mean(1)).sum(1) < 0)
    for _ in range(4):                                     # d'abord des sommets doubles, partages entre les triangles retournes
        if not len(mal): break
        v = np.unique(T[mal])
        if len(P) + len(v) > plafond: break
        num = np.zeros(len(P), int); num[v] = np.arange(len(v)); t = num[T[mal]]; n = np.zeros((len(v), 3))
        for k in range(3): np.add.at(n, t[:, k], g[mal])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-20)[:, None]; T[mal] = t + len(P); P, N, U = np.vstack([P, P[v]]), np.vstack([N, n]), np.vstack([U, U[v]]); mal = np.flatnonzero((g * N[T].mean(1)).sum(1) < 0)
    for t in mal[:max(0, (plafond - len(P)) // 3)]: k = len(P); P, N, U = np.vstack([P, P[T[t]]]), np.vstack([N, np.tile(g[t], (3, 1))]), np.vstack([U, U[T[t]]]); T[t] = (k, k + 1, k + 2)
    vus = np.unique(T); num = np.zeros(len(P), int); num[vus] = np.arange(len(vus)); return P[vus], N[vus], U[vus].astype(np.float32), num[T]


def boite(X): P = np.vstack([x[0] for a in X.values() for L in a.prims.values() for x in L]); return P.min(0), P.max(0)


def plein(X, lo, hi):
    """Le jeu mesure la taille du modele sur son dernier niveau : deux triangles de 0,5 mm aux coins de la boite du niveau 0 lui rendent sa taille."""
    a, b = boite(X)
    if (np.linalg.norm(b - a)) >= .98 * np.linalg.norm(hi - lo): return X
    n = next(iter(X.values())); m = next(iter(n.prims)); c = .0005; V = np.array([lo, lo + (c, 0, 0), lo + (0, c, 0), hi, hi - (c, 0, 0), hi - (0, c, 0)]); uv = n.prims[m][0][2][:1].repeat(6, 0); n.prims[m].append((V, np.tile([0, 0, 1.0], (6, 1)), uv, np.array([[0, 1, 2], [3, 4, 5]]))); return X


# ------------------------------------------------------------------ collisions, occulteur
def collision_planche(X, vise=1400):
    """PANEL_COLLISION : suit les toles de la planche, de la console et du plafond, 0,5 mm derriere leur face, sans les commandes."""
    L = [x for z in ("PLANCHE_CENTRE", "PLANCHE_COTES", "CONSOLE", "PLAFOND") if "COCKPIT_" + z in X for m, l in X["COCKPIT_" + z].prims.items() if m not in COMMUNES for x in l]
    if not L: return None
    x = fond(L); r = allege(x, min(1.0, 3 * vise / len(x[3])), 70); r = allege(r, min(1.0, vise / len(r[3])), 70) if r and len(r[3]) > vise else r; return None if r is None else ("PANEL_COLLISION", r[0] - r[1] * .0005, r[1], r[3], "CKP_COLLISION")


def _peau():
    sys.path.append(os.path.join(os.path.dirname(D), "avion", "src", "fuselage")); import surface_fuselage as SF; return SF


def tube_peau(a0, a1, na, th0, th1, nt, d, dedans, bouts=(False, False)):
    """Nappe a d pouces de la peau exterieure (negatif : vers l'interieur), entre deux sections. dedans : faces vers l'interieur."""
    SF = _peau(); A = np.linspace(a0, a1, na); H = np.radians(np.linspace(th0, th1, nt)); aa, hh = np.meshgrid(A, H, indexing="ij"); V = np.asarray(SF.point(hh.ravel(), aa.ravel(), d), float).reshape(-1, 3) * PO; T = [];
    for i in range(na - 1):
        for k in range(nt - 1): p = i * nt + k; T += [(p, p + 1, p + nt + 1), (p, p + nt + 1, p + nt)]
    T = np.array(T); c = V.mean(0); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); axe = V[T].mean(1); axe[:, 2] = 0; axe[:, 1] -= 3 * PO; sens = np.sign((n * axe).sum(1).sum()); T = T[:, ::-1] if (sens > 0) == dedans else T; extra = []
    for q, (b, ligne) in enumerate(zip(bouts, (np.arange(nt), np.arange(nt) + (na - 1) * nt))):
        if b:                                             # ferme une section par un eventail
            k = len(V); V = np.vstack([V, V[ligne].mean(0)]); t = np.array([(k, ligne[i], ligne[i + 1]) for i in range(nt - 1)]); nn = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]).sum(0)[2]; dehors = (nn > 0) == (V[k, 2] > c[2]); extra.append(t if dehors != dedans else t[:, ::-1])
    T = np.vstack([T] + extra); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, T[:, k], n)
    return V, N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None], T


def volumes():
    """WINDSHIELD_COLLISION (faces vers l'interieur, sans plancher ni fond) et occulteur (ferme, faces vers l'exterieur), pris sur la surface exterieure du fuselage, 60 et 25 mm dessous."""
    V, N, T = tube_peau(-152, -106, 9, -100, 100, 17, -2.4, True); W, M_, S = tube_peau(-330, -100, 18, -180, 180, 25, -1.0, False, (True, True)); return [("WINDSHIELD_COLLISION", V, N, T, "CKP_COLLISION"), ("COCKPIT_OCCULTEUR", W, M_, S, "CKP_OCCULTEUR")]


# ------------------------------------------------------------------ ecriture
def ecrit(X, f, P=(), collisions=()):
    d = Doc(); j = d.j; j["asset"]["generator"] = "Raystudio TBM 960, poste detaille"; mats = {}

    def mat(m):
        if m not in mats: mats[m] = len(j["materials"]); j["materials"].append(matiere(m))
        return mats[m]
    ordre = [n for n in X]; idx = {n: i for i, n in enumerate(ordre)}; nt = ns = 0
    for n in ordre:
        a = X[n]; pp = X[a.parent].pivot if a.parent in idx else np.zeros(3); N = {"name": n, "extensions": {"ASOBO_unique_id": {"id": n}}}; t = a.pivot - pp
        if np.abs(t).max() > 0: N["translation"] = [float(v) for v in t]
        if getattr(a, "rotation", None): N["rotation"] = a.rotation
        if a.prims:
            pr = []
            for m, L in a.prims.items():
                V, NN, U, T = fond(L); V = (V - a.pivot).astype(np.float32); k = T.max() + 1 if len(T) else 0
                if not len(T): continue
                pr.append({"attributes": {"POSITION": d.ajoute(V, True, 34962), "NORMAL": d.ajoute(NN.astype(np.float32), False, 34962), "TEXCOORD_0": d.ajoute(U.astype(np.float32), False, 34962)}, "indices": d.ajoute(T.astype(np.uint16 if k < 65535 else np.uint32).ravel(), False, 34963), "material": mat(m)}); nt += len(T); ns += len(V)
            N["mesh"] = len(j["meshes"]); j["meshes"].append({"name": n, "primitives": pr})
        j["nodes"].append(N)
    for n in ordre:
        e = [idx[k] for k in ordre if X[k].parent == n]
        if e: j["nodes"][idx[n]]["children"] = e
    for nom, V, N_, T, m in collisions: j["nodes"].append({"name": nom, "extensions": {"ASOBO_unique_id": {"id": nom}}, "mesh": len(j["meshes"])}); j["meshes"].append({"name": nom, "primitives": [{"attributes": {"POSITION": d.ajoute(V.astype(np.float32), True, 34962), "NORMAL": d.ajoute(N_.astype(np.float32), False, 34962), "TEXCOORD_0": d.ajoute(np.zeros((len(V), 2), np.float32), False, 34962)}, "indices": d.ajoute(T.astype(np.uint16).ravel(), False, 34963), "material": mat(m)}]})
    hauts = [i for i, n in enumerate(j["nodes"]) if n["name"] not in X or X[n["name"]].parent not in idx]; j["nodes"].append({"name": RACINE, "extensions": {"ASOBO_unique_id": {"id": RACINE}}, "children": hauts}); j["scenes"][0]["nodes"] = [len(j["nodes"]) - 1]; temps = {}
    for nom, cible, ch, t, V in P:
        if cible not in idx: continue
        a = X[cible]; pp = X[a.parent].pivot if a.parent in idx else np.zeros(3); V = np.array(V, np.float32) if ch == "rotation" else np.array([a.pivot - pp + v for v in V], np.float32); c = tuple(np.round(t, 6))
        if c not in temps: temps[c] = d.ajoute(np.array(t, np.float32), True)
        j["animations"].append({"name": nom, "channels": [{"sampler": 0, "target": {"node": idx[cible], "path": ch}}], "samplers": [{"input": temps[c], "interpolation": "LINEAR", "output": d.ajoute(V)}]})
    renvois(j); t = json.dumps(j["materials"]) + json.dumps(j["nodes"]) + json.dumps(j["asset"]); j["extensionsUsed"] = sorted({w for w in ("ASOBO_normal_map_convention", "ASOBO_unique_id", "ASOBO_material_geometry_decal", "ASOBO_material_shadow_options", "ASOBO_material_invisible", "ASOBO_tags", "ASOBO_material_environment_occluder", "ASOBO_material_detail_map") if w in t}); d.ecrit(f); print("  %-28s %4d noeuds %7d triangles %7d sommets %3d matieres %3d animations" % (os.path.basename(f), len(j["nodes"]), nt, ns, len(j.get("materials", [])), len(j.get("animations", [])))); return nt, ns


def cartes(Z):
    """Copie des cartes : zones, gravures, voyants."""
    d = os.path.join(JEU, "texture"); os.makedirs(d, exist_ok=True); L = [(os.path.join(D, "zones", z, "sortie", "texture"), "%s_%s.png" % (ZONES[z], s)) for z in Z for s in ("ALBD", "COMP", "NORM")] + [(AS.ATLAS, n) for n in ("CKP_GRAVURES_ALBD.png", "CKP_GRAVURES_EMIS.png", "CKP_VOYANTS_ALBD.png")]; manque = []
    for s, n in L:
        f = os.path.join(s, n)
        if not os.path.exists(f): manque.append(n); continue
        for b in ([n, "CKP_VOYANTS_EMIS.png"] if n == "CKP_VOYANTS_ALBD.png" else [n]): shutil.copyfile(f, os.path.join(d, b + ".neuf")); os.replace(os.path.join(d, b + ".neuf"), os.path.join(d, b))
    import ensemble as EN
    for z, O in Z.items():                                   # occlusion d'ensemble : l'ombre que les autres zones et la cabine portent sur celle-ci, dans la carte exportee seulement
        n = ZONES[z] + "_COMP.png"; s = os.path.join(D, "zones", z, "sortie", "texture", n)
        if os.path.exists(s): EN.pose(z, O, s, os.path.join(d, n))
    for g in {GR.grain(m.name.split(".")[0]) for O in Z.values() for o in O for m in o.data.materials if m} - {None}:
        for n in GR.images(g).values(): shutil.copyfile(os.path.join(GR.COMMUN, n), os.path.join(d, n + ".neuf")); os.replace(os.path.join(d, n + ".neuf"), os.path.join(d, n))
    for n in os.listdir(d):                                  # fiche de compilation a cote de chaque image
        if n.endswith(".png"): open(os.path.join(d, n + ".xml"), "w", encoding="utf-8", newline="\n").write(GR.fiche(n))
    if manque: print("  cartes absentes :", manque)
    return manque


def echelles(X):
    """Repetitions de chaque carreau de grain, mesurees sur toutes les pieces qui le portent."""
    N = {}
    for n, a in X.items():
        for m, l in a.prims.items():
            if GR.grain(m): N.setdefault(m, []).extend(l)
    for m, l in N.items():
        e, d = GR.echelle(l, GR.grain(m)); ECHELLES[m] = e; print("  grain %-28s carreau de %3.0f mm repete %5.1f fois, ecart de densite %.0f %%%s" % (m, GR.COTES[GR.grain(m)], e, d, "  << DENSITES INEGALES : le grain change de taille" if d > 10 else ""))


def mouvements(Z):
    M = []
    for z in Z:
        f = os.path.join(D, "zones", z, "sortie", "mouvements.json")
        if os.path.exists(f):
            for m in json.load(open(f, encoding="utf-8")): m["zone"] = z; M.append(m)
    return M


def sans_arriere(O):
    """Le volume provisoire de la coque (derriere a = -152,35) ne part pas dans le jeu : la vraie cabine est dans le fuselage. Rend de quoi remettre les formes : il sert encore d'ecran a l'ombre d'ensemble."""
    import bmesh; k, avant = 0, []
    for o in O:
        me = o.data
        if "finitions" not in me or "fin" not in me.attributes: continue
        L = [str(v or "") for v, _ in json.loads(me["finitions"])]; b = bmesh.new(); b.from_mesh(me); c = b.faces.layers.int["fin"]; M = o.matrix_world.copy(); a = lambda f: max(-(M @ v.co).y / .0254 for v in f.verts)
        F = [f for f in b.faces if 0 <= f[c] < len(L) and (L[f[c]] == "coque_provisoire" or (L[f[c]].startswith("moquette") and a(f) <= -152.35))]
        if F: k += len(F); bmesh.ops.delete(b, geom=F, context="FACES"); n = me.copy(); b.to_mesh(n); n.update(); avant.append((o, me)); o.data = n
        b.free()
    print("  %d faces du volume arriere provisoire laissees de cote" % k); return avant


def tout(Z, niveaux=(0, 1, 2, 3, 4)):
    avant = sans_arriere(Z["coque"]) if "coque" in Z else []
    try: return tout_(Z, niveaux)
    finally:
        for o, me in avant: o.data = me


def tout_(Z, niveaux=(0, 1, 2, 3, 4)):
    t0 = time.time(); os.makedirs(os.path.join(JEU, "model"), exist_ok=True); manque = cartes(Z); M = mouvements(Z); X = noeuds(Z, M); echelles(X); P, table = pistes(M, X); lo, hi = boite(X); F = lambda q: os.path.join(JEU, "model", "%s_LOD%d.gltf" % (NOM, q)); C = []; r = {}; pc = collision_planche(X); C = ([pc] if pc else []) + volumes()
    print("  %d petits voyants agrandis par un triangle cache" % ancre(X)); print("  %d reperes et collisions des volants" % reperes(X)); X = lampes(vibration(X, P)); table.update({v: dict(noeud=v, genre="translation", bas=-VIB_MM, haut=VIB_MM, repos=50.0, rappel=False, pour_cent={"REPOS": 50.0}) for v in VIB})
    if 0 in niveaux: r[0] = ecrit(X, F(0), P, C)
    Y = X
    for q in (1, 2, 3):
        if q in niveaux:
            y = niveau(X, q, M)
            if any(a.prims for a in y.values()): Y = y; r[q] = ecrit(lampes(vibration(dict(Y), P)), F(q), P)
            else: print("  niveau %d vide, non ecrit" % q)
    if 4 in niveaux: r[4] = ecrit(plein(dernier(Y), lo, hi), F(4))
    if OPPOSEES: print("  normales redressees a l'export (coins) :", dict(sorted(OPPOSEES.items(), key=lambda e: -e[1])[:20]))
    ecrit_json(os.path.join(JEU, "mouvements.json"), M); ecrit_json(os.path.join(JEU, "animations.json"), table); ecrit_json(os.path.join(JEU, "noeuds.json"), {n: dict(parent=a.parent, triangles=a.tris(), taille_mm=round(a.taille(), 1), matieres=sorted(a.prims), objets=a.objets, pivot_m=[round(float(v), 5) for v in a.pivot]) for n, a in X.items()})
    x = "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<ModelInfo version=\"1.1\">\n\t<LODS>\n" + "".join("\t\t<LOD minSize=\"%g\" ModelFile=\"%s_LOD%d.gltf\"/>\n" % (SEUILS[q], NOM, q) for q in range(5)) + "\t</LODS>\n</ModelInfo>\n"; open(os.path.join(JEU, NOM + "_NIVEAUX.xml"), "w", encoding="utf-8", newline="\n").write(x); print("export ecrit dans %s en %.0f s ; cartes absentes : %s" % (JEU, time.time() - t0, manque or "aucune")); return r, manque


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x); vide(); Z, defauts = AS.reunit(opt["zones"].split(",") if "zones" in opt else None); AS.textes(Z)
    for d in defauts: print("DEFAUT", d)
    tout(Z, tuple(int(q) for q in opt.get("niveaux", "0,1,2,3,4").split(",")))
