"""Profil du modele (t, +-r) trace sur les bandes redressees : la silhouette de la photo se lit en haut et en bas."""
from redresse import *
def silh(L, sortie, res=120, clair=.7):
    """L : [(titre, vue, P0, axe, t0, t1, rmax, [profils [(t, r)...]])]"""
    ims = []; f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
    for titre, vue, P0, axe, t0, t1, rm, pr in L:
        a, _, _ = bande(vue, P0, axe, t0, t1, rm, res); im = Image.fromarray(np.uint8(255 * (np.clip(a, 0, 255) / 255) ** clair)); nu = im.copy(); d = ImageDraw.Draw(im)
        for t in np.arange(math.ceil(t0 * 2) / 2, t1 + 1e-6, .5): x = (t - t0) * res; d.line((x, 0, x, im.height), fill=(0, 150, 200)); d.text((x + 2, 1), "%g" % t, fill=(255, 255, 0), font=f)
        for r in np.arange(-math.floor(rm * 4) / 4, rm + 1e-6, .25): y = (rm - r) * res; d.line((0, y, im.width, y), fill=(255, 0, 255) if abs(r) < 1e-6 else (120, 80, 0)); d.text((1, y - 15), "%.2g" % r, fill=(255, 200, 200), font=f)
        for p in pr:
            for s in (1, -1): d.line([((t - t0) * res, (rm - s * r) * res) for t, r in p], fill=(0, 255, 60), width=1)
        o = Image.new("RGB", (im.width, 2 * im.height + 22), "white"); o.paste(nu, (0, 18)); o.paste(im, (0, im.height + 22)); ImageDraw.Draw(o).text((3, 0), titre + "  " + vue, fill="black", font=f); ims.append(o)
    o = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 4 for i in ims)), "white"); y = 0
    for i in ims: o.paste(i, (0, y)); y += i.height + 4
    o.save(sortie, quality=94); print(sortie[-24:], o.size)
if __name__ == "__main__":
    b0, b1 = PA._bas(47.2), PA._bas(37.4)
    man = [(-.10, .51), (-.05, .60), (.0, .625), (.06, .625), (.10, .59), (1.00, .60), (1.04, .625), (1.09, .625), (1.12, .60), (1.13, .545), (1.20, .545), (1.21, .585), (1.95, .59), (2.20, .60), (2.24, .70), (2.60, .70)]
    bar = [(2.70, .70), (3.04, .70), (3.10, .745), (3.90, .81), (3.93, .80), (3.94, .785), (3.98, .785), (3.99, .835), (4.03, .845), (4.90, .845), (4.94, .835), (4.95, .805), (5.0, .805), (5.01, .835), (5.18, .83), (5.36, .78), (5.46, .70), (5.56, .61), (6.02, .60), (6.08, .68), (6.50, .68)]
    ban = [(c + a, r) for c, R in ((2.68, .88),) for a, r in ((-.41, R - .22), (-.41, R - .085), (-.25, R), (.25, R), (.41, R - .085), (.41, R - .22))]; ban2 = [(t + 3.82, r - .02) for t, r in ban]
    silh([("ligne basse", v, b0, b1 - b0, -1.4, 7.6, 1.15, [man, bar, ban, ban2]) for v in ("906", "874")], REF + "s_b.jpg", 150)
