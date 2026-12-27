# -*- coding: utf-8 -*-
"""assemble.py : reunit les dernieres formes basses des zones, refait l'atlas commun des gravures, controle les frontieres et rend les vues d'ensemble.

blender -b --factory-startup -t 4 --python assemble.py -- [images] [controle] [vues=oeil,jeu,droite,large] [zones=a,b]
Prend dans l'ordre : zones/<zone>/sortie/<zone>_bas.blend, puis <zone>_volumes.blend, puis le .blend le plus recent du dossier sortie."""
import glob, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *
import matieres as MA, gravures as G, rendu as RE, controle
from mathutils.bvhtree import BVHTree
SORTIE = os.path.join(ICI, "assemblage"); IM = os.path.join(ICI, "images"); ATLAS = os.path.join(ICI, "atlas")


def fichier(z):
    d = os.path.join(D, "zones", z, "sortie")
    for n in (z + "_bas.blend", z + "_volumes.blend"):
        if os.path.exists(os.path.join(d, n)): return os.path.join(d, n)
    f = [x for x in glob.glob(os.path.join(d, "*.blend")) if not x.endswith("_haut.blend")]; return max(f, key=os.path.getmtime) if f else None


def reunit(zones=None):
    """Charge les formes basses. Rend {zone: [objets]} et la liste des defauts de livraison."""
    Z, defauts = {}, []; coll("BAS")                                                                                    # d'abord notre collection : les BAS charges s'appellent alors BAS.001
    for z in zones or ZONES:
        f = fichier(z)
        if f is None: defauts.append((z, "aucune forme basse dans sortie/")); continue
        avant = set(bpy.data.objects); mats = set(bpy.data.materials)
        with bpy.data.libraries.load(f, link=False) as (src, dst):
            if "BAS" in src.collections: dst.collections = ["BAS"]
            else: dst.objects = list(src.objects)
        O = [o for o in bpy.data.objects if o not in avant and o.type == "MESH"]; c = coll("Z_" + z); B = coll("BAS")
        for o in O:
            for k in list(o.users_collection): k.objects.unlink(o)
            c.objects.link(o); B.objects.link(o); o["zone"] = z; o.hide_render = False
        for x in list(bpy.data.collections):
            if x.name.startswith("BAS.") and not x.objects: bpy.data.collections.remove(x)
        for m in [m for m in bpy.data.materials if m not in mats]:                                         # planche.001 -> planche
            b = m.name.rsplit(".", 1)[0] if m.name.rsplit(".", 1)[-1].isdigit() and "." in m.name else None
            if b and b in bpy.data.materials: m.user_remap(bpy.data.materials[b]); bpy.data.materials.remove(m)
        for o in O:
            if "." in o.name: defauts.append((z, "nom de noeud en double : " + o.name))
        autres = sorted({m.name.split("__")[0] for o in O for m in o.data.materials if m and m.name.startswith("CKP_")} - {ZONES[z], *COMMUNES})
        if autres: defauts.append((z, "matieres d'une autre zone : %s" % autres))
        Z[z] = O; print("%-15s %4d noeuds %7d triangles  %s (%s)" % (z, len(O), sum(tris(o) for o in O), os.path.basename(f), time.strftime("%H:%M", time.localtime(os.path.getmtime(f)))), flush=True)
    bpy.context.view_layer.update(); return Z, defauts


def cartes(z, O=None):
    """Vrai si la zone a livre ses trois cartes et, quand ses objets O sont donnes, si sa forme basse porte deja la matiere unique."""
    d = os.path.join(D, "zones", z, "sortie", "texture"); return (O is None or {m.name.split(".")[0].split("__")[0] for o in O for m in o.data.materials if m} <= {ZONES[z], *COMMUNES}) and all(os.path.exists(os.path.join(d, "%s_%s.png" % (ZONES[z], s))) for s in ("ALBD", "COMP", "NORM"))


