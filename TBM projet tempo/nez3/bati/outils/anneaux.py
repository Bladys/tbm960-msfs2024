"""dessine sur les photos des anneaux (moitie proche) poses sur un axe : verifie stations, axe, diametre"""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/outils')
from vue import *
O = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/ph/'
def pt(A, B, s):
    A, B = np.array(A, float), np.array(B, float); P = A + (B - A) * (s - A[2]) / (B[2] - A[2]); return np.array([P[0], P[1], -3.85 - P[2]])
def anneaux(n, box, k, A, B, L, nom, bords=True):
    """L : liste (station, rayon, couleur)"""
    a = zoom(n, *box, k, True); d = ImageDraw.Draw(a); f = ImageFont.load_default(12); u = pt(A, B, B[2]) - pt(A, B, A[2]); u /= np.linalg.norm(u); im = lambda X: [((x - box[0]) * k, (y - box[1]) * k) for x, y in pr(n, X)[:, :2]]
    e1 = np.cross(u, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); t = np.radians(np.arange(0, 361, 6))
    for s, r, c in L:
        P = pt(A, B, s); o, dd = ray(n, pr(n, P)[0, :2]); N = np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2); vis = N @ dd < 0; X = im(P + r * N)
        for i in range(len(t) - 1):
            if vis[i] and vis[i + 1]: d.line([X[i], X[i + 1]], fill=c, width=2)
        d.text((X[int(np.argmin([q[1] for q in X]))][0], min(q[1] for q in X) - 13), '%g' % s, fill=c, font=f)
    if bords:
        S = np.linspace(A[2], B[2], 60); Q = np.array([pt(A, B, s) for s in S]); lo, hi = [], []
        for q in Q:
            o, dd = ray(n, pr(n, q)[0, :2]); e = np.cross(u, dd); e /= np.linalg.norm(e); lo.append(q - .64 * e); hi.append(q + .64 * e)
        for q in (lo, hi): X = im(np.array(q)); d.line(X, fill=(0, 255, 0), width=1)
    a.save(O + nom, quality=92); return a.size
