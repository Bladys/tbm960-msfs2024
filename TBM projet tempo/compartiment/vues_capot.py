"""Decoupe les photos calees en vues redressees (sans distorsion) et ecrit src/photos_fus.json pour voir_fus.py. venv : python -B vues_photos.py"""
import sys, os, json, numpy as np
sys.path[:0] = [".", "../src"]
from PIL import Image
from scipy.ndimage import map_coordinates
from calque import CAM, TAILLE, Rot, proj
V = dict(hf_capot=("fhahf554", (24, -5, -37), 82, ""), pg_capot=("n961pg", (-24, -5, -42), 82, ""), kt_capot=("n330kt", (24, -5, -40), 82, ""), dh_capot=("n960dh", (24, -5, -42), 82, ""))
os.makedirs("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/compartiment/vues_fus", exist_ok=True); J = dict(cameras={}, vues={}); IM = {}
for ph in sorted({v[0] for v in V.values()}):
    q = CAM[ph]; J["cameras"][ph] = dict(f=float(np.exp(q[0]) * 1000), R=Rot.from_rotvec(q[1:4]).as_matrix().tolist(), pos=[float(x) for x in q[4:7]], k1=float(q[7]), w=int(TAILLE[ph][0]), h=int(TAILLE[ph][1]))
for n, (ph, c, l, e) in V.items():
    C = J["cameras"][ph]; R = np.array(C["R"]); Xc = R @ (np.array(c, float) - C["pos"]); f = C["f"]; cx, cy = C["w"] / 2, C["h"] / 2; u0, v0 = cx + f * Xc[0] / Xc[2], cy + f * Xc[1] / Xc[2]; w = l * f / Xc[2]; h = w * .78; x0, y0 = u0 - w / 2, v0 - h / 2
    W = 1200; H = int(W * h / w); X, Y = np.meshgrid((np.arange(W) + .5) * w / W + x0, (np.arange(H) + .5) * h / H + y0); ux, uy = (X - cx) / f, (Y - cy) / f; r2 = ux ** 2 + uy ** 2; k = 1 + C["k1"] * r2; px, py = cx + f * ux * k - .5, cy + f * uy * k - .5
    if ph not in IM: IM[ph] = np.asarray(Image.open("photos/%s.jpg" % ph).convert("RGB")).astype(np.float32); s = IM[ph].shape; IM[ph + "_e"] = (s[1] / C["w"], s[0] / C["h"])
    ex, ey = IM[ph + "_e"]; a = np.stack([map_coordinates(IM[ph][..., i], [py * ey, px * ex], order=1, cval=128) for i in range(3)], -1); hors = float(((px < 0) | (py < 0) | (px > C["w"]) | (py > C["h"])).mean())
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/compartiment/vues_fus/%s.jpg" % n, quality=92); J["vues"][n] = dict(photo=ph, x0=float(x0), y0=float(y0), w=float(w), h=float(h), centre=list(c), large=l, etat=e); print("%-12s %-9s %5.0f px pour %3.0f po  hors cadre %.0f %%" % (n, ph, w, l, 100 * hors))
json.dump(J, open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/compartiment/photos_capot.json", "w", encoding="utf8"), indent=1)
