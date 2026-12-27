"""pitot_cal.py U sortie.jpg dx,da ... : silhouettes du pitot du modele, deplace de (dx, da) pouces, sur RIAT (ailes gauche et droite), D-FBNV et N850BN"""
import sys, runpy, numpy as np
U = sys.argv[1]; sys.path.insert(0, U); O = runpy.run_path(U + "/ortho.py"); CAM, od, IM = O["CAM"], O["od"], O["IM"]
from phot import G
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation as Rt
Image.MAX_IMAGE_PIXELS = None
Z = np.load(U + "/eq_debut.npz", allow_pickle=True); OBJ = {k: (Z["EQ_PITOT_%s|v" % k], Z["EQ_PITOT_%s|t" % k]) for k in ("EMBASE", "MAT", "TUBE") if "EQ_PITOT_%s|v" % k in Z}
if not OBJ: print([k for k in Z if "PITOT" in k]); sys.exit()
OBJ = {k: ((v * [1, 1, 1] if v[:, 0].mean() > 0 else v * [-1, 1, 1]), t) for k, (v, t) in OBJ.items()}
yb = lambda P: np.asarray(G.y_bas(P[:, 0], P[:, 2])).ravel()
N850 = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n850bn_left_wing_under.jpg"; c850 = np.load(U + "/../bord_attaque/cale850.npy")
def proj(n):
    if n == "n850":
        im = Image.open(N850).convert("RGB"); K = im.width / 1938; cx, cy = (1882 - 1484) * K, (1270 - 26) * K; p = c850; R = Rt.from_rotvec(p[:3]).as_matrix()
        def f(P): q = (P - p[3:6]) @ R.T; return np.stack([cx + p[6] * q[:, 0] / q[:, 2], cy + p[6] * q[:, 1] / q[:, 2]], 1)
        return im, f
    src, p, rot, z0, fl, sg = CAM[n]; im = Image.open(src).convert("RGB")
    def f(P): Y = P[:, 0] * .0254; arm = (43.25 - P[:, 2]) * .0254; z = od.zinf(arm, Y, z0, fl) + (P[:, 1] - yb(P)) * .0254; return od.proj(p, np.c_[arm, sg * Y, z], rot, im.width, im.height)
    return im, f
BIAIS = dict(riat_g=(-.11, -.05), riat_d=(-3.2, -1.3), fbnv_d=(0, 0), n850=(0, 0))      # ecart de la camera mesure sur la plaque voisine (149,9 ; -153,1) : (vu - modele)
COUL = dict(EMBASE=(255, 60, 60), MAT=(60, 255, 60), TUBE=(80, 160, 255)); f13 = ImageFont.truetype("arial.ttf", 15)
def planche(L, sortie, demi=5.0, zo=9, noms=("riat_g", "riat_d", "fbnv_d", "n850")):
    R = []
    for n in noms:
        im, f = proj(n); bx, ba = BIAIS[n]; c0 = f(np.array([[147.0 + bx, yb(np.array([[147., 0, -164.]]))[0], -164.0 + ba]]))[0]; e = np.linalg.norm(f(np.array([[147.0 + bx, -7.8, -163.0 + ba]]))[0] - f(np.array([[147.0 + bx, -7.8, -164.0 + ba]]))[0]); h = demi * e * 1.1; z = 520 / (2 * h); b = [c0[0] - h, c0[1] - h, c0[0] + h, c0[1] + h]; q = im.crop([int(v) for v in b]); b0 = [int(v) for v in b[:2]]; q = q.resize((round(q.width * z), round(q.height * z)), Image.BICUBIC); a = np.asarray(q, float); lo, hi = np.percentile(a, [1, 99]); q = Image.fromarray(np.uint8(np.clip((a - lo) / (hi - lo), 0, 1) ** .8 * 255)); lig = [q]
        for dx, da in L:
            I = q.copy(); d = ImageDraw.Draw(I)
            for k, (v, t) in OBJ.items():
                s = (f(v + [dx + bx, 0, da + ba] + np.stack([0 * v[:, 0], yb(v + [dx + bx, 0, da + ba]) - yb(v), 0 * v[:, 0]], 1)) - b0) * z; M = Image.new("L", I.size); g = ImageDraw.Draw(M)
                for tr in t: g.polygon([tuple(s[i]) for i in tr], fill=255)
                m = np.asarray(M) > 0; bd = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); A = np.asarray(I).copy(); A[bd] = COUL[k]; I = Image.fromarray(A); d = ImageDraw.Draw(I)
            d.text((6, 6), "%s dx %+.2f da %+.2f (%.1f px/in)" % (n, dx, da, e), fill=(255, 255, 0), font=f13); lig.append(I)
        w = min(i.height for i in lig); W_ = sum(i.width for i in lig); B = Image.new("RGB", (W_ + 4 * len(lig), w)); x = 0
        for i in lig: B.paste(i.crop((0, 0, i.width, w)), (x, 0)); x += i.width + 4
        R.append(B)
    O_ = Image.new("RGB", (max(r.width for r in R), sum(r.height + 4 for r in R))); y = 0
    for r in R: O_.paste(r, (0, y)); y += r.height + 4
    O_.save(sortie, quality=92); print(O_.size)
if __name__ == "__main__": planche([tuple(map(float, a.split(","))) for a in sys.argv[3:]], sys.argv[2])