def finitions(Z, toutes=False):
    """Zones sans cartes 4K (ou toutes) : les faces reprennent la finition notee par atelier.finalise."""
    for z, O in Z.items():
        if cartes(z, O) and not toutes: continue
        for me in {o.data for o in O if "finitions" in o.data and "fin" in o.data.attributes}:
            L = json.loads(me["finitions"]); mi = np.zeros(len(me.polygons), np.int32); me.attributes["fin"].data.foreach_get("value", mi); me.materials.clear()
            for v, f in L:
                if f and v not in MA.F: MA.F[v] = tuple(tuple(x) if isinstance(x, list) else x for x in f)
                me.materials.append(bpy.data.materials.get(v) or bpy.data.materials.new(v) if v else bpy.data.materials.get(ZONES[z]) or bpy.data.materials.new(ZONES[z]))
            me.polygons.foreach_set("material_index", mi); me.update()


def hautes(Z):
    """Pour les images d'etape : les zones sans cartes 4K montrent leur forme haute (sortie/<zone>_haut.blend), a la place des formes basses de meme nom."""
    for z, O in Z.items():
        f = os.path.join(D, "zones", z, "sortie", z + "_haut.blend")
        if cartes(z, O) or not os.path.exists(f): continue
        avant = set(bpy.data.objects); coll("HAUT")
        with bpy.data.libraries.load(f, link=False) as (src, dst): dst.collections = ["HAUT"] if "HAUT" in src.collections else []
        N = [o for o in bpy.data.objects if o not in avant and o.type == "MESH"]; c = coll("H_" + z)
        for o in N:
            for k in list(o.users_collection): k.objects.unlink(o)
            c.objects.link(o)
        noms = {o.name.split("__")[0] for o in N}
        for o in O:
            if o.name in noms: o.hide_render = True
        for m in list(bpy.data.materials):
            b = m.name.rsplit(".", 1)[0]
            if b != m.name and m.name.rsplit(".", 1)[-1].isdigit() and b in bpy.data.materials: m.user_remap(bpy.data.materials[b]); bpy.data.materials.remove(m)
        print("  %s : forme haute (%d objets, %d faces)" % (z, len(N), sum(len(o.data.polygons) for o in N)), flush=True)


def grain_de(O, nom):
    """(grain, repetitions du carreau) d'une matiere a grain, mesure sur les objets qui la portent."""
    import grains as GR; L = []; vu = set()
    for o in O:
        me = o.data; N = [m.name if m else "" for m in me.materials]
        if nom not in N or me.name in vu or not me.uv_layers: continue
        vu.add(me.name); me.calc_loop_triangles(); k = len(me.loop_triangles); T, tm, vi, co, uv = np.zeros(k * 3, np.int32), np.zeros(k, np.int32), np.zeros(len(me.loops), np.int32), np.zeros(len(me.vertices) * 3, np.float32), np.zeros(len(me.loops) * 2, np.float32); me.loop_triangles.foreach_get("loops", T); me.loop_triangles.foreach_get("material_index", tm); me.loops.foreach_get("vertex_index", vi); me.vertices.foreach_get("co", co); me.uv_layers[0].data.foreach_get("uv", uv); L.append((co.reshape(-1, 3)[vi], None, uv.reshape(-1, 2), T.reshape(-1, 3)[tm == N.index(nom)]))
    return GR.grain(nom), GR.echelle(L, GR.grain(nom))[0]


def habille(Z):
    """Cartes 4K quand la zone les a livrees, sinon les finitions, sinon un gris neutre."""
    finitions(Z); MA.habille()
    for z in Z:
        d = os.path.join(D, "zones", z, "sortie", "texture"); n = ZONES[z]; m = bpy.data.materials.get(n)
        if m is None: continue
        if cartes(z, Z[z]):
            MA.texturee(n, d); g = [x.name for x in bpy.data.materials if x.name.startswith(n + "__")]; print("  %s : cartes 4K%s" % (n, ", grains " + ", ".join(x.split("__")[1] for x in g) if g else ""))
            for x in g: MA.texturee(x, d, grain_de(Z[z], x))
        else: MA.noeuds(m, ((120, 122, 126), .6, 0, .03, .03, ((130, 130, 130), 0), 0, None))
    for m in bpy.data.materials:
        if m.users and not m.name.startswith(("CKP_", "TBM960_")) and m.name not in MA.F and not (m.node_tree and "PBR" in m.node_tree.nodes): MA.noeuds(m, ((128, 124, 118), .6, 0, .03, .03, ((130, 130, 130), 0), 0, None))


