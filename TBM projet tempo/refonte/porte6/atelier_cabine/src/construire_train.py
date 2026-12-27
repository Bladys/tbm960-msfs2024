# -*- coding: utf-8 -*-
"""Construit le fichier maitre du train avant du TBM 960 (toutes les pieces dans l'etat statique : sorti, avion pose, roue droite).
blender --background --python construire_train.py -- <dossier de travail> [brut] [modules=corps,phare,...] [nom=train0.blend] [cachees=1] [reprise=0] [copie=1]
reprise : un module dont aucune source n'a change est repris de <dossier de travail>/modules/ au lieu d'etre refait (les fontes prennent huit minutes) ; reprise=0 refait tout. copie=1 : garde aussi brut.blend, les pieces entieres avant le retrait des faces cachees, pour controle_train.py et collisions_train.py.
brut : pas de rangement des UV ; matieres d'apercu, pour les controles de forme.
Faces cachees : quand tous les modules sont la (ou cachees=1), les faces que personne ne peut voir, train sorti, comprime, braque, a mi-course ou rentre, trappes et capot ouverts,
quittent les pieces avant le rangement des planches. Elles restent dans train1.blend, a part (CACHE_<groupe>), pour que la cuisson garde les memes ombres ; finaliser_train.py les efface."""
import sys, os, re, math, json, time, hashlib, importlib, subprocess
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import geo
# Moins de points pour le meme dessin (0,75 par triangle au plus) : un chanfrein a 45 degres reste dans l'ilot de la face qu'il casse et partage ses normales, ponderees par l'aire, au lieu d'en faire une bande a deux aretes vives. L'arete accroche la lumiere comme une arete cassee.
geo.revolution.__defaults__ = geo.revolution.__defaults__[:5] + (62.0,) + geo.revolution.__defaults__[6:]; geo.nettoie.__defaults__ = geo.nettoie.__defaults__[:2] + (50.0,); REGLES = "ilots 62, aretes 50"; _objet = geo.objet
def objet(piece, nom, coll=None, **kw): kw.setdefault("angle", getattr(piece, "angle", 50.0)); return _objet(piece, nom, coll, **kw)
geo.objet = objet
from geo import *
import cotes_train as K
import atlas as AT
from finitions import F
from niveaux import garde_faces

ARGS = sys.argv[sys.argv.index("--") + 1:]; SORTIE = ARGS[0]; BRUT = "brut" in ARGS[1:]; OPT = dict(a.split("=", 1) for a in ARGS[1:] if "=" in a); T0 = time.time()
ATLAS = (("T", "TRAIN", 4096), ("S", "SOUTE", 4096), ("R", "ROUE", 4096)); TOUS = "corps phare bas roue verin direction trappes soute".split(); MODULES = OPT["modules"].split(",") if "modules" in OPT else TOUS
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
SC = bpy.context.scene; PIECES = []; DECORS = []


def collection(nom):
    c = bpy.data.collections.get(nom)
    if c is None:
        c = bpy.data.collections.new(nom); SC.collection.children.link(c)
    return c


def enregistre(d, module):
    """d : dict(p=Piece ou objet, nom, os_, libelle, ref, eclate=(0,0,0), atlas="T", densite=1.0, coupe=0)"""
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 50.0)); assert d["os_"] in K.GROUPES, (d["nom"], d["os_"]); assert d["nom"] not in {x.name for x in PIECES}, "nom en double " + d["nom"]
    o.name = d["nom"]; o.data.name = d["nom"]
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection("TRAIN").objects.link(o); inconnues = [m.name for m in o.data.materials if m.name not in F]; assert not inconnues, (d["nom"], "finitions inconnues", inconnues)
    o["groupe"] = "TRAIN"; o["os"] = d["os_"]; o["libelle"] = d["libelle"]; o["ref"] = str(d.get("ref", "")); o["repere"] = "helice"; o["eclate"] = [float(x) for x in d.get("eclate", (0, 0, 0))]; o["atlas"] = d.get("atlas", "T"); o["densite"] = float(d.get("densite", 1.0)); o["coupe"] = int(d.get("coupe", 0)); o["module"] = module
    o["niv"] = int(d.get("niv", 0))                                            # dernier niveau de detail ou la piece existe encore : 0 = automatique, 1 = le plus fin seulement, 5 = tous
    for k in ("ouvert", "creux"):
        if d.get(k): o[k] = 1
    PIECES.append(o); return o


