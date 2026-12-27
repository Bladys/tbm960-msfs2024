"""trace sur les photos des tubes (axe + deux bords) : trace(nom, image, box, k, [(P, r, couleur)])"""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/outils'); sys.path.insert(1, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/src')
from vue import *
O = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/ph/'
def s2a(P): return np.asarray(P, float)
def trace(n, box, k, L, nom, axe=False):
    a = zoom(n, *box, k, True); d = ImageDraw.Draw(a); f = ImageFont.load_default(11); im = lambda X: [((x - box[0]) * k, (y - box[1]) * k) for x, y in pr(n, X)[:, :2]]
    for P, r, c in L:
        P = np.asarray(P, float); P = np.stack([P[:, 0], P[:, 1], P[:, 2]], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; lo, hi = [], []
        for q, t in zip(P, T):
            o, dd = ray(n, pr(n, q)[0, :2]); e = np.cross(t, dd); e /= max(np.linalg.norm(e), 1e-9); lo.append(q - r * e); hi.append(q + r * e)
        for q in (lo, hi) + ((P,) if axe else ()): d.line(im(np.array(q)), fill=c, width=2)
    a.save(O + nom, quality=90); return a
def pile(I, nom, l=1000, col=2):
    I = [i.resize((l, round(i.height * l / i.width))) for i in I]; H = []
    for k in range(0, len(I), col): H.append(max(i.height for i in I[k:k + col]))
    o = Image.new('RGB', (col * (l + 4), sum(H) + 4 * len(H)), 'white')
    for k, i in enumerate(I): o.paste(i, ((k % col) * (l + 4), sum(H[:k // col]) + 4 * (k // col)))
    o.save(O + nom, quality=88); print(o.size)
