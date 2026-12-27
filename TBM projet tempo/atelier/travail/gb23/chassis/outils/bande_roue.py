# rayons de la roue arriere droite lus sur une bande perpendiculaire a l'axe projete : la profondeur d'un cercle n'y change presque pas son rayon apparent (erreur de 1 a 2 %)
import json, sys, numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as ND
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; c = json.load(open(W + "travail/gb23/carrosserie/camera_photo.json")); R, t = np.array(c["R"]), np.array(c["t"])
pj = lambda X: (lambda Y: np.array([c["f"] * Y[0] / Y[2] + c["cx"], c["f"] * Y[1] / Y[2] + c["cy"]]))(R @ np.array(X, float) + t)
P = np.asarray(Image.open(W + "gb23/refs/photo_gb23.png").convert("L"), float); q = Image.open(W + "travail/gb23/chassis/photo/ph4.png").convert("RGBA").resize((c["w"], c["h"]), Image.LANCZOS); G = np.asarray(Image.alpha_composite(Image.new("RGBA", q.size, (255, 255, 255, 255)), q).convert("L"), float)
O = np.array([-286.0, 148.0, -263.0]); o = pj(O); e = pj(O + [10, 0, 0]) - pj(O - [10, 0, 0]); e /= np.linalg.norm(e); d = np.array([-e[1], e[0]]); d = d if d[0] > 0 else -d; ech = c["f"] / (R @ O + t)[2]
print("centre du modele en pixels", o.round(1), "axe projete", e.round(3), "direction de mesure", d.round(3), "echelle %.3f px/mm" % ech)
# centre de la roue sur la photo : bout d'axe releve vers (469, 925), face exterieure du moyeu
cen = {"photo": np.array([float(v) for v in sys.argv[1].split(",")]), "modele": o}; T = np.arange(-200, 200.01, .5); L = np.arange(-14, 14.01, 1.0); H = 260; I = Image.new("RGB", (1600, 2 * H + 20), (255, 255, 255)); D = ImageDraw.Draw(I)
for k, (n, im) in enumerate((("photo", P), ("modele", G))):
    C = cen[n]; S = np.array([[ND.map_coordinates(im, [[C[1] + (s * d[1] + l * e[1]) * ech], [C[0] + (s * d[0] + l * e[0]) * ech]], order=1)[0] for s in T] for l in L]); m = S.mean(0); g = np.gradient(ND.gaussian_filter1d(m, 1.6)); y0 = k * (H + 20)
    B = Image.fromarray(np.clip(S * 1.7, 0, 255).astype("uint8")).resize((1600, 110)); I.paste(B, (0, y0)); Y = lambda v: y0 + H - 8 - min(v, 140) * .95
    D.line([((s + 200) * 4, Y(v)) for s, v in zip(T, m)], fill=(200, 0, 0), width=2)
    for r in range(-200, 201, 10): D.line([((r + 200) * 4, y0 + 110), ((r + 200) * 4, y0 + (122 if r % 50 else 136))], fill=(0, 0, 0)); (r % 50 == 0) and D.text(((r + 200) * 4 + 3, y0 + 124), str(r), fill=(0, 0, 160))
    pk = [(round(float(T[i])), round(float(g[i]), 1)) for i in range(2, len(T) - 2) if abs(g[i]) > 1.0 and abs(g[i]) == abs(g[i - 2:i + 3]).max()]; print(n, "fronts (mm, pente) :", pk)
I.save(W + "travail/gb23/chassis/loupe/roue_bande.png")
