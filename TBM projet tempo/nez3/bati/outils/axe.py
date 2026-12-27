"""trace un axe gradue (stations s) sur les images redressees : python axe.py sortie image x0 y0 x1 y1 k  xa ya sa xb yb sb pas"""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/outils')
from vue import *
def trace(n, box, k, axes, pas=1.0, r=.64, coul=(255, 0, 255)):
    a = zoom(n, *box, k, True); d = ImageDraw.Draw(a); f = ImageFont.load_default(12)
    for A, B in axes:
        A, B = np.array(A, float), np.array(B, float); s = np.arange(np.ceil(A[2] / pas) * pas, B[2], pas); u = (B - A) / np.linalg.norm(B - A)
        for q in s:
            P = A + (B - A) * (q - A[2]) / (B[2] - A[2]); X = pr(n, (P[0], P[1], -3.85 - P[2]))[0]
            o, dd = ray(n, X[:2]); w = np.array([u[0], u[1], -u[2]]); e = np.cross(w, dd); e /= np.linalg.norm(e); X1, X2 = (pr(n, np.array([P[0], P[1], -3.85 - P[2]]) + c * r * e)[0] for c in (-1, 1))
            p = [((Z[0] - box[0]) * k, (Z[1] - box[1]) * k) for Z in (X1, X2)]
            if -50 < p[0][0] < a.width + 50 and -50 < p[0][1] < a.height + 50: d.line(p, fill=coul, width=1); d.text((p[1][0] + 1, p[1][1] - 12), '%g' % q, fill=coul, font=f)
    return a
if __name__ == '__main__':
    v = sys.argv; box = tuple(map(float, v[3:7])); k = float(v[7]); z = list(map(float, v[8:14])); a = trace(v[2], box, k, [(z[:3], z[3:6])], float(v[14]) if len(v) > 14 else 1.0); a.save(v[1], quality=92); print(a.size)
