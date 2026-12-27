# cercles de la roue arriere droite projetes sur la photo par la camera calee : k (echelle), dh, da (decalage du centre) ; liste r:z en mm (z vers l'exterieur)
import json, sys, numpy as np; from PIL import Image, ImageDraw
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; c = json.load(open(W + "travail/gb23/carrosserie/camera_photo.json")); R, t = np.array(c["R"]), np.array(c["t"])
def proj(X): X = X @ R.T + t; return np.stack([c["f"] * X[:, 0] / X[:, 2] + c["cx"], c["f"] * X[:, 1] / X[:, 2] + c["cy"]], 1)
k, dh, da = (float(v) for v in sys.argv[2].split(",")); C = [tuple(float(v) for v in q.split(":")) for q in sys.argv[3].split(",")]; B = (330, 750, 330, 265); z = 4
P = Image.open(W + "gb23/refs/photo_gb23.png").convert("RGB"); q = Image.open(W + "travail/gb23/chassis/photo/" + sys.argv[1]).convert("RGBA").resize((c["w"], c["h"]), Image.LANCZOS); G = Image.alpha_composite(Image.new("RGBA", q.size, (255, 255, 255, 255)), q).convert("RGB")
cl = lambda im: im.point(lambda v: min(255, int(v * 1.7))); T = []
for im, (s, h_, a_), trace in ((P, (k, dh, da), 0), (P, (k, dh, da), 1), (G, (1, 0, 0), 1)):
    b = cl(im.crop((B[0], B[1], B[0] + B[2], B[1] + B[3]))).resize((B[2] * z, B[3] * z), Image.BICUBIC); d = ImageDraw.Draw(b); g = np.linspace(0, 2 * np.pi, 200)
    if trace:
        for i, (r, zz) in enumerate(C):
            X = np.stack([np.full(200, -(263 + zz * s)), 148 + h_ + s * r * np.cos(g), -263 + a_ + s * r * np.sin(g)], 1); p = (proj(X) - np.array(B[:2])) * z; d.line([tuple(v) for v in p], fill=((60, 255, 60), (255, 70, 70), (255, 220, 40), (60, 220, 255), (255, 90, 255))[i % 5], width=1)
    T.append(b)
I = Image.new("RGB", (B[2] * z, B[3] * z * 3 + 16), (255, 0, 0))
for i, b in enumerate(T): I.paste(b, (0, i * (B[3] * z + 8)))
I.save(W + "travail/gb23/chassis/loupe/roue_photo.png"); print(I.size)
