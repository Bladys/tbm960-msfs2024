# Pose sur une photo calee les aretes vives des maillages (npz) : planche photo | photo + aretes. usage : sur_photo.py <npz> <photo> <NOM,NOM> <sortie> [marge] [taille] [boite=x0,x1,y0,y1,a0,a1]
import sys, os, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
os.chdir(W + "fuselage/pointage"); sys.path[:0] = [W + "fuselage/pointage", W + "fus3/coffre"]
from calque import proj, rayon, CAM
from coupe import charge
from PIL import Image, ImageDraw
COUL = [(255, 60, 60), (0, 255, 255), (255, 230, 0), (0, 255, 90), (255, 0, 255), (255, 150, 0), (120, 160, 255), (255, 255, 255)]


def aretes(v, t, oeil, angle=28):
    """aretes vives et silhouettes vues de l'oeil, faces de dos exclues."""
    q, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True); inv = inv.ravel(); t = inv[t]; n = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); l = np.linalg.norm(n, axis=1); g = l > 1e-9; t, n = t[g], n[g] / l[g][:, None]
    f = ((oeil - q[t].mean(1)) * n).sum(1) > 0; E = {}
    for i, (a, b, c) in enumerate(t):
        for u, w in ((a, b), (b, c), (c, a)): E.setdefault((min(u, w), max(u, w)), []).append(i)
    L = []
    for (a, b), k in E.items():
        if len(k) == 2:
            i, j = k
            if (f[i] != f[j]) or ((f[i] or f[j]) and n[i] @ n[j] < np.cos(np.radians(angle))): L.append((a, b))
        elif any(f[i] for i in k): L.append((a, b))
    return q, L


def planche(npz, photo, noms, sortie, marge=30, taille=1500, boite=None, gamma=1.6, extra=()):
    D = charge(*npz.split(",")); oeil = rayon(photo, [(0, 0)])[0]; L = []; P = []
    for n in noms:
        for o in [q for q in D if q.startswith(n)]:
            q, E = aretes(*D[o], oeil); p = proj(photo, q)
            if boite is not None:
                m = np.all([(q[:, i] >= boite[2 * i]) & (q[:, i] <= boite[2 * i + 1]) for i in range(3)], axis=0); E = [(a, b) for a, b in E if m[a] and m[b]]; P.append(p[m])
            else: P.append(p)
            L.append((o, p, E))
    P = np.concatenate(P); lo, hi = P.min(0) - marge, P.max(0) + marge; im = Image.open("photos/%s.jpg" % photo).convert("RGB"); lo = np.maximum(lo, 0).astype(int); hi = np.minimum(hi, im.size).astype(int); im = im.crop((*lo, *hi)); k = taille / im.size[0]; im = im.resize((taille, int(im.size[1] * k)), Image.LANCZOS)
    im = im.point([int(255 * (i / 255) ** (1 / gamma)) for i in range(256)] * 3); j = im.copy(); d = ImageDraw.Draw(j)
    for i, (o, p, E) in enumerate(L):
        for a, b in E: d.line([tuple((p[a] - lo) * k), tuple((p[b] - lo) * k)], fill=COUL[i % 8], width=1)
        d.text((6, 6 + 14 * i), o, fill=COUL[i % 8])
    for X, c in extra: d.line([tuple(q) for q in (proj(photo, X) - lo) * k], fill=c, width=2)
    cote = im.size[0] >= im.size[1] * 1.6; r = Image.new("RGB", (im.size[0], 2 * im.size[1] + 6) if cote else (2 * im.size[0] + 6, im.size[1])); r.paste(im, (0, 0)); r.paste(j, (0, im.size[1] + 6) if cote else (im.size[0] + 6, 0)); r.save(sortie, quality=90); print(sortie, r.size, "echelle", round(k, 2), "origine", lo)


if __name__ == "__main__":
    A = sys.argv[1:]; b = [a for a in A if a.startswith("boite=")]; A = [a for a in A if not a.startswith("boite=")]
    planche(A[0], A[1], A[2].split(","), A[3], float(A[4]) if len(A) > 4 else 30, int(A[5]) if len(A) > 5 else 1500, [float(q) for q in b[0][6:].split(",")] if b else None)