def textes(Z):
    """Atlas commun CKP_GRAVURES et CKP_VOYANTS, puis les mailles de chaque zone posees dessus."""
    F = {z: os.path.join(D, "zones", z, "sortie", "gravures.json") for z in Z}; F = {z: f for z, f in F.items() if os.path.exists(f)}
    for o in [o for o in bpy.data.objects if o.name.endswith(("_GRAV", "_GRAVURES"))]:
        if o.get("zone") in F: Z[o["zone"]].remove(o); bpy.data.objects.remove(o)
    if not F: return
    G.dessine(ATLAS, list(F.values()))
    for z, f in F.items():
        for o in G.pose(z, json.load(open(f, encoding="utf-8")), ATLAS): o["zone"] = z; coll("Z_" + z).objects.link(o); Z[z].append(o)
    G.pose_voyants(ATLAS)


def solides(Z, z=None):
    return [o for k in ([z] if z else Z) for o in Z[k] if not o.name.endswith(("_GRAV", "_GRAVURES")) and "LUM_" not in o.name and not o.name.endswith("_LUM")]


def _nuage(O):
    V, T, I, k = [], [], [], 0
    for i, o in enumerate(O): v, t = controle._tableaux(o); V.append(v); T.append(t + k); I.append(np.full(len(t), i)); k += len(v)
    return np.vstack(V), np.vstack(T), np.concatenate(I)


def frontieres(Z):
    """Recouvrements et faces confondues entre zones, par paire d'objets, avec leur place dans H."""
    X = []; N = {z: (O, *_nuage(O)) for z in Z for O in [solides(Z, z)] if O}; B = {z: BVHTree.FromPolygons(v.tolist(), t.tolist(), all_triangles=True) for z, (O, v, t, i) in N.items()}; L = sorted(N)
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            q = {}
            for ta, tb in B[a].overlap(B[b]): k = (N[a][0][N[a][3][ta]].name, N[b][0][N[b][3][tb]].name); q.setdefault(k, []).append(N[a][1][N[a][2][ta]].mean(0))
            for (x, y), c in sorted(q.items(), key=lambda e: -len(e[1])): c = R.blender_vers_h(np.array(c)); X.append(dict(zones=[a, b], noeuds=[x, y], croisements=len(c), centre=[round(float(v), 2) for v in np.median(c, 0)], de=[round(float(v), 2) for v in c.min(0)], a=[round(float(v), 2) for v in c.max(0)]))
    O = solides(Z); zo = {o.name: o["zone"] for o in O}; C = {k: v for k, v in controle.confondues(O).items() if len({zo[n] for n in k.split(" / ")}) > 1}; return X, C


