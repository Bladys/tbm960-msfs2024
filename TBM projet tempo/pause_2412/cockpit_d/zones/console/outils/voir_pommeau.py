import json, sys
from fit_pommeau import *
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
FIC = {"D": "cotes/dash.jpg", "E": "cotes/eb656.jpg", "B": "cotes/ao8.jpg", "V": "photos/images/06a_console_entiere.png", "Z": "photos/images/06d_console_volets_place_droite.png"}; RB = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/"
def montre(p, th, sortie, noms="EBDV", polylignes=()):
    G = surface(p, SS.ravel(), PP.ravel()); T = []
    for n in noms:
        q = OBS[n]; lo, hi = q.min(0), q.max(0); m = .25 * (hi - lo); x0, y0, x1, y1 = [int(z) for z in (*(lo - m), *(hi + m))]; k = 620 / (x1 - x0); im = Image.open(RB + FIC[n]).convert("RGB").crop((x0, y0, x1, y1)).resize((620, int((y1 - y0) * k)), Image.LANCZOS); d = ImageDraw.Draw(im); u = projette(n, H(G, th[n])); h = u[ConvexHull(u).vertices]; f = lambda a: [((x - x0) * k, (y - y0) * k) for x, y in a]
        d.polygon(f(h), outline=(255, 60, 60)); [d.ellipse((a - 2, b - 2, a + 2, b + 2), fill=(255, 255, 0)) for a, b in f(q)]
        for i in range(0, 33, 4): d.line(f(u.reshape(33, 48, 2)[i]), fill=(0, 200, 255))
        for i in range(0, 48, 6): d.line(f(u.reshape(33, 48, 2)[:, i]), fill=(0, 255, 120))
        d.text((8, 8), n, fill=(255, 255, 0)); T.append(im)
    W = 1240; hh = max(T[0].height, T[1].height) + max([t.height for t in T[2:4]] or [0]); I = Image.new("RGB", (W, hh)); y2 = max(T[0].height, T[1].height)
    for i, t in enumerate(T[:4]): I.paste(t, ((i % 2) * 620, y2 * (i // 2)))
    I.save(sortie, quality=90); print(sortie, I.size)
if __name__ == "__main__":
    v = np.array(json.load(open(ICI + "pommeau.json"))); montre(v[:35], dict(E=v[35], D=v[36], B=v[37], V=v[38], Z=v[39]), "../brouillon/pommeau_fit.jpg")
