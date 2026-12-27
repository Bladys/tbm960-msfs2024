# Controle du cadrage de cameras.cfg : dessine ce que chaque camera voit, avec les vrais modeles glTF.
# Outil de verification, a ne pas mettre dans le paquet.
#
#   python rendu_cameras.py <cameras.cfg> <dossier model> <dossier images> [--ref oeil|datum] [--fov v|h] [--lod 1] [numeros...]
#
# Reperes : avion X droite, Y haut, Z avant, en metres depuis le datum ; axe de l'helice a Y = 0.
# Le glTF a X vers la gauche de l'avion, d'ou le changement de signe.
import json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
OFFSET_Z = -1.10          # attach_offset des trois modules
SOL_Y = -(1.1555 + 0.207)  # sol : garde au sol minimale de l'helice, manuel 1.2


def q2m(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Modele:
    def __init__(self, dossier, nom):
        self.g = json.load(open(os.path.join(dossier, nom + ".gltf"), encoding="utf-8"))
        self.b = open(os.path.join(dossier, self.g["buffers"][0]["uri"]), "rb").read()
        self.trs = []
        for n in self.g["nodes"]:
            self.trs.append([np.array(n.get("translation", [0, 0, 0]), float), np.array(n.get("rotation", [0, 0, 0, 1]), float),
                             np.array(n.get("scale", [1, 1, 1]), float)])
        self.parent = {c: i for i, n in enumerate(self.g["nodes"]) for c in n.get("children", [])}

    def acc(self, i):
        a = self.g["accessors"][i]
        v = self.g["bufferViews"][a["bufferView"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        n, dt = NC[a["type"]], np.dtype(CT[a["componentType"]])
        pas = v.get("byteStride", 0) or dt.itemsize * n
        brut = np.frombuffer(self.b, np.uint8, (a["count"] - 1) * pas + dt.itemsize * n, o)
        idx = np.arange(a["count"])[:, None] * pas + np.arange(dt.itemsize * n)[None]
        t = brut[idx].copy().view(dt).reshape(a["count"], n)
        if a.get("normalized"):
            t = t.astype(float) / np.iinfo(dt).max
        return t

    def fin_animation(self, nom, fraction=1.0):
        for a in self.g.get("animations", []):
            if a["name"] != nom:
                continue
            for c in a["channels"]:
                s = a["samplers"][c["sampler"]]
                t, v = self.acc(s["input"])[:, 0], self.acc(s["output"]).astype(float)
                k = int(np.argmin(abs(t - (t[0] + fraction * (t[-1] - t[0])))))
                self.trs[c["target"]["node"]][{"translation": 0, "rotation": 1, "scale": 2}[c["target"]["path"]]] = v[k]

    def monde(self, i):
        t, r, s = self.trs[i]
        m = np.eye(4)
        m[:3, :3] = q2m(r) @ np.diag(s)
        m[:3, 3] = t
        return self.monde(self.parent[i]) @ m if i in self.parent else m

    def triangles(self, exclure=()):
        """Liste (sommets n x 3 x 3 en repere avion, normale glTF, nom du noeud, materiau)."""
        for i, n in enumerate(self.g["nodes"]):
            if "mesh" not in n:
                continue
            j, chaine = i, []
            while True:
                chaine.append(self.g["nodes"][j]["name"])
                if j not in self.parent:
                    break
                j = self.parent[j]
            if any(e in chaine for e in exclure):
                continue
            m = self.monde(i)
            for p in self.g["meshes"][n["mesh"]]["primitives"]:
                v = self.acc(p["attributes"]["POSITION"]).astype(float)
                h = np.c_[v, np.ones(len(v))]
                if "skin" in n:
                    # Convention de l'exporteur Asobo (source\verifier_export.py du projet) : les sommets d'un maillage a
                    # squelette sont dans le repere de leur noeud, et non dans celui du monde comme le veut la norme glTF.
                    h = h @ m.T
                    sk = self.g["skins"][n["skin"]]
                    ibm = self.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
                    mats = np.stack([self.monde(q) @ b for q, b in zip(sk["joints"], ibm)])
                    jo, we = self.acc(p["attributes"]["JOINTS_0"]).astype(int), self.acc(p["attributes"]["WEIGHTS_0"]).astype(float)
                    we /= we.sum(1, keepdims=True)
                    w = np.einsum("nk,nkij,nj->ni", we, mats[jo], h)[:, :3]
                else:
                    w = (h @ m.T)[:, :3]
                w = w * np.array([-1, 1, 1]) + np.array([0, 0, OFFSET_Z])
                idx = self.acc(p["indices"])[:, 0].astype(int)
                extra = p.get("extras", {}).get("ASOBO_primitive", {})
                if extra:
                    deb, nb, base = extra.get("StartIndex", 0), extra.get("PrimitiveCount", len(idx) // 3) * 3, extra.get("BaseVertexIndex", 0)
                    idx = idx[deb:deb + nb] + base
                yield w[idx.reshape(-1, 3)], n["name"], self.g["materials"][p["material"]]["name"]


COULEURS = {"TBM960_CAPOT": (232, 234, 238), "TBM960_CAPOT_INT": (150, 158, 120), "TBM960_CONE": (60, 62, 68), "TBM960_HELICE": (74, 74, 78),
            "TBM960_CONE_OMBRE": (60, 62, 68), "TBM960_HELICE_ROTATION": (74, 74, 78), "TBM960_MOTEUR": (176, 168, 150),
            "TBM960_ALENTOUR": (196, 140, 92), "TBM960_TAMIS": (120, 120, 120)}


def scene(dossier, lod, portes=(), moteur=False):
    tris, cols = [], []
    cap = Modele(dossier, f"TBM960_CAPOT_LOD{lod}")
    for p in portes:
        cap.fin_animation("CAPOT_PORTE_" + p)
    hel = Modele(dossier, f"TBM960_HELICE_LOD{lod}")
    mot = Modele(dossier, f"TBM960_MOTEUR_LOD{min(4, lod + 1)}")
    for mod, exc in ((cap, ()), (hel, ("PROP_ROTATION",)), (mot, () if moteur or portes else ("COMPARTIMENT_MOTEUR",))):
        for t, noeud, mat in mod.triangles(exc):
            tris.append(t)
            cols.append(np.tile(COULEURS.get(mat, (180, 180, 180)), (len(t), 1)))
    return np.concatenate(tris), np.concatenate(cols).astype(float)


def axes(p, h):
    p, h = math.radians(p), math.radians(h)
    f = np.array([math.sin(h) * math.cos(p), -math.sin(p), math.cos(h) * math.cos(p)])
    d = np.array([math.cos(h), 0, -math.sin(h)])
    u = np.array([math.sin(h) * math.sin(p), math.cos(p), math.cos(h) * math.sin(p)])
    return f, d, u


def dessiner(tris, cols, pos, pitch, cap, fov_v, L=960, H=540):
    f, d, u = axes(pitch, cap)
    # sol quadrille
    yy, xx = np.mgrid[0:H, 0:L]
    k = math.tan(math.radians(fov_v) / 2)
    vx, vy = (xx + 0.5 - L / 2) / (H / 2) * k, (H / 2 - yy - 0.5) / (H / 2) * k
    ray = f[None, None] + vx[..., None] * d + vy[..., None] * u
    img = np.empty((H, L, 3))
    img[:] = (150, 180, 214)
    bas = ray[..., 1] < -1e-6
    t = np.where(bas, (SOL_Y - pos[1]) / np.where(bas, ray[..., 1], -1), np.inf)
    gx, gz = pos[0] + t * ray[..., 0], pos[2] + t * ray[..., 2]
    ok = bas & (t < 60)
    damier = ((np.floor(np.where(ok, gx, 0)) + np.floor(np.where(ok, gz, 0))) % 2).astype(int)
    img[bas] = (128, 132, 124)
    img[ok] = np.where(damier[ok][:, None] == 0, (118, 122, 116), (134, 138, 132))
    zb = np.where(ok, 1 / t, 0.0)
    # triangles : elimination des faces arriere (orientation glTF, miroir en X)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n = -n  # le miroir inverse le sens
    lg = np.linalg.norm(n, axis=1)
    face = ((tris[:, 0] - pos) * n).sum(1) < 0
    q = tris - pos
    cz = q @ f
    # Un triangle qui touche le plan proche n'est pas decoupe : il est signale puis ignore.
    ok = face & (lg > 1e-12) & (cz.min(1) > 0.05)
    coupes = int((face & (cz.min(1) <= 0.05) & (cz.max(1) > 0.05)).sum())
    q, cz, n, c = q[ok], cz[ok], n[ok] / lg[ok][:, None], cols[ok]
    sx = (q @ d) / cz / k * (H / 2) + L / 2
    sy = H / 2 - (q @ u) / cz / k * (H / 2)
    lum = np.array([-0.35, 0.8, 0.5])
    lum = lum / np.linalg.norm(lum)
    inten = 0.42 + 0.45 * np.clip(n @ lum, 0, 1) + 0.18 * np.clip(-(n @ f), 0, 1)
    c = np.clip(c * inten[:, None], 0, 255)
    x0 = np.clip(np.floor(sx.min(1)), 0, L).astype(int); x1 = np.clip(np.ceil(sx.max(1)) + 1, 0, L).astype(int)
    y0 = np.clip(np.floor(sy.min(1)), 0, H).astype(int); y1 = np.clip(np.ceil(sy.max(1)) + 1, 0, H).astype(int)
    vis = (x1 > x0) & (y1 > y0)
    iz = 1 / cz
    aire = (sx[:, 1] - sx[:, 0]) * (sy[:, 2] - sy[:, 0]) - (sx[:, 2] - sx[:, 0]) * (sy[:, 1] - sy[:, 0])
    vis &= abs(aire) > 1e-9
    peint = np.zeros((H, L), bool)
    for i in np.flatnonzero(vis):
        X = np.arange(x0[i], x1[i]) + 0.5
        Y = np.arange(y0[i], y1[i])[:, None] + 0.5
        ax, bx, cx = sx[i]; ay, by, cy = sy[i]
        w1 = ((X - ax) * (cy - ay) - (cx - ax) * (Y - ay)) / aire[i]
        w2 = ((bx - ax) * (Y - ay) - (X - ax) * (by - ay)) / aire[i]
        w0 = 1 - w1 - w2
        z = w0 * iz[i, 0] + w1 * iz[i, 1] + w2 * iz[i, 2]
        s = (slice(y0[i], y1[i]), slice(x0[i], x1[i]))
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (z > zb[s])
        if m.any():
            zb[s][m] = z[m]
            img[s][m] = c[i]
            peint[s][m] = True
    dmin = float(np.linalg.norm(tris.reshape(-1, 3) - pos, axis=1).min())
    return Image.fromarray(img.astype(np.uint8)), peint, dmin, coupes


def lire_cfg(chemin):
    sec, res = None, {}
    for l in open(chemin, encoding="ascii"):
        l = l.split(";")[0].strip()
        m = re.fullmatch(r"\[(.+)\]", l)
        if m:
            sec = m.group(1).upper()
            res[sec] = {}
        elif "=" in l and sec:
            k, v = l.split("=", 1)
            res[sec][k.strip().lower()] = v.strip().strip('"')
    return res


def triplet(s):
    return np.array([float(x) for x in s.split(",")])


def fov_vertical(zoom, mode, L=960, H=540):
    a = math.degrees(math.atan(zoom * 3.3125))
    if mode == "v":
        return a
    return math.degrees(2 * math.atan(math.tan(math.radians(a) / 2) * H / L))


if __name__ == "__main__":
    args = sys.argv[1:]
    opt = {"--ref": "oeil", "--fov": "v", "--lod": "1"}
    for o in list(opt):
        if o in args:
            i = args.index(o)
            opt[o] = args[i + 1]
            del args[i:i + 2]
    cfg, dossier, sortie = args[:3]
    voulus = set(map(int, args[3:]))
    os.makedirs(sortie, exist_ok=True)
    c = lire_cfg(cfg)
    e = triplet(c["VIEWS"]["eyepoint"]) * 0.3048          # longitudinal, lateral, vertical
    oeil = np.array([e[1], e[2], e[0]])
    print("oeil (m, avion X droite, Y haut, Z avant) :", oeil.round(3))
    fermee = scene(dossier, int(opt["--lod"]))
    ouverte = scene(dossier, int(opt["--lod"]), portes=("G",))
    for s, d in c.items():
        m = re.fullmatch(r"CAMERADEFINITION\.(\d+)", s)
        if not m or (voulus and int(m.group(1)) not in voulus):
            continue
        n = int(m.group(1))
        org = d.get("origin", "Virtual Cockpit").lower()
        base = oeil if (org == "virtual cockpit" and opt["--ref"] == "oeil") else np.zeros(3)
        pos = base + triplet(d["initialxyz"])
        pbh = triplet(d["initialpbh"])
        fv = fov_vertical(float(d.get("initialzoom", 1)), opt["--fov"])
        geo = ouverte if "PORTE" in d["title"].upper() or "MOTEUR" in d["title"].upper() else fermee
        im, peint, dmin, coupes = dessiner(*geo, pos, pbh[0], pbh[2], fv)
        yy, xx = np.nonzero(peint)
        cadre = "rien" if not len(xx) else f"x {xx.min()}-{xx.max()} y {yy.min()}-{yy.max()} soit {100 * peint.mean():.0f} % de l'image"
        print(f"{n:2d} {d['title']:<24} pos {pos.round(2)} tangage {pbh[0]:.1f} cap {pbh[2]:.1f} champ v {fv:.1f} | objet le plus proche {dmin:.2f} m | "
              f"hauteur sol {pos[1] - SOL_Y:.2f} m | {cadre} | triangles coupes {coupes}")
        ImageDraw.Draw(im).text((8, 8), f"{n} {d['title']}", fill=(20, 20, 20))
        im.save(os.path.join(sortie, f"cam_{n:02d}.png"))
