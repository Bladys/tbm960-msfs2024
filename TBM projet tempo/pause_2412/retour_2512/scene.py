# -*- coding: utf-8 -*-
"""scene.py : l'avion complet de la copie d'essai, tel que le jeu l'affiche (niveau 0, livree Raystudio), lance de rayons sans Blender ni carte graphique.
Repere du modele, en metres : x vers la gauche de l'avion, y vers le haut, z vers le nez.  rend(cam, L, H, ...) -> image + piece vue a chaque pixel."""
import sys, os, json, subprocess, numpy as np
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "avion/src")
from gltf_np import Modele
sys.path.append(T + "atelier/commun"); import file_attente                          # deux rendus a la fois au plus, tous agents confondus
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
P = T + "cockpit_d/integration/projet/"; EXE = T + "cockpit_d/zones/coque/travail/vue/rayons.exe"; ICI = T + "pause_2412/retour_2512/"
OUVERT = dict(FUSELAGE=dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=0.), COCKPIT=dict(POR_013=5.33), TABLETTE=dict(TAB_PORTE=5.33))
FERME = dict(FUSELAGE={}, COCKPIT={}, TABLETTE={})
MODULES = ["FUSELAGE", "CAPOT", "HELICE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT", "COCKPIT", "TABLETTE"]
_T = {}
def texture(u, livree):
    u = os.path.basename(u.replace("\\", "/"))
    if (u, livree) not in _T:
        f = P + "texture." + livree + "/" + u if livree else ""; f = f if f and os.path.exists(f) else P + "texture/" + u; r = None
        if os.path.exists(f):
            im = Image.open(f).convert("RGBA"); q = 2048; im = im.resize((min(q, im.size[0]), min(q, im.size[1])), Image.BOX) if max(im.size) > q else im; r = np.asarray(im)
        _T[(u, livree)] = r
    return _T[(u, livree)]
def charge(modules=MODULES, temps=OUVERT, livree="RAYSTUDIO_N530VX", verres=False, saute=(), niveau=0, dossier=None):
    """liste de dict(module, noeud, matiere, V (n,3,3) m, UV (n,3,2), image, facteur, decal, trou, deux)"""
    L = []
    for m in modules:
        d = Modele("%s/TBM960_%s_LOD%d.gltf" % (dossier or P + "model", m, niveau)); j = d.j
        for n, (i, k), ma, X, I in d.morceaux(temps.get(m) or None):
            nm = ma.get("name", ""); ex = ma.get("extensions", {}); dec = "ASOBO_material_geometry_decal" in ex; mode = ma.get("alphaMode", "OPAQUE")
            if "COLLISION" in nm or "ZONE_DE_CLIC" in nm or "OCCULTEUR" in nm or "OCCULTEUR" in n or n.startswith(("TBM960_COL_", "TAB_ZONE")) or n in saute: continue
            verre = mode == "BLEND" and not dec
            if verre and not verres: continue
            p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]; uv = np.zeros((len(X), 2))
            if "TEXCOORD_0" in p["attributes"]:
                a = j["accessors"][p["attributes"]["TEXCOORD_0"]]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5131: np.float16, 5122: np.int16}[a["componentType"]]; q = np.frombuffer(d.b, ct, a["count"] * 2, o).reshape(-1, 2); uv = (q.view(np.float16) if ct is np.uint16 and not a.get("normalized") else q / 65535. if ct is np.uint16 else q).astype(float)
            b = ma.get("pbrMetallicRoughness", {}); t = b.get("baseColorTexture", {}).get("index"); im = None
            if t is not None:
                tx = j["textures"][t]; s = tx.get("source"); s = next(iter(tx["extensions"].values()))["source"] if s is None else s; im = texture(j["images"][s]["uri"], livree)
            L.append(dict(module=m, noeud=n, mat=nm, V=X[I], UV=uv[I], im=im, fac=np.array(b.get("baseColorFactor", (1, 1, 1, 1)), float), dec=dec, trou=mode == "MASK", deux=ma.get("doubleSided", False), verre=verre, no=len(L)))
    return L
