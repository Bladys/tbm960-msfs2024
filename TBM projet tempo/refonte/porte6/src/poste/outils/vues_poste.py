# -*- coding: utf-8 -*-
"""vues_poste.py avant|neuf <mode> <prefixe> vue [vue...] : rendus HORS JEU du poste, memes points de vue que l'examen, avec les cartes de grain (detail map) que rendu.py ne montre pas.
avant : le projet monte tel quel. neuf : les pieces COCKPIT des zones coque, sieges, volants sont remplacees par src/poste/<zone>/neuf.npz (outils/lit.py sur le .blend) et les cartes par celles de src/poste/<zone>/sortie/texture et src/poste/moquette."""
import sys, os, json, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; PR = T + "cockpit_d/integration/final/projet/"; Q = T + "refonte/porte6/src/poste/"; S0 = T + "refonte/porte6/img/poste/travail/"
QUI, MO, PRE = sys.argv[1:4]; V = sys.argv[4:]; sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
import rendu; rendu.PROJET = PR
from rendu import Scene, regarde
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
SUR = [Q + z for z in ("rendu/", "coque/sortie/texture/", "sieges/sortie/texture/", "volants/sortie/texture/", "moquette/")] if QUI == "neuf" else []
_py = rendu.pyramide
def pyramide(u, livree, q):
    u = os.path.basename(u.replace("\\", "/").split("|")[0]); k = (u, "sur", q)
    if k in rendu._C: return rendu._C[k]
    f = next((d + u for d in SUR if os.path.exists(d + u)), None)
    if not f: return _py(u, livree, q)
    im = Image.open(f).convert("RGBA" if "ALBD" in u else "RGB"); n0 = im.size[0]; q_ = min(q, 2048)
    if n0 > q_: im = im.resize((q_, q_), Image.BOX)
    L = [np.asarray(im)]
    while im.size[0] > 8: im = im.resize((im.size[0] // 2,) * 2, Image.BOX); L.append(np.asarray(im))
    rendu._C[k] = (L, n0); return rendu._C[k]
_pr = rendu.pyr
def pyr(S, u, uv, lod, q):
    a = u.split("|"); y = _pr(S, a[0], uv, lod, q)
    if len(a) < 2 or y is None: return y
    ech = float(a[2]); d = _pr(S, a[1], uv * ech, lod - np.log2(ech), 2048)
    if d is None: return y
    if "NORM" in a[1]: f = float(a[3]); n, m = y * 2 - 1, d * 2 - 1; y = y.copy(); y[:, :2] = np.clip((n[:, :2] + m[:, :2] * f) * .5 + .5, 0, 1); return y
    y = y.copy(); y[:, :3] = np.clip(y[:, :3] * d[:, :3] * 255 / 128 if "ALBD" in a[1] else y[:, :3] * [1, 1, 1] * np.stack([d[:, 0] * 255 / 128, 1 + 0 * d[:, 0], 1 + 0 * d[:, 0]], 1) + np.stack([0 * d[:, 1], d[:, 1] - 128 / 255, 0 * d[:, 1]], 1), 0, 1); return y
rendu.pyramide, rendu.pyr = pyramide, pyr
G = json.load(open(PR + "model/TBM960_COCKPIT_LOD0.gltf")); GR = {}
def nomtex(t): x = G["textures"][t["index"]]; s = x.get("source"); s = next(iter(x["extensions"].values()))["source"] if s is None else s; return os.path.basename(G["images"][s]["uri"])
for m in G["materials"]:
    e = m.get("extensions", {}).get("ASOBO_material_detail_map")
    if e: GR[m["name"]] = dict(ech=e["UVScale"], f=e["detailNormalTexture"].get("scale", 1), norm=nomtex(e["detailNormalTexture"]), comp=nomtex(e["detailMetalRoughAOTexture"]) if "detailMetalRoughAOTexture" in e else None, alb=nomtex(e["detailColorTexture"]) if "detailColorTexture" in e else None)
COTES = json.load(open((Q + "moquette/details.json") if QUI == "neuf" else T + "refonte/commun/details/details.json"))
if QUI == "neuf": GR["CKP_COQUE__MOQUETTE"].update(ech=GR["CKP_COQUE__MOQUETTE"]["ech"] * 96 / COTES["MOQUETTE"]["cote_mm"], norm="TBM960_DETAIL_MOQUETTE_NORM.png", comp="TBM960_DETAIL_MOQUETTE_COMP.png", alb="TBM960_DETAIL_MOQUETTE_ALBD.png")
ZN = {z: Q + z + "/neuf.npz" for z in ("coque", "sieges", "volants") if QUI == "neuf" and os.path.exists(Q + z + "/neuf.npz")}
REMPL = tuple("CKP_" + z.upper() for z in ZN)
def base(m): return m.split("__")[0]
class ScenePoste(Scene):
    def __init__(s, modules):
        noms = set()
        for z, f in ZN.items(): noms |= {o["nom"] for o in json.loads(str(np.load(f)["info"]))}
        s_ = super(); s_.__init__(modules, {}, livree=None, niveau=0, dossier=PR + "model", q=4096 if MO != "jeu" else 2048, garde=lambda m, n, nm: not (m == "COCKPIT" and base(nm) in REMPL and not n.startswith("SOL_")))
        P, N, U, M, C = [s.P], [s.N], [s.U], [s.M], [s.C]; k0 = len(s.P)
        for z, f in ZN.items():
            d = np.load(f); I = json.loads(str(d["info"]))
            for i, o in enumerate(I):
                if o["type"] != "MESH" or o["nom"].startswith("COQ_ARRIERE_PROV"): continue
                co, vi, uv, no, ls, lt, mi = (d["%d_%s" % (i, x)] for x in ("co", "vi", "uv", "no", "ls", "lt", "mi"))
                j = np.concatenate([np.stack([ls[lt > q + 2], ls[lt > q + 2] + q + 1, ls[lt > q + 2] + q + 2], 1) for q in range(lt.max() - 2)]); pm = np.concatenate([mi[lt > q + 2] for q in range(lt.max() - 2)])
                X = co[:, [0, 2, 1]] * [1, 1, -1]; Y = no[:, [0, 2, 1]] * [1, 1, -1]; uv = uv * [1, -1] + [0, 1]; na = o["mats"]
                for a in range(len(na)):
                    b = base(na[a]); e = pm == a
                    if b != "CKP_" + z.upper() or not e.any(): continue
                    t = j[e]; s.pieces.append(dict(module="COCKPIT", noeud=o["nom"], mat=na[a], alb=b + "_ALBD.png", comp=b + "_COMP.png", norm=b + "_NORM.png", fac=np.ones(4), me=1, ru=1, deux=False, masque=False, cat=0, deb=k0, n=len(t), prim=(i, a))); k0 += len(t)
                    P.append(X[vi[t]]); N.append(Y[t]); U.append(uv[t]); M.append(np.full(len(t), len(s.pieces) - 1)); C.append(np.zeros(len(t), np.uint8))
        s.P, s.N, s.U, s.M, s.C = map(np.concatenate, (P, N, U, M, C)); s.N = s.N / (np.linalg.norm(s.N, axis=2, keepdims=True) + 1e-20); e1, e2 = s.P[:, 1] - s.P[:, 0], s.P[:, 2] - s.P[:, 0]; g = np.cross(e1, e2); l = np.linalg.norm(g, axis=1); s.A = l / 2; s.G = g / (l[:, None] + 1e-20)
        d1, d2 = s.U[:, 1] - s.U[:, 0], s.U[:, 2] - s.U[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; s.det = det; r = 1 / np.where(np.abs(det) < 1e-14, 1e-14, det); s.TA = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) * r[:, None]; s.TB = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) * r[:, None]; s.dens = np.sqrt(np.abs(det) / 2 / np.maximum(s.A, 1e-14))
        for p in s.pieces:
            g = GR.get(p["mat"])
            if not g or p["module"] != "COCKPIT": continue
            for c, h in (("alb", "alb"), ("comp", "comp"), ("norm", "norm")):
                if g[h] and p[c]: p[c] = "%s|%s|%s|%s" % (p[c], g[h] if g[h].endswith(".png") else g[h] + ".png", g["ech"], g["f"])
W = {"p02": ((.30, .60, -3.55), (.02, -.05, -3.0), .6), "p08": ((.0, .55, -3.05), (.0, .02, -3.75), .7), "p15": ((.0, .50, -3.55), (.0, -.40, -3.12), .55), "k1": ((.20, .20, -3.25), (.55, -.20, -2.75), .55), "m1": ((.12, .60, -3.60), (.48, .70, -3.92), .24),
     "s1": ((-.02, .02, -3.12), (.32, -.27, -3.48), .45), "pied": ((.32, .46, -3.42), (.32, -.12, -2.72), .42), "sol": ((.12, .10, -3.10), (.05, -.40, -3.02), .5), "har": ((.12, .42, -3.28), (.33, .10, -3.72), .32), "ep": ((.16, .50, -3.35), (.33, .38, -3.80), .2), "bs": ((.02, -.05, -3.05), (.34, -.30, -3.52), .30), "fond": ((.32, .10, -3.10), (.32, -.05, -2.45), .5), "raccord": ((.0, .25, -3.75), (.0, -.40, -4.0), .5), "bou": ((.02, .30, -3.30), (-.24, .02, -3.52), .28), "masq": ((.30, .50, -3.98), (.50, .72, -3.93), .30), "masq2": ((.20, .52, -3.90), (.52, .73, -3.94), .22), "ped": ((.31, .15, -3.05), (.31, -.18, -2.72), .3)}
if __name__ == "__main__":
    S = ScenePoste(["FUSELAGE", "PORTES", "CABINE", "COCKPIT"]); print("pieces", len(S.pieces), "triangles", len(S.P), flush=True)
    for v in V: o, t, c = W[v]; rendu.rend(S, regarde(o, t, c), 1200, 680, S0 + "%s_%s.jpg" % (PRE, v), soleil=(.5, .8, -.2), mode=MO, ombres=False); print(v, flush=True)
