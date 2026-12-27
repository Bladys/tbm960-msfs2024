# -*- coding: utf-8 -*-
"""Cuit les textures du fuselage depuis fus1.blend : A et B (peau), Q (empennage, equipements), D (ouvrants, coffre), C (cabine).
blender --background --python cuire_fus.py -- <dossier de travail> [lettres] [cartes, par exemple AO,FINITION]        ATLAS=1024 pour un essai rapide

Les pieces d'un meme groupe mobile sont d'abord reunies en un seul maillage (cuisson bien plus rapide, et la crasse se loge aussi dans l'angle entre deux pieces). L'occlusion se
cuit ouvrant par ouvrant : la peau ne garde pas l'ombre d'une porte qui s'ouvre. Vitrages (V), pieces lumineuses (L) et etiquettes (E) n'ont pas de carte cuite."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cuisson as CU
import mouvement_fus as K
import jeux_fus as JF

ARGS = sys.argv[sys.argv.index("--") + 1:]; D = ARGS[0]; LETTRES = ARGS[1] if len(ARGS) > 1 else JF.LETTRES; PASSES = ARGS[2].split(",") if len(ARGS) > 2 else None
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "fus1.blend"))
for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.get("atlas") in ("E", "I", "J", "U", "H", "N") or not len(o.data.polygons))]: bpy.data.objects.remove(o)
for m in [m for m in bpy.data.materials if m.name.startswith("decor_")]: bpy.data.materials.remove(m)
CU.prepare(D, []); JEUX = {l: (j["nom"], CU.TA * j["cote"] // 4096) for l, j in JF.JEUX.items()}; TOUT = [o for o in bpy.data.objects if o.type == "MESH"]
for o in TOUT:                                                                 # jumelles : elles font de l'ombre, mais rien n'est cuit pour elles
    if o.get("jumeau"): o["atlas"] = "Z"
# pieces de la cabine que l'integration remplace par celles du poste (meme regle que porte6/src/ensemble_fus.py) : absentes du jeu, elles ne font plus d'ombre sur leurs voisines. REMPLACEES=0 : ancien comportement
REMPL = set(); GARDEES = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/semis6_entieres.json"
if os.environ.get("REMPLACEES", "1") == "1" and os.path.exists(GARDEES):
    import json
    garde = set(json.load(open(GARDEES, encoding="utf-8")))
    for o in TOUT:
        if o.get("atlas") in ("C", "G", "S", "M") and o.get("os") == "FUSELAGE" and o.name.split(".")[0] not in garde and max(-(o.matrix_world @ v.co).y for v in o.data.vertices) / .0254 > -150: o["remplacee"] = 1; REMPL.add(o.name)
    print("pieces remplacees par le poste, sans ombre : " + ", ".join(sorted(REMPL)), flush=True)
OMBRENT = (set(JEUX) | set("ZRM")) - {"K"}          # K : ancien poste simple, absent de l'avion detaille ; il noircissait les parois neuves placees derriere lui (retour copie 6)


# pieces vues seulement depliees, loin de leur place porte fermee : elles ne s'ombrent qu'elles-memes
SEULS = ("ESC_MARCHE", "ESC_BARRES", "MP_", "RAMPE", "VERIN_CAB", "SOUTE_VERIN", "CABLE_CAB")


def ensemble(o):
    """Ouvrant auquel appartient la piece : premier groupe mobile sous le fuselage."""
    g = o["os"]
    if g.startswith(SEULS): return g
    while K.GROUPES[g]["parent"] not in (None, "FUSELAGE"): g = K.GROUPES[g]["parent"]
    return g


# poignees, boutons et loquets : ils bougent par rapport a leur porte, leur ombre ne doit pas rester sur la garniture ou la tole
LEVIERS = {g for g in K.GROUPES if g.startswith(("PC_LEVIER", "PC_BOUTON", "PP_LEVIER", "PP_BOUTON", "PP_CORDON", "SOUTE_LOQUET", "SOUTE_GACHETTE", "GPU_LOQUET", "GPU_GACHETTE", "ISSUE_POIGNEE", "ISSUE_CACHE"))}


def normales(me):
    v = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", v); return v.reshape(-1, 3)


def reunit():
    """Un maillage par atlas et par groupe mobile ; les normales des coins doivent rester les memes."""
    G = {}
    for o in TOUT:
        if o["atlas"] in JEUX: G.setdefault((o["atlas"], o["os"], int(o.get("remplacee", 0))), []).append(o)
    R = [o for o in TOUT if o["atlas"] not in JEUX]
    for (l, g, rp), P in sorted(G.items()):
        P.sort(key=lambda o: o.name); av = np.concatenate([normales(o.data) for o in P]); at, os_ = l, g
        for o in bpy.data.objects: o.select_set(False)
        for o in P:
            o.hide_set(False); o.hide_render = False; o.data.uv_layers.active = o.data.uv_layers["UVMap"]; o.select_set(True)
            for c in [c.name for c in o.data.uv_layers if c.name not in ("UVMap", "TISSU")]: o.data.uv_layers.remove(o.data.uv_layers[c])
        bpy.context.view_layer.objects.active = P[0]
        if len(P) > 1: bpy.ops.object.join()
        o = P[0]; o.name = "LOT_%s_%s%s" % (l, g, "_REMPLACEES" if rp else ""); o["atlas"], o["os"] = at, os_; o["remplacee"] = rp; o.data.uv_layers.active = o.data.uv_layers["UVMap"]; ap = normales(o.data); d = np.sort(np.round(av @ [1, 7, 49], 2)) - np.sort(np.round(ap @ [1, 7, 49], 2)) if len(av) == len(ap) else np.array([9.0])
        if np.abs(d).max() > .3 or np.mean(np.abs(d) > .05) > .002: print("  ATTENTION normales changees par la reunion :", o.name, len(av), len(ap), "ecart max %.2f, part %.4f" % (np.abs(d).max(), np.mean(np.abs(d) > .05)))
        R.append(o)
    print("%d pieces reunies en %d maillages, %.0f s" % (len(TOUT), len(R), CU.time.time() - CU.T0), flush=True); return R


# occlusion des planches interieures : quatre fois plus d'echantillons, puis un lissage ilot par ilot (lisse_ao.py, Python de l'atelier). Le grain se voyait a l'ombre (retour copie 6). La peau (A, B, F, Q, D) ne change pas.
FINES = set("CPGST"); LISSEUR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lisse_ao.py"); VENV = "H:/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; _image, _sauve = CU.image, CU.sauve


def image_ao(nom, taille, genre):
    if not nom.endswith("_ao"): return _image(nom, taille, genre)
    im = bpy.data.images.new(nom, taille, taille, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.generated_color = (1, 1, 1, 0); return im      # alpha : pixels vraiment cuits


def sauve_ao(im, D):
    if not im.name.endswith("_ao"): return _sauve(im, D)
    import subprocess
    n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1]; f = os.path.join(D, im.name); np.savez(f + "_brut.npz", ao=a[..., 0].astype(np.float16), plein=a[..., 3] > 0); bpy.data.images.remove(im); del a
    p = subprocess.run([VENV, "-X", "utf8", "-B", LISSEUR, f + "_brut.npz", f + ".png"], capture_output=True, text=True, encoding="utf-8", env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); print(p.stdout.rstrip(), flush=True); assert p.returncode == 0, "lissage de l'occlusion : " + p.stderr[-800:]; os.remove(f + "_brut.npz")


TOUT = reunit()
for L in LETTRES:
    nom, taille = JEUX[L]; objs = [o for o in TOUT if o["atlas"] == L]
    CU.image, CU.sauve = (image_ao, sauve_ao) if L in FINES else (_image, _sauve); CU.CARTES["AO"] = ("ao", "lin", 640 if L in FINES else 160)
    if objs:
        lots = []
        for e in sorted({ensemble(o) for o in objs}):
            voisins = [o for o in TOUT if ensemble(o) == e and o["atlas"] in OMBRENT and not o.get("remplacee")]; cibles = [o for o in objs if ensemble(o) == e and not o.get("remplacee")]; rempl = [o for o in objs if ensemble(o) == e and o.get("remplacee")]
            if rempl: lots.append((rempl, voisins + rempl))
            lots += [([o for o in cibles if o["os"] not in LEVIERS], [o for o in voisins if o["os"] not in LEVIERS]), ([o for o in cibles if o["os"] in LEVIERS], voisins)]
        CU.jeu(D, nom, taille, objs, lots, 4.0, PASSES or ("COULEUR", "ORM", "NORMALE", "AO", "FINITION", "POSITION", "ORIENT"))
print("cuisson finie en %.0f s" % (CU.time.time() - CU.T0))
