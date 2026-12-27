from pbr import *
from PIL import Image, ImageDraw
S = charge_pbr(["CAPOT", "FUSELAGE", "TRAIN"], dict(TRAIN=dict(TRAIN_AVANT=0.))); K = regarde((.9, -1.55, -.55), (0., -.42, -1.75), .42)
im, Q, mc, ma, F = rp(S, K, 1000, 750, MOI + "travail/p25_image.png", soleil=(.6, -.25, .5), ombre=False)
r = np.where(Q >= 0, mc[..., 1], np.nan); g = np.nan_to_num(np.clip(r / .6, 0, 1), nan=0.); R = Image.fromarray((np.stack([g, g, g], 2) * 255).astype(np.uint8))
for n in sorted({F[i]["noeud"] for i in np.unique(Q[Q >= 0])}):
    m = np.isin(Q, [i for i in range(len(F)) if F[i]["noeud"] == n]); 
    if m.sum() > 6000: print("%-26s rugosite mediane %.2f (10%% %.2f, 90%% %.2f)" % (n, np.nanmedian(r[m]), *np.nanpercentile(r[m], (10, 90))))
o = Image.new("RGB", (2010, 780), (20, 20, 20)); o.paste(im.convert("RGB"), (0, 30)); o.paste(R, (1010, 30)); d = ImageDraw.Draw(o); d.text((8, 8), "vue de dessous, train rentre", fill=(255, 255, 255)); d.text((1018, 8), "rugosite : noir = miroir, blanc = 0,6 (mat). Les deux portes avant sont plus sombres que le ventre", fill=(255, 255, 255)); o.save(MOI + "p25_rugosite_trappe.jpg", quality=90)
