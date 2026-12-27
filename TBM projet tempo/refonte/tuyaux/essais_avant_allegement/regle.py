"""Bande redressee sans quadrillage, regles sur les bords (abscisse en haut et en bas, rayon a gauche et a droite), pour lire les silhouettes."""
from redresse import *
def regle(L, sortie, res=200, clair=.6):
    ims = []; f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13); m = 34
    for titre, vue, P0, axe, t0, t1, rm in L:
        a, _, _ = bande(vue, P0, axe, t0, t1, rm, res); im = Image.fromarray(np.uint8(255 * (np.clip(a, 0, 255) / 255) ** clair)); o = Image.new("RGB", (im.width + 2 * m, im.height + 2 * m), "white"); o.paste(im, (m, m)); d = ImageDraw.Draw(o)
        for t in np.arange(math.ceil(t0 * 10) / 10, t1 + 1e-6, .1):
            x = m + (t - t0) * res; g = abs(t * 2 - round(t * 2)) < 1e-6; l = 14 if g else 7
            for y, s in ((m, -1), (m + im.height, 1)): d.line((x, y, x, y + s * l), fill="black")
            if g: d.text((x - 8, 0), "%g" % round(t, 1), fill="black", font=f)
        for r in np.arange(-math.floor(rm * 10) / 10, rm + 1e-6, .1):
            y = m + (rm - r) * res; g = abs(r * 5 - round(r * 5)) < 1e-6; l = 12 if g else 6
            for x, s in ((m, -1), (m + im.width, 1)): d.line((x, y, x + s * l, y), fill="black")
            if g: d.text((0, y - 16), "%.1f" % r, fill="black", font=f); d.text((m + im.width + 4, y - 16), "%.1f" % r, fill="black", font=f)
        d.text((m + 4, m + 2), titre + "  " + vue, fill=(255, 255, 0), font=f); ims.append(o)
    o = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 4 for i in ims)), "white"); y = 0
    for i in ims: o.paste(i, (0, y)); y += i.height + 4
    o.save(sortie, quality=94); print(sortie[-24:], o.size)
if __name__ == "__main__":
    b0, b1 = PA._bas(47.2), PA._bas(37.4); Q = PA._q2(); C2, Z = Q[:3, 3], Q[:3, 2]
    regle([("ligne basse", v, b0, b1 - b0, -.6, 7.4, 1.25) for v in ("906", "874")], REF + "rg_b.jpg", 210)
    regle([("branche verticale", v, C2, -Q[:3, 1], .6, 7, 1.1) for v in ("906", "874")], REF + "rg_v.jpg", 230)
    regle([("rotule 1", v, PA.C1, PA.D1, -4.6, 5.2, 1.5) for v in ("906", "874")], REF + "rg_c.jpg", 170)
    regle([("axe Q avant", v, C2, Z, -10.4, -1.5, 1.6) for v in ("906", "874")], REF + "rg_qa.jpg", 190)
    regle([("axe Q arriere", v, C2, Z, 5.5, 12.5, 1.6) for v in ("906", "874")], REF + "rg_qr.jpg", 210)
