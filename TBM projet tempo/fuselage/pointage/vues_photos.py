"""Decoupe les photos calees en vues redressees (sans distorsion) et ecrit src/photos_fus.json pour voir_fus.py. venv : python -B vues_photos.py"""
import sys, os, json, numpy as np
sys.path[:0] = [".", "../src"]
from PIL import Image
from scipy.ndimage import map_coordinates
from calque import CAM, TAILLE, Rot, proj
V = dict(  # nom : photo, centre H, largeur en pouces, etat des ouvrants sur la photo
 hf_av=("fhahf554", (26, 0, -100), 78, ""), hf_pilote=("fhahf554", (25, 9, -130), 50, ""), hf_hublots=("fhahf554", (26, 12, -172), 66, ""), hf_cabine=("fhahf554", (24, 8, -216), 72, ""), hf_arriere=("fhahf554", (16, 12, -290), 96, ""), hf_queue=("fhahf554", (0, 62, -345), 130, ""),
 kt_av=("n330kt", (26, 0, -95), 74, ""), kt_pilote=("n330kt", (25, 8, -130), 60, ""), kt_hublots=("n330kt", (26, 10, -175), 76, ""), kt_cabine=("n330kt", (24, 8, -217), 76, ""), kt_karman=("n330kt", (26, -13, -150), 90, ""), kt_queue=("n330kt", (0, 60, -345), 140, ""),
 pg_av=("n961pg", (-26, 0, -95), 74, ""), pg_vitre=("n961pg", (-25, 10, -130), 60, ""), pg_hublots=("n961pg", (-25, 12, -195), 100, ""), pg_karman=("n961pg", (-26, -13, -165), 120, ""), pg_arriere=("n961pg", (-16, 8, -290), 100, ""), pg_queue=("n961pg", (0, 60, -345), 140, ""),
 oe_toit=("oeemh", (0, 25, -190), 260, ""), us_avant=("usine", (24, 5, -130), 130, ""), us_arriere=("usine", (20, 8, -250), 170, ""),
 ho_pilote=("fhahf651", (32, 8, -122), 66, "pilote:.66"), ho_cabine=("fhahf651", (26, 14, -217), 100, "cabine:1"), ho_escalier=("fhahf651", (36, -27, -210), 44, "cabine:1"), ho_soute=("fhahf651", (26, -2, -92), 60, "pilote:.66"),
 dh_pilote=("n960dh", (30, 0, -124), 86, "pilote:1"), dh_cabine=("n960dh", (26, 12, -217), 104, "cabine:1"), dh_escalier=("n960dh", (36, -27, -210), 44, "cabine:1"), dh_queue=("n960dh", (0, 62, -345), 130, ""))
os.makedirs("../vues_fus", exist_ok=True); J = dict(cameras={}, vues={}); IM = {}
for ph in sorted({v[0] for v in V.values()}):
    q = CAM[ph]; J["cameras"][ph] = dict(f=float(np.exp(q[0]) * 1000), R=Rot.from_rotvec(q[1:4]).as_matrix().tolist(), pos=[float(x) for x in q[4:7]], k1=float(q[7]), w=int(TAILLE[ph][0]), h=int(TAILLE[ph][1]))
for n, (ph, c, l, e) in V.items():
    C = J["cameras"][ph]; R = np.array(C["R"]); Xc = R @ (np.array(c, float) - C["pos"]); f = C["f"]; cx, cy = C["w"] / 2, C["h"] / 2; u0, v0 = cx + f * Xc[0] / Xc[2], cy + f * Xc[1] / Xc[2]; w = l * f / Xc[2]; h = w * .78; x0, y0 = u0 - w / 2, v0 - h / 2
    W = 1200; H = int(W * h / w); X, Y = np.meshgrid((np.arange(W) + .5) * w / W + x0, (np.arange(H) + .5) * h / H + y0); ux, uy = (X - cx) / f, (Y - cy) / f; r2 = ux ** 2 + uy ** 2; k = 1 + C["k1"] * r2; px, py = cx + f * ux * k - .5, cy + f * uy * k - .5
    if ph not in IM: IM[ph] = np.asarray(Image.open("photos/%s.jpg" % ph).convert("RGB")).astype(np.float32); s = IM[ph].shape; IM[ph + "_e"] = (s[1] / C["w"], s[0] / C["h"])
    ex, ey = IM[ph + "_e"]; a = np.stack([map_coordinates(IM[ph][..., i], [py * ey, px * ex], order=1, cval=128) for i in range(3)], -1); hors = float(((px < 0) | (py < 0) | (px > C["w"]) | (py > C["h"])).mean())
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save("../vues_fus/%s.jpg" % n, quality=92); J["vues"][n] = dict(photo=ph, x0=float(x0), y0=float(y0), w=float(w), h=float(h), centre=list(c), large=l, etat=e); print("%-12s %-9s %5.0f px pour %3.0f po  hors cadre %.0f %%" % (n, ph, w, l, 100 * hors))
json.dump(J, open("../src/photos_fus.json", "w", encoding="utf8"), indent=1)
