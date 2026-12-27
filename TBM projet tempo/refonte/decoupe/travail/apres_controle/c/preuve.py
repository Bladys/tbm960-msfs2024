# preuve : trou de la garniture vu du siege pilote ; python -X utf8 preuve.py
from zoom import *
e = np.array((.32, .566, -3.619)); cible = np.array((.614, .203, -3.752))
r, n, rm = scenes("ferme"); d = cible - e
W, H = 1600, 900
zr, ir = render(r, e, d, .6, W, H, mask=~r.blend); zn, inn = render(n, e, d, .6, W, H, mask=~n.blend); zm, imr = render(r, e, d, .6, W, H, mask=rm)
h = holes(zm, zn, .002)
a = image(r, ir); b = image(n, inn); c = image(n, inn, h)
im = Image.new("RGB", (W * 3 // 2, H // 2 + 450)); 
for k, x in enumerate((a, b, c)): im.paste(x.resize((W // 2, H // 2)), (k * W // 2, 0))
ys, xs = np.nonzero(h); cx, cy = int(np.median(xs)), int(np.median(ys)); box = (cx - 150, cy - 130, cx + 150, cy + 130)
for k, x in enumerate((a, b, c)): im.paste(x.crop(box).resize((520, 450), Image.NEAREST), (k * 800 + 140, H // 2))
dr = ImageDraw.Draw(im); 
for k, t in enumerate(("ancien fuselage (reference_model)", "quatre modules du paquet + poste", "manquant en rose")): dr.text((k * 800 + 6, 4), t, fill=(255, 0, 0))
im.save("preuve_trou_pilote.png")
print("pixels troues", int(h.sum()), "dont ciel", int((h & ~np.isfinite(zn)).sum()), "sur", W, "x", H, "; champ horizontal %.0f deg" % (2 * np.degrees(np.arctan(.6))))
ids = np.unique(imr[h]); 
P = r.X[ids].reshape(-1, 3); print("triangles retires vus :", len(ids), "boite", P.min(0).round(3), P.max(0).round(3), "aire %.1f cm2" % (np.linalg.norm(r.N[ids], axis=1).sum() / 2 * 1e4))
for i in ids: print("    centre", r.X[i].mean(0).round(3), "aire %.1f cm2" % (np.linalg.norm(r.N[i]) / 2 * 1e4), r.node[i], r.mat[i])
