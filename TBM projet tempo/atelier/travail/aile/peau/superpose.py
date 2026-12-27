"""superpose les aretes de mes pieces a une photo calee. usage : superpose.py camera cote(g|d) x0,y0,x1,y1 sortie objets... """
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as Ro
TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/"; REF = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
CJ = json.load(open(TR + "equipement/cams.json"))
def camera(nom):
    """rend (image, f(X) -> pixels). X en pouces H, x > 0 = gauche"""
    if nom == "dga":
        c = np.load(TR + "volet/cam_dga.npz")["c"]; W, H = 3488, 2128
        def p(X): d = (np.atleast_2d(X) - c[:3]) @ Ro.from_rotvec(c[3:6]).as_matrix().T; f = np.exp(c[6]); u, v = d[:, 0] / d[:, 2], d[:, 1] / d[:, 2]; g = 1 + c[9] * (u * u + v * v); return np.stack([W / 2 + c[7] + f * g * u, H / 2 + c[8] + f * g * v], 1)
        return REF + "photos_videos/TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488.jpg", p, c[:3]
    if nom == "hegm2":
        z = np.load(TR + "peau/cam_hegm.npz"); R, o, fo = z["R"], z["pos"], float(z["f"])
        def p(X): d = (np.atleast_2d(X) - o) @ R.T; return np.stack([2880 + fo * d[:, 0] / d[:, 2], 1920 + fo * d[:, 1] / d[:, 2]], 1)
        return REF + CJ["hegm"]["image"], p, o
    c = CJ[nom]; R, o = np.array(c["R"]), np.array(c["pos"])
    def p(X): d = (np.atleast_2d(X) - o) @ R.T; return np.stack([c["cx"] + c["f"] * d[:, 0] / d[:, 2], c["cy"] + c["f"] * d[:, 1] / d[:, 2]], 1)
    return (REF + c["image"]) if "image" in c else (TR + "equipement/" + c["local"]), p, o
if __name__ == "__main__":
    nom, cote, b, out = sys.argv[1:5]; b = [float(v) for v in b.split(",")]; f, p, o = camera(nom); D = np.load(TR + "peau/peau.npz"); im = Image.open(f).convert("RGB").crop(tuple(int(v) for v in b)); k = 1700 / im.width; im = im.resize((1700, int(im.height * k)), Image.LANCZOS); im.save(out.replace(".jpg", "_nu.jpg"), quality=90); d = ImageDraw.Draw(im); col = [(255, 0, 0), (0, 220, 0), (0, 200, 255), (255, 160, 0), (255, 0, 255), (255, 255, 0)]
    for i, n in enumerate(sys.argv[5:]):
        S = D[n + "|S"].copy()
        if cote == "d": S[..., 0] *= -1
        q = p(S.reshape(-1, 3)).reshape(-1, 2, 2); q = (q - b[:2]) * k
        for a, c in q:
            if min(a[0], c[0]) > -50 and max(a[0], c[0]) < im.width + 50 and min(a[1], c[1]) > -50 and max(a[1], c[1]) < im.height + 50: d.line([tuple(a), tuple(c)], fill=col[i % 6], width=1)
    im.save(out, quality=92)