def empreinte(m):
    """Resume du module et de tout ce qu'il importe dans ce dossier ; finitions.py n'y entre pas : il ne change pas les formes."""
    D = os.path.dirname(os.path.abspath(__file__)); lus, pile = {}, ["pieces_train_" + m]
    while pile:
        n = pile.pop(); f = os.path.join(D, n + ".py")
        if n in lus or n == "finitions" or not os.path.exists(f): continue
        lus[n] = open(f, "rb").read(); pile += re.findall(r"^\s*(?:from|import)\s+(\w+)", lus[n].decode("utf-8"), re.M)
    h = hashlib.md5(REGLES.encode())
    for n in sorted(lus): h.update(n.encode() + lus[n])
    return h.hexdigest()


def reprend(m):
    """Pieces d'un module inchange, telles qu'elles etaient a la sortie de pieces() ; None s'il faut le refaire."""
    f = os.path.join(SORTIE, "modules", m)
    if OPT.get("reprise", "1") == "0" or not os.path.exists(f + ".txt") or open(f + ".txt").read() != empreinte(m): return None
    with bpy.data.libraries.load(f + ".blend", link=False) as (a, b): b.objects = list(a.objects)
    L = sorted(b.objects, key=lambda o: o["rang"])
    for o in L:
        collection("TRAIN").objects.link(o); del o["rang"]; PIECES.append(o)
        for i, x in enumerate(o.data.materials):                      # une matiere deja presente dans le fichier est renommee .001 a la lecture
            n = x.name.split(".")[0]; y = bpy.data.materials.get(n)
            if y is None: x.name = n
            elif y != x: o.data.materials[i] = y
    return L


def garde(m, L):
    d = os.path.join(SORTIE, "modules"); os.makedirs(d, exist_ok=True); f = os.path.join(d, m)
    for i, o in enumerate(L): o["rang"] = i
    bpy.data.libraries.write(f + ".blend", set(L), compress=True); open(f + ".txt", "w").write(empreinte(m))
    for o in L: del o["rang"]


for m in MODULES:
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces_train_%s.py" % m)):
        print("module absent :", m); continue
    t = time.time(); mod = importlib.import_module("pieces_train_" + m); L = reprend(m); n = 0; repris = L is not None
    if not repris: L = [enregistre(d, m) for d in mod.pieces()]; garde(m, L)
    for o in L: o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    DECORS += [dict(d, module=m) for d in getattr(mod, "DECORS", [])]; print("module %-10s %3d objets %7d triangles  %.1f s%s" % (m, len(L), n, time.time() - t, " (repris)" if repris else ""), flush=True)

# ------------------------------------------------------------------ plaques et etiquettes : objets a part, avec la meme articulation que leur piece porteuse
from formes import repere
for d in DECORS:
    o = bpy.data.objects.get(d["sur"])
    if o is None:
        print("decor sans piece porteuse :", d["nom"], d["sur"]); continue
    q = AT.pose_decor(o, d, repere(d["o"], d["n"], d["x"])); q.name = "ETIQUETTE_" + d["nom"].upper(); q.data.name = q.name
    for c in list(q.users_collection):
        c.objects.unlink(q)
    collection("TRAIN").objects.link(q)
    for k in ("groupe", "os", "repere", "eclate", "atlas"):
        q[k] = o[k]
    q["libelle"] = d.get("libelle", "Étiquette"); q["ref"] = d.get("ref", ""); q["densite"] = 1.0; q["coupe"] = 0; q["module"] = d["module"]; q["decor"] = d["nom"]; PIECES.append(q)


