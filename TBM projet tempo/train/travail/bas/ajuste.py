from trace import *
from scipy.optimize import least_squares
np.set_printoptions(precision=3, suppress=True)
def cer(v, pts, g="TOURNANT", x0=(1.45, 12.5, 0, 0), libre=(1, 1, 1, 0), incl=False):
    """ajuste un cercle horizontal (r, Y, X0, Z0) du repere T aux pixels pts"""
    pts = np.array(pts, float); x0 = np.array(x0, float); L = np.array(libre, bool)
    def f(p):
        q = x0.copy(); q[L] = p[:L.sum()]; r, Y, X, Z = q; t = np.radians(np.arange(0, 360, 2)); s = p[-1] if incl else 0; C = np.stack([X + r * np.sin(t), Y + s * r * np.cos(t), Z + r * np.cos(t)], 1); E = m.proj(v, C, g); E2 = np.roll(E, -1, 0); D = E2 - E; w = pts[:, None] - E[None]; k = np.clip((w * D).sum(2) / (D * D).sum(1), 0, 1); d = np.linalg.norm(w - k[..., None] * D, axis=2); return d.min(1)
    s = least_squares(f, np.r_[x0[L], [0.] if incl else []]); print(v, g, "r,Y,X0,Z0,(pente)", s.x, "ecart px", s.fun.round(1)); return s.x
if __name__ == "__main__":
    bas = [(377, 75), (382, 90), (395, 101), (410, 109), (416, 111), (380, 55), (392, 44), (410, 36), (425, 30), (801, 75), (798, 88), (780, 107), (760, 113), (740, 121), (798, 60), (790, 52), (780, 45), (772, 42)]
    cer("a08", bas); cer("a08", bas, libre=(1, 1, 1, 1))
    jupe = [(411, 268), (380, 275), (340, 285), (300, 299), (260, 318), (230, 335), (210, 360), (198, 385), (197, 400), (203, 415)]
    cer("6prd11", jupe, "JAMBE", (2.2, 14.3, 0, 0), (1, 1, 0, 0)); cer("6prd11", jupe, "JAMBE", (2.2, 14.3, 0, 0), (1, 1, 0, 0), incl=True)
    for x in (374, 803): print("bord collier a08 x", x, m.plan("a08", (x, 20), 2, 0.)[:2])
    for x in (727,): print("bord chrome a08 x", x, m.plan("a08", (x, 200), 2, 0.)[:2])
