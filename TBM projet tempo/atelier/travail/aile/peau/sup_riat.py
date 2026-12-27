import sys; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw, ImageOps
from scipy.spatial.transform import Rotation as Ro
P = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg"; M = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau/"
Z = np.load(M + "cam_riat.npz"); p, f = Z["p"], float(Z["f"])
def flex(X, k): X = np.atleast_2d(np.asarray(X, float)).copy(); d = np.maximum(X[:, 0] - 29.6, 0) / 200.0; X[:, 1] += k * d ** 2; return X
def proj(X): d = flex(X, p[6]) @ Ro.from_rotvec(p[:3]).as_matrix().T; z = np.exp(p[5]) + d[:, 2]; return np.stack([3360 + p[3] * 1000 + f * d[:, 0] / z, 2240 + p[4] * 1000 + f * d[:, 1] / z], 1)
R = Ro.from_rotvec(p[:3]).as_matrix(); vue = -R[2]      # direction objet -> camera
if __name__ == "__main__":
    b = [float(v) for v in sys.argv[1].split(",")]; im = Image.open(P).convert("RGB").crop(tuple(int(v) for v in b)); k = 1700 / im.width; im = ImageOps.autocontrast(im.resize((1700, int(im.height * k)), Image.LANCZOS), cutoff=2); d = ImageDraw.Draw(im); D = np.load(M + "peau.npz"); col = [(255, 0, 0), (0, 220, 0), (0, 200, 255), (255, 160, 0), (255, 0, 255), (255, 255, 0)]
    for i, n in enumerate(sys.argv[3:]):
        S = D[n + "|S"]; m = S.mean(1); g = G.y_bas(np.clip(m[:, 0], 29.7, 238), m[:, 2]); S = S[m[:, 1] < g + .3]      # face du dessous seulement
        q = (proj(S.reshape(-1, 3)).reshape(-1, 2, 2) - b[:2]) * k
        for a, c in q:
            if min(a[0], c[0]) > -50 and max(a[0], c[0]) < im.width + 50 and min(a[1], c[1]) > -50 and max(a[1], c[1]) < im.height + 50: d.line([tuple(a), tuple(c)], fill=col[i % 6], width=1)
    im.save(M + "sup/" + sys.argv[2], quality=92); print(sys.argv[2], im.size, "vue", vue)