REFONTE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); VUS = next((f for f in (os.path.join(REFONTE, "train_avant", "outils", "vus_train.exe"), os.path.join(REFONTE, "outils", "vus.exe")) if os.path.exists(f)), None); ECRANS = os.path.join(REFONTE, "train_avant", "ecrans.npz")          # lanceur de rayons ; peau du ventre et cloison, qui cachent sans etre a nous
ENTIERES = ("PHARE_GLACE", "PHARE_MARQUAGE", "ETIQUETTE_")          # jamais entamees ; les deux dernieres, la glace et le marquage ne cachent rien


def coupe(o, garde):
    """Ne laisse a la piece que les faces du masque ; les normales des coins restent exactement les memes."""
    me = o.data; n = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", n); tt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", tt); g = np.repeat(garde, tt)
    vi = lambda: np.array([l.vertex_index for l in me.loops]); co = lambda: np.array([v.co for v in me.vertices]).reshape(-1, 3); av = co()[vi()][g]; garde_faces(me, garde); assert len(me.loops) == g.sum() and np.abs(co()[vi()] - av).max() < 1e-6, ("ordre des coins", o.name); me.normals_split_custom_set(n.reshape(-1, 3)[g].tolist()); me.update()


def cherche_cachees():
    """Masque des faces a garder de chaque piece. Chaque triangle lance RAYONS rayons au hasard : la part qui sort de l'avion est son ouverture, au mieux de quatre etats du mecanisme (pose ; mi-course ; braque a fond de chaque cote).
    Il part s'il ne se voit pas (ouverture sous O_MIN) ou s'il est a la fois petit et au fond d'un creux (ouverture sous O_MAX et ouverture x aire sous A_VUE mm2 ; seuils plus hauts pour le logement, que l'on voit de plus loin). Les triangles qui partagent leur texture (tours repetes, optiques) gardent tous ou partent tous,
    pour que l'atlas les empile encore. Ensuite un trou d'une surface gardee est rebouche (triangle un peu visible entre deux voisins gardes, ou entoure de trois) et un triangle garde sans voisin est retire."""
    RAYONS, O_MIN = 320, .0045; SEUILS = dict(S=(.06, .30)); COMMUN = float(OPT.get("omax", .04)), float(OPT.get("avue", .10)); P = [o for o in PIECES if len(o.data.polygons)]; T, Q, N, U, V_ = [], [], [], [], []
    for o in P:
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); t, l, q, m = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32), np.empty(n, np.int32), np.empty(n, np.int32)
        me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("loops", l); me.loop_triangles.foreach_get("polygon_index", q); me.loop_triangles.foreach_get("material_index", m); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv)
        T.append((np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN)[t.reshape(-1, 3)]); Q.append(q); N.append(len(me.polygons)); u = np.round(uv.reshape(-1, 2)[l.reshape(-1, 3)] * 100).astype(np.int64).reshape(n, 6); U.append(np.unique(np.c_[m, u], axis=0, return_inverse=True)[1].ravel())
        V_.append(np.unique(np.round(c / IN * 2000).astype(np.int64), axis=0, return_inverse=True)[1].ravel()[t.reshape(-1, 3)])
    deb = np.cumsum([0] + [len(t) for t in T]); sign = "%d %.3f %d %d" % (deb[-1], sum(float(t.sum()) for t in T), os.path.getsize(ECRANS) if os.path.exists(ECRANS) else 0, RAYONS); f = os.path.join(SORTIE, "cachees.npz"); entier = [o.name.startswith(ENTIERES) for o in P]
    if os.path.exists(f) and str(np.load(f)["signature"]) == sign: H = np.load(f)["ouverture"]; print("faces cachees : calcul deja fait")
    else:
        E = np.load(ECRANS)["P"].astype(float) if os.path.exists(ECRANS) else np.zeros((0, 3, 3)); print("ecrans : %d triangles" % len(E) if len(E) else "ATTENTION : pas d'ecrans (%s), les pieces ne se cachent qu'entre elles" % ECRANS)
        drap = np.concatenate([np.full(len(t), 2 if e else 4, np.uint8) for e, t in zip(entier, T)] + [np.zeros(len(E), np.uint8)]); H = np.zeros(deb[-1], np.float32); tmp = os.path.join(SORTIE, "cachees_tmp")
        for e in ((1, 0, 0, 0), (.5, None, 0, 160), (1, 0, 28, 280), (1, 0, -28, 320)):
            M = K.etat(*e); W = np.concatenate([(t @ M[o["os"]][:3, :3].T + M[o["os"]][:3, 3]) for o, t in zip(P, T)] + [E]) * IN
            open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + W.astype(np.float32).tobytes()); drap.tofile(tmp + ".drap")
            r = subprocess.run([VUS, "fuite", tmp + ".tri", tmp + ".drap", tmp + ".oct", str(RAYONS), "0", os.environ.get("FILS", "8")], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
            H = np.maximum(H, np.fromfile(tmp + ".oct", np.uint16).reshape(-1, 2)[:deb[-1], 0] / RAYONS); print("   etat %-22s %d rayons par triangle : %d triangles jamais vus, %.0f s" % (e, RAYONS, int(((H == 0) & (drap[:deb[-1]] == 4)).sum()), time.time() - T0), flush=True)
        for x in (".tri", ".drap", ".oct"): os.remove(tmp + x)
        np.savez_compressed(f, signature=sign, ouverture=H)
    f = os.path.join(REFONTE, "train_avant", "rendues.npy"); RENDUES = None          # triangles que train_avant/outils/rappelle.py a vus sur des photos simulees alors qu'ils etaient retires : on les garde
    casier = lambda c, d=0.0: (np.floor(np.asarray(c, float) * 200 + d).astype(np.int64) + 200000) @ np.array([1, 1 << 20, 1 << 40])
    if os.path.exists(f): c = np.load(f); RENDUES = np.unique(np.concatenate([casier(c, np.array([i, j, k])) for i in (-.02, .02) for j in (-.02, .02) for k in (-.02, .02)]))
    R, DET = [], []
    for k, (o, q) in enumerate(zip(P, Q)):
        g = np.ones(N[k], bool)
        if not entier[k]:
            h = np.zeros(U[k].max() + 1); np.maximum.at(h, U[k], H[deb[k]:deb[k + 1]]); h = h[U[k]]; a = np.linalg.norm(np.cross(T[k][:, 1] - T[k][:, 0], T[k][:, 2] - T[k][:, 0]), axis=1) / 2 * 645.16; O_MAX, A_VUE = SEUILS.get(o["atlas"], COMMUN); vu = (h >= O_MIN) & ((h >= O_MAX) | (a * h >= A_VUE)); n = len(vu)
            e = np.sort(V_[k][:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); w = np.repeat(np.arange(n), 3); od = np.lexsort((e[:, 1], e[:, 0])); e, w = e[od], w[od]; i = np.nonzero((e[1:] == e[:-1]).all(1))[0]; x, y = w[i], w[i + 1]; ok = x != y; x, y = x[ok], y[ok]
            for tour in range(2): v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu = vu | (v >= 3) | ((v >= 2) & (h >= O_MIN))
            v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu &= ~((v == 0) & (a * h < .4) & (h < .10))
            if RENDUES is not None: vu |= np.isin(casier(T[k].mean(1)), RENDUES)
            DET.append((o.name, a, h)); h = np.zeros(U[k].max() + 1); np.maximum.at(h, U[k], vu); g[:] = False; np.logical_or.at(g, q, h[U[k]] > 0); DET[-1] += (g[q],)
        R.append((o, g))
    np.savez_compressed(os.path.join(SORTIE, "cachees_detail.npz"), noms=[d[0] for d in DET], n=[len(d[1]) for d in DET], aire=np.concatenate([d[1] for d in DET]).astype(np.float32), ouverture=np.concatenate([d[2] for d in DET]).astype(np.float32), garde=np.concatenate([d[3] for d in DET]))
    np.savez_compressed(os.path.join(SORTIE, "cachees_tout.npz"), noms=[o.name for o in P], os=[o["os"] for o in P], atlas=[o["atlas"] for o in P], n=[len(t) for t in T], tri=np.concatenate(T).astype(np.float32), garde=np.concatenate([g[q] for (o, g), q in zip(R, Q)]))          # pour train_avant/outils/trous_caches.py, sans Blender
    return R


def soude_normales(o, angle):
    """A chaque sommet, les coins dont les normales sont a moins de angle degres l'une de l'autre prennent la meme, moyenne ponderee par l'aire : le jeu ne dedouble plus le sommet. La lumiere d'une grande face ne change pas, son aire l'emporte."""
    from niveaux import lis
    me = o.data; vi = lis(me.loops, "vertex_index", 1, np.int32); N = lis(me.corner_normals, "vector", 3).astype(float); lt = lis(me.polygons, "loop_total", 1, np.int32); aire = np.repeat(lis(me.polygons, "area", 1), lt).astype(float) + 1e-12; M = N.copy(); actif = np.ones(len(vi), bool); z = math.cos(math.radians(angle)); nv = len(me.vertices)
    while actif.any():
        i = np.nonzero(actif)[0]; i = i[np.lexsort((-aire[i], vi[i]))]; p = np.r_[True, vi[i][1:] != vi[i][:-1]]; rep = np.zeros(nv, int); rep[vi[i][p]] = i[p]; k = i[(N[i] * N[rep[vi[i]]]).sum(1) >= z]; R = np.stack([np.bincount(vi[k], N[k, a] * aire[k], nv) for a in range(3)], 1); M[k] = R[vi[k]]; actif[k] = False
    M /= np.maximum(np.linalg.norm(M, axis=1), 1e-12)[:, None]; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(M.tolist()); me.update()


def points(L):
    """Nombre de points que verra le jeu : un sommet compte une fois par couple (normale, place sur la planche) different."""
    from niveaux import lis
    s = 0
    for o in L:
        me = o.data; co = np.round(lis(me.vertices, "co", 3) / IN * 2000).astype(np.int64); w = np.unique(co, axis=0, return_inverse=True)[1].ravel(); uv = lis((me.uv_layers.get("UVMap2") or me.uv_layers.active).data, "uv", 2); s += len(np.unique(np.c_[w[lis(me.loops, "vertex_index", 1, np.int32)], np.round(lis(me.corner_normals, "vector", 3) * 500).astype(np.int64), np.round(uv * 8192).astype(np.int64)], axis=0))
    return s


def tailles():
    """Ecrit sur chaque face la diagonale (pouces) du morceau entier dont elle fait partie : un niveau allege ne retire un morceau que s'il est petit pour de vrai, pas parce que ses faces cachees sont parties."""
    from niveaux import composantes, lis
    for o in PIECES:
        me = o.data
        if not len(me.polygons): continue
        l = composantes(me); co = lis(me.vertices, "co", 3) / IN; lo = np.full((len(l), 3), 1e9); hi = -lo; np.minimum.at(lo, l, co); np.maximum.at(hi, l, co); d = np.linalg.norm(hi - lo, axis=1); a = me.attributes.get("taille") or me.attributes.new("taille", "FLOAT", "FACE"); a.data.foreach_set("value", np.array([d[l[p.vertices[0]]] for p in me.polygons], np.float32))


def met_a_part(R):
    """Coupe les faces cachees et les range par groupe mobile dans des objets CACHE_<groupe>, sans planche. Rend le nombre de triangles retires par piece."""
    L = {}; bilan = []
    for o, g in R:
        if g.all(): continue
        me = o.data; me.calc_loop_triangles(); n0 = len(me.loop_triangles); q = bpy.data.objects.new("CACHE_" + o.name, me.copy()); collection("TRAIN").objects.link(q); garde_faces(q.data, ~g); L.setdefault(o["os"], []).append(q)
        if g.any(): coupe(o, g); me.calc_loop_triangles(); bilan.append((n0 - len(me.loop_triangles), n0, o.name))
        else: bilan.append((n0, n0, o.name)); PIECES.remove(o); n = o.name; bpy.data.objects.remove(o)
    for g, Q in L.items():
        for o in bpy.data.objects: o.select_set(False)
        for q in Q:
            for l in [l.name for l in q.data.uv_layers if l.name != "UVMap"]: q.data.uv_layers.remove(q.data.uv_layers[l])
            q.select_set(True)
        bpy.context.view_layer.objects.active = Q[0]
        if len(Q) > 1: bpy.ops.object.join()
        q = Q[0]; q.name = q.data.name = "CACHE_" + g; q["os"] = g; q["atlas"] = "-"; q["groupe"] = "TRAIN"; q["densite"] = 1.0; q["libelle"] = "Faces que personne ne voit"
    return bilan


def matieres_apercu():
    """Matieres simples d'apres finitions.py, pour les rendus de controle."""
    for m in bpy.data.materials:
        m.use_nodes = True; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        if m.name in F:
            c, r, me = F[m.name][:3]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
        elif m.name.startswith("decor_"):
            f = os.path.join(SORTIE, "decors", m.name[6:] + ".png"); f = f if os.path.exists(f) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "decors", m.name[6:] + ".png")
            if os.path.exists(f):
                t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); u = m.node_tree.nodes.new("ShaderNodeUVMap"); u.uv_map = "DECOR"; m.node_tree.links.new(u.outputs[0], t.inputs[0]); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .35