def trous(Z, n=360000, cap=115):
    """Rayons partis de trois yeux vers l'avant et les cotes : ceux qui ne touchent rien (trou) ou touchent le dos d'une face. Regroupes par direction."""
    O = solides(Z); V, T, I = _nuage(O); b = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); g = np.random.default_rng(3); X, dos, face = [], {}, {}
    for nom, y in (("pilote", R.OEIL), ("jeu", R.OEIL_JEU), ("copilote", R.OEIL_DROIT)):
        e = Vector(R.h_vers_blender(y).tolist()); c = np.radians(g.uniform(-cap, cap, n // 3)); s = np.arcsin(g.uniform(-1, 1, n // 3)); A = np.stack([-np.sin(c) * np.cos(s), np.sin(s), np.cos(c) * np.cos(s)], 1); W = R.dir_blender(A); q = {}
        for i in range(len(W)):
            p, no, j, d = b.ray_cast(e, Vector(W[i]), 8)
            if j is None: k = (round(math.degrees(c[i]) / 5) * 5, round(math.degrees(s[i]) / 5) * 5); q[k] = q.get(k, 0) + 1
            elif float(N[j] @ W[i]) <= 0: face[I[j]] = face.get(I[j], 0) + 1
            else: z = O[I[j]]; dos.setdefault(z.name, []).append(R.blender_vers_h(np.array(p)))
        X.append(dict(oeil=nom, perdus=sum(q.values()), part=round(100 * sum(q.values()) / len(W), 2), directions=[dict(cap=k[0], site=k[1], rayons=v) for k, v in sorted(q.items(), key=lambda e: -e[1])[:40]]))
    return X, [dict(noeud=k, zone=bpy.data.objects[k]["zone"], rayons=len(v), part=round(len(v) / (len(v) + sum(n for i, n in face.items() if O[i].name == k)), 2), centre=[round(float(x), 2) for x in np.median(np.array(v), 0)]) for k, v in sorted(dos.items(), key=lambda e: -len(e[1]))]


def avis(o, L):
    """Avis sur une commande cachee a plus de 20 % : ce qui la cache est-il a sa place sur le vrai avion ?"""
    if not L: return "tournee vers l'arriere ou de profil"
    n, z, p = L[0]
    if z == "volants": return "cache aussi sur l'avion (volant ou colonne)"
    if z == o["zone"]: return "cache par sa propre zone : a verifier"
    if n.startswith(("SIE_", "PAL_", "CONSOLE", "CON_")): return "cache aussi sur l'avion (siege, console ou palonnier)"
    if z == "coque": return "a corriger"
    return "a verifier"


def visibilite(Z, k=48, seuil=.7):
    """Voyants, ecrans et commandes caches a l'oeil par une piece d'une AUTRE zone : par oeil, la part visible (des faces tournees vers l'oeil) et la piece qui cache le plus. Les vitres ne cachent rien. La liste de reference est celle de regard.py, faite sur l'export."""
    O = [o for o in solides(Z) if not o.name.endswith(("_VERRE", "_VITRE"))]; V, T, I = _nuage(O); b = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); C = V[T].mean(1); g = np.random.default_rng(5); mob = set(); X = []
    for z in Z:
        f = os.path.join(D, "zones", z, "sortie", "mouvements.json")
        if os.path.exists(f): mob |= {m["noeud"] for m in json.load(open(f, encoding="utf-8"))}
    tous = {o.name for L in Z.values() for o in L}; PI = []
    for i, o in enumerate(O):
        if not (o.name in mob or o.name + "_LUM" in tous or any(m and m.name.startswith(("TBM960_ECRAN", "CKP_VOYANTS")) for m in o.data.materials)): continue
        a, e = np.searchsorted(I, i), np.searchsorted(I, i, "right"); r = {}
        for nom, y in (("pilote", R.OEIL), ("jeu", R.OEIL_JEU), ("copilote", R.OEIL_DROIT)):
            q = np.array(R.h_vers_blender(y)); d = C[a:e] - q; w = np.maximum(-(N[a:e] * d).sum(1), 0) / np.maximum((d * d).sum(1) ** 1.5, 1e-9)
            if w.sum() < 1e-7: continue
            t = T[a:e][g.choice(e - a, k, p=w / w.sum())]; u = g.dirichlet((1, 1, 1), k); P = (V[t] * u[..., None]).sum(1); vu, qui = 0, {}
            for p in P:
                v = p - q; l = float(np.linalg.norm(v)); _, _, j, h = b.ray_cast(Vector(q.tolist()), Vector((v / l).tolist()), l + .01)
                if j is None or h > l - .0008 or I[j] == i: vu += 1
                else: qui[I[j]] = qui.get(I[j], 0) + 1
            r[nom] = (round(vu / k, 2), sorted(((O[j].name, O[j]["zone"], round(c / k, 2)) for j, c in qui.items()), key=lambda x: -x[2])[:3])
        if "pilote" in r and r["pilote"][0] < .8: PI.append(dict(noeud=o.name, zone=o["zone"], visible=r["pilote"][0], jeu=r.get("jeu", (None,))[0], cache_par=[list(x) for x in r["pilote"][1]], avis=avis(o, r["pilote"][1])))
        for nom, (part, L) in r.items():
            L = [x for x in L if x[1] != o["zone"]]
            if part < seuil and L and L[0][2] > .2: X.append(dict(noeud=o.name, zone=o["zone"], oeil=nom, visible=part, cache_par=L[0][0], zone_qui_cache=L[0][1], part_cachee=L[0][2]))
    ecrit_json(os.path.join(SORTIE, "caches_blender.json"), sorted(PI, key=lambda x: (x["avis"], x["zone"], x["noeud"])))
    return sorted(X, key=lambda x: (x["zone_qui_cache"], x["cache_par"], x["zone"], x["noeud"]))


def montre_lum(allumes=()):
    for o in bpy.data.objects:
        if "LUM_" in o.name or o.name.endswith("_LUM"): o.hide_render = o.name not in allumes


VUES = dict(oeil=lambda f: RE.oeil(f), jeu=lambda f: RE.jeu(f), bas=lambda f: RE.oeil(f, cap=12, site=-38), haut=lambda f: RE.oeil(f, cap=10, site=48, champ=80), gauche=lambda f: RE.oeil(f, cap=-42, site=-28), droite=lambda f: RE.oeil(f, cap=48, site=-22), copilote=lambda f: RE.oeil(f, cap=-18, site=-16, place=R.OEIL_DROIT), large=lambda f: RE.oeil(f, cap=0, site=-12, champ=86, place=(0, 27, -152)))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["images", "controle"]; opt = dict(x.split("=", 1) for x in a if "=" in x); t0 = time.time(); os.makedirs(SORTIE, exist_ok=True); vide(); Z, defauts = reunit(opt["zones"].split(",") if "zones" in opt else None); "images" in a and "bas" not in a and hautes(Z); habille(Z); textes(Z); montre_lum(); print("reunis en %.0f s ; %d noeuds, %d triangles" % (time.time() - t0, sum(map(len, Z.values())), sum(tris(o) for O in Z.values() for o in O)), flush=True)
    for d in defauts: print("DEFAUT", d)
    if "images" in a:                                     # formes hautes (sauf option bas) tant que les cartes 4K d'une zone manquent
        RE.prepare(opt.get("lumiere", "studio"), int(opt.get("ech", 64)))
        for v in opt.get("vues", "oeil").split(","): VUES[v](os.path.join(IM, "ensemble_%s.png" % v))
    if "controle" in a:
        X, C = frontieres(Z); H, dos = trous(Z); r = dict(heure=time.strftime("%H:%M"), defauts=defauts, recouvrements=X, confondues=C, trous=H, faces_vues_de_dos=dos, triangles={z: sum(tris(o) for o in O) for z, O in Z.items()}); ecrit_json(os.path.join(SORTIE, "frontieres.json"), r)
        print("recouvrements entre zones : %d paires ; faces confondues : %d paires ; rayons perdus : %s ; vues de dos : %d noeuds" % (len(X), len(C), {h["oeil"]: "%.2f %%" % h["part"] for h in H}, len(dos)))
        for x in X[:25]: print("  croise", x["zones"], x["noeuds"], x["croisements"], x["centre"])
        for d in dos[:40]: print("  dos %-22s %-14s %4d rayons, %3.0f %% de ce qu'on en voit, vers %s" % (d["noeud"], d["zone"], d["rayons"], 100 * d["part"], d["centre"]))
        for h in H: print("  trous vus de", h["oeil"], h["directions"][:8])
    sauve(os.path.join(SORTIE, "ensemble.blend")); print("assemblage termine en %.0f s" % (time.time() - t0))
