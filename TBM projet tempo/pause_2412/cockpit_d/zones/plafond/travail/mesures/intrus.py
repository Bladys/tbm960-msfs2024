"""Garniture de `coque` vue a l'interieur de mes creux : pixels verts dans le contour du trou (rien ne doit y passer)."""
import runpy, sys, numpy as np, math, json
from PIL import Image, ImageDraw
sys.argv = ["jp"]; Q = runpy.run_path("../travail/mesures/jour_pieces.py", run_name="q"); J, CL0, TR0 = Q["J"], Q["CL0"], Q["TR0"]; z = J["z"]
n1 = sum(2 * len(np.asarray(z[f[:-4] + "_b_q"], int)) for f in z.files if f.endswith("_b_v") and len(np.asarray(z[f[:-4] + "_b_q"], int)))
CL0[:n1] = (0, 255, 0); CL0[n1:] = np.clip(CL0[n1:], 0, 255) * (1, 0, 1); O = json.load(open("../sortie/ouvertures.json", encoding="utf-8"))["trous"]; W = H = 420; OUT = J["OUT"]; pl = []
for cle, q in O.items():
    c = np.array(q["contour"], float); m = c.mean(0); u_, s_, vt = np.linalg.svd(c - m); n = vt[2] * (-1 if vt[2][1] > 0 else 1); t = float(np.linalg.norm(c.max(0) - c.min(0)))
    for ou, o in (("pilote", np.array([11.4, 25.2, -135.0])), ("copilote", np.array([-11.4, 25.2, -135.0])), ("dessous", m + n * 12), ("arriere", m + n * 9 + np.array([0, 0, -7.0])), ("avant", m + n * 9 + np.array([0, 0, 7.0]))):
        d = o - m; L = np.linalg.norm(d); o2 = m + d / L * min(L, max(6.0, 2.2 * t)); champ = 2 * math.degrees(math.atan(.62 * t / np.linalg.norm(o2 - m))); k, I = Q["rendu"](o2, m, champ)
        f = (m - o2) / np.linalg.norm(m - o2); de = np.cross(f, np.array([0, 0, 1.0]) if abs(f[2]) < .9 else np.array([1.0, 0, 0])); de /= np.linalg.norm(de); up = np.cross(de, f); kk = W / 2 / math.tan(math.radians(champ / 2)); P = c - o2; X, Y, Z = P @ de, P @ up, P @ f; XY = [(float(W / 2 + kk * a / g), float(H / 2 - kk * b / g)) for a, b, g in zip(X, Y, Z)]
        M = Image.new("L", (W, H)); ImageDraw.Draw(M).polygon(XY, fill=255); M = np.array(M) > 0; v = M & (I[:, :, 1] > 90) & (I[:, :, 0] < 60) & (I[:, :, 2] < 60); mm = t * 25.4 * 1.24 / W; print("%-10s %-9s garniture dans le creux : %5d px sur %6d (%.2f mm2)" % (cle, ou, v.sum(), M.sum(), v.sum() * mm * mm))
        if v.sum() > 6: Image.fromarray(I).save(OUT + "in_%s_%s.png" % (cle, ou))