bilan = {}
for o in PIECES:
    o.data.calc_loop_triangles(); bilan[o["os"]] = bilan.get(o["os"], 0) + len(o.data.loop_triangles)
print("triangles", bilan, "total", sum(bilan.values())); print("plus lourds", sorted(((len(o.data.loop_triangles), o.name) for o in PIECES), reverse=True)[:12])
if BRUT:
    matieres_apercu()
else:
    # ------------------------------------------------------------------ UV : un atlas par famille ; normales ponderees, sauf pour les fonderies qui portent deja les leurs
    for o in PIECES:
        if len(o.data.polygons) and o.get("normales") != "champ" and "decor" not in o:
            AT.normales_ponderees(o)
    if OPT.get("copie") == "1": bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SORTIE, "brut.blend"), compress=True, copy=True)          # pieces entieres, fermees : pour controle_train.py et collisions_train.py
    tailles()
    if OPT.get("cachees", "1" if set(TOUS) <= set(MODULES) else "0") == "1":
        SC["cachees"] = 1; B = met_a_part(cherche_cachees()); print("faces cachees retirees : %d triangles" % sum(b[0] for b in B)); print("   " + ", ".join("%s %d/%d" % (n, a, b) for a, b, n in sorted(B, reverse=True)[:40]))
        bilan = {}
        for o in PIECES: o.data.calc_loop_triangles(); bilan[o["os"]] = bilan.get(o["os"], 0) + len(o.data.loop_triangles)
        print("triangles gardes", bilan, "total", sum(bilan.values()))
    L = [o for o in PIECES if len(o.data.polygons) and "decor" not in o and o["atlas"] in "TSR"]; avant = points(L)
    for o in L: soude_normales(o, 20.0 if o.get("normales") == "champ" else 12.0)
    print("points : %d avant la soudure des normales, %d apres" % (avant, points(L)), flush=True)
    for lettre, nom, taille in ATLAS:
        lots = [(o, None) for o in PIECES if o["atlas"] == lettre and len(o.data.polygons)]
        if lots:
            cote = taille - (taille // 32 if lettre == "R" else 0); SC["ppi_" + lettre] = AT.range_atlas(nom, lots, 0, 0, cote, taille, marge_px=4, bavard=10)      # R : bande du haut reservee a la roue floue
    SC["decors"] = json.dumps([dict(nom=d["nom"], rug=d.get("rug", .34), met=d.get("met", 0.0)) for d in DECORS if bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())])
SC.unit_settings.system = "METRIC"; SC.unit_settings.length_unit = "MILLIMETERS"; SC["source"] = "Train avant du TBM 960"; os.makedirs(SORTIE, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
f = os.path.join(SORTIE, OPT.get("nom", "train0.blend" if BRUT else "train1.blend")); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