def camera(o, a, r, g): return np.r_[o, a, r, g].astype(np.float32)
def regarde(o, v, champ_v):
    """camera en o qui regarde v ; champ_v = tangente du demi-champ vertical. x croit vers la gauche de l'avion : base main gauche, donc droite d'image = a x haut avec signe du repere."""
    o, v = np.array(o, float), np.array(v, float); a = v - o; a /= np.linalg.norm(a); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); return camera(o, a, r, champ_v)
def lance(tri, K, L, H, nom):
    t = ICI + "tmp_%s_%d" % (nom, os.getpid()); open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); np.zeros(len(tri), np.uint8).tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(1).tobytes() + K.astype(np.float32).tobytes())
    place = file_attente.prend("rayon", 2, 300)
    try:
        p = subprocess.run([EXE, "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), "3", "0"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); assert p.returncode == 0, p.stderr + p.stdout; X = np.fromfile(t + ".im", np.float32).reshape(H, L, 4).copy()
    finally:
        file_attente.rend(place)
        for e in (".tri", ".drap", ".cam", ".im"):
            if os.path.exists(t + e): os.remove(t + e)
    return X
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def rend(S, K, L=1600, H=900, fichier=None, soleil=(.55, .75, .35), ciel=(.42, .62, .85), dos=True, faux=False, lisse=40, echelle=1.):
    """dos : une face vue de dos sort en magenta (le jeu ne la dessine pas). faux : une couleur par piece au lieu des textures."""
    tri = np.concatenate([s["V"] for s in S]) * echelle; pc = np.concatenate([np.full(len(s["V"]), k) for k, s in enumerate(S)]); deb = np.cumsum([0] + [len(s["V"]) for s in S]); K = K.copy(); K[:3] *= echelle
    X = lance(tri, K, L, H, "v"); t = X[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; u, v = X[..., 1][ok], X[..., 2][ok]; w = np.c_[1 - u - v, u, v]
    N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20; o = K[:3]; pt = np.einsum("pk,pkc->pc", w, tri[T0]); vv = pt - o; vv /= np.linalg.norm(vv, axis=1, keepdims=True); n = N[T0]; der = (n * vv).sum(1) > 0
    C = np.zeros((len(T0), 3)); p0 = pc[T0]; rng = np.random.default_rng(3); pal = rng.uniform(.15, .95, (len(S), 3))
    for k in np.unique(p0):
        g = p0 == k; s = S[k]
        if faux: C[g] = pal[k]; continue
        f = s["fac"][:3]; C[g] = f
        if s["im"] is not None:
            q = np.einsum("pk,pkc->pc", w[g], s["UV"][T0[g] - deb[k]]); im = s["im"]; hh, ww = im.shape[:2]; c = im[(q[:, 1] % 1 * hh).astype(int) % hh, (q[:, 0] % 1 * ww).astype(int) % ww, :3] / 255.; C[g] = lin(c) * f
    so = np.array(soleil, float); so /= np.linalg.norm(so); nn = np.where(der[:, None], -n, n); e = .34 + .22 * nn[:, 1] + .75 * np.clip(nn @ so, 0, 1) + .12 * np.clip(-(nn * vv).sum(1), 0, 1); C = C * e[:, None]
    if dos: C[der & ~np.array([s["deux"] for s in S])[p0]] = (.8, 0, .5)
    I = np.tile(np.array(ciel, float), (H, L, 1)); I[ok] = C; im = Image.fromarray((np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); Q = np.full((H, L), -1); Q[ok] = p0
    if fichier: im.save(fichier)
    return im, Q, X
def noms(S, Q, seuil=.0005):
    k, c = np.unique(Q, return_counts=True)
    for i, n in sorted(zip(k, c), key=lambda e: -e[1]):
        if n > seuil * Q.size: y, x = np.nonzero(Q == i); print("  %6.2f %%  (%4d,%4d)  %s" % (100 * n / Q.size, np.median(x), np.median(y), "CIEL" if i < 0 else "%s / %s [%s]" % (S[i]["module"], S[i]["noeud"], S[i]["mat"])))
