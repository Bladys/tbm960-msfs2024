# -*- coding: utf-8 -*-
"""Carte des tubes : numero de chaque tube pose sur la vue du compartiment, cote gauche et cote droit. Vert : garder. Orange : raccorder ou refaire. Rouge : supprimer."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import pickle
from PIL import ImageFont
RACC = {162, 163, 184, 187, 190, 193, 194, 195, 196, 211, 212, 82, 94, 39, 95, 37, 210, 97, 201, 199, 200, 145, 147, 152, 138, 139, 179, 104, 105, 220, 221, 169, 170, 173, 176}
SUPP = set(range(1, 8)) | set(range(10, 20)) | set(range(24, 32)) | {78, 86, 102, 103, 106, 155, 156, 157, 158, 171, 172, 174, 175, 177, 178}
Z = pickle.load(open(TR + "rattache.pkl", "rb"))["r"]
def carte(c, vues_, sortie):
    S = charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE"], pose_porte(3.33, 3.33)); vu = {}; tid = []
    for s in S:
        if s["module"] != "MOTEUR": tid.append(np.full(len(s["V"]), -1)); continue
        j = vu.get(s["noeud"], 0); vu[s["noeud"]] = j + 1; r = Z[s["noeud"]][j]["tid"]; assert len(r) == len(s["V"]), s["noeud"]; tid.append(r)
    tid = np.concatenate(tid); tri = np.concatenate([s["V"] for s in S]); deja = {}
    for k, (az, el, d, v, champ) in enumerate(vues_):
        x, e = np.radians(az), np.radians(el); o = v + np.array([c * np.cos(x) * np.cos(e), np.sin(e), np.sin(x) * np.cos(e)]) * d * IN; K = regarde(o, v, champ); L, H = 1700, 1120; im = rend_pbr(S, K, L, H); im = Image.blend(im, Image.new("RGB", im.size, (128, 128, 128)), .25); X = scene.lance(tri, K, L, H, "c"); t = X[..., 0].astype(int); T_ = np.where(t >= 0, tid[np.maximum(t, 0)], -1); f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 17); dr = ImageDraw.Draw(im); pris = []
        for n in sorted(np.unique(T_[T_ >= 0]), key=lambda n: -(T_ == n).sum()):
            i, j = np.nonzero(T_ == n)
            if len(i) < 140: continue
            coul = (225, 30, 30) if n in SUPP else (240, 130, 0) if n in RACC else (20, 130, 40); w, h = 12 + 9 * len(str(n)), 20; best = None
            for q in np.random.default_rng(int(n)).choice(len(i), min(len(i), 300), replace=False):
                b = (j[q] - w / 2, i[q] - h / 2); p = sum(max(0, w - abs(b[0] - a[0])) * max(0, h - abs(b[1] - a[1])) for a in pris); z = p * 20 + np.hypot(i[q] - np.median(i), j[q] - np.median(j)) * .3
                if best is None or z < best[0]: best = (z, b)
            b = best[1]; pris.append(b); dr.rounded_rectangle((b[0], b[1], b[0] + w, b[1] + h), 5, fill=coul, outline=(255, 255, 255)); dr.text((b[0] + 6, b[1] - 2), str(n), fill=(255, 255, 255), font=f)
        im.save(TR + sortie % k); print(sortie % k, len(pris), "tubes reperes", flush=True)
if __name__ == "__main__":
    carte(1, [(0, 12, 40, V(9, 1.5, 51), .50), (0, 52, 40, V(9, 0, 53), .50)], "carte_g%d.png")
    carte(-1, [(0, 12, 40, V(-9, 1.5, 51), .50), (0, 52, 40, V(-9, 0, 53), .50)], "carte_d%d.png")
