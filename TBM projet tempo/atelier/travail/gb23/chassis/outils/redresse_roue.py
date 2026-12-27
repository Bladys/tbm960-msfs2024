# roue arriere droite de la photo et du rendu, redressees de face dans le plan x = X0 (camera calee du module carrosserie)
import json, sys, numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as ND
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; c = json.load(open(W + "travail/gb23/carrosserie/camera_photo.json")); R, t = np.array(c["R"]), np.array(c["t"])
P = np.asarray(Image.open(W + "gb23/refs/photo_gb23.png").convert("RGB"), float); q = Image.open(W + "travail/gb23/chassis/photo/" + sys.argv[1]).convert("RGBA").resize((c["w"], c["h"]), Image.LANCZOS); G = np.asarray(Image.alpha_composite(Image.new("RGBA", q.size, (255, 255, 255, 255)), q).convert("RGB"), float)
X0 = float(sys.argv[2]); n, e = 900, 200.0      # pixels, demi-champ en mm
h, a = np.meshgrid(148 + np.linspace(e, -e, n), -263 + np.linspace(-e, e, n), indexing="ij"); X = np.stack([np.full_like(h, X0), h, a], -1) @ R.T + t; u, v = c["f"] * X[..., 0] / X[..., 2] + c["cx"], c["f"] * X[..., 1] / X[..., 2] + c["cy"]
I = Image.new("RGB", (2 * n + 10, n), (255, 0, 0))
for k, im in enumerate((P, G)):
    z = np.stack([ND.map_coordinates(im[..., i], [v, u], order=1, mode="nearest") for i in range(3)], -1); z = np.clip(z * (1.6 if k == 0 else 1.6), 0, 255); I.paste(Image.fromarray(z.astype("uint8")), (k * (n + 10), 0))
I.save(W + "travail/gb23/chassis/loupe/roue_redressee_nue.png"); d = ImageDraw.Draw(I); L = [float(s) for s in sys.argv[3].split(",")]; dh, da, k0 = (float(s) for s in sys.argv[4].split(","))
for k, (ch, ca, s) in enumerate(((dh, da, k0), (0, 0, 1))):
    for r in L: r_ = r * s * n / (2 * e); x, y = k * (n + 10) + n / 2 + ca * n / (2 * e), n / 2 - ch * n / (2 * e); d.ellipse((x - r_, y - r_, x + r_, y + r_), outline=(255, 60, 60) if r != 148 else (60, 255, 60), width=1)
I.save(W + "travail/gb23/chassis/loupe/roue_redressee.png"); print(I.size)
