"""levier interieur : lame chromee a bouts ronds, calee a la fois sur t980 (levee) et hls (repos)"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from pts25 import *; from camh3 import ph3
from scipy.optimize import least_squares
def cap(L, r1, r2, n=24):
    t = np.arccos((r1 - r2) / L); a = np.linspace(t, 2 * np.pi - t, n); b = np.linspace(-t, t, n); return np.r_[np.stack([r1 * np.cos(a), r1 * np.sin(a)], 1), np.stack([L + r2 * np.cos(b), r2 * np.sin(b)], 1)]
def pose3(q, rep, z, P2):
    x0, y0, a0 = q[:3]; c, s = np.cos(np.radians(rep)), np.sin(np.radians(rep)); X = np.array([0, s, c]); Y = np.array([0, c, -s]); return np.array([x0 - z, y0, a0]) + P2[:, :1] * X + P2[:, 1:] * Y
def dist(p, S):                                                                     # distance d'un point a une polyligne fermee
    a, b = S, np.roll(S, -1, 0); d = b - a; u = np.clip(((p - a) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1); return np.linalg.norm(p - (a + u[:, None] * d), axis=1).min()
T0_ = [(367.2, 609.4), (370, 620), (371.7, 631.7), (373.7, 642.8), (381.7, 700), (383.9, 716.7), (386.7, 733.3), (389.1, 747.8)]            # jonction noir / chrome, cote arriere
T1_ = [(372.8, 609.4), (376, 620), (378.3, 631.7), (378.9, 642.8), (387.2, 700), (390, 716.7), (392.2, 733), (394.4, 747.8)]             # arete arriere de la face
T2_ = [(385, 609.4), (388.9, 620), (390, 631.7), (408.9, 716.7), (410, 733), (411, 747.8), (404.4, 767.8)]                              # bord avant de la face et bas
H1_ = [(488, 891), (646.6, 787.6), (791.4, 682.8), (834.8, 691), (736, 789), (494.8, 977), (421, 946)]                                    # face, au repos
def res(q, det=False):
    x0, y0, a0, rep, tour, L, r1, r2, tc = q; P = cap(L, r1, r2); S0 = p980(pose3(q, rep + tour, 0, P)); S1 = p980(pose3(q, rep + tour, tc, P)); S2 = ph3(pose3(q, rep, tc, P))
    A = [dist(np.array(p), S0) for p in T0_]; B = [dist(np.array(p), S1) for p in T1_ + T2_]; C = [dist(np.array(p), S2) for p in H1_]; top = (min(S0[:, 1].min(), S1[:, 1].min()) - 578.5)
    if det: return A, B, C, top
    return np.r_[A, B, np.array(C) / 2.5, top, (r1 - r2 * 1.12) * 12, (tc - .2) * 15, (tour - 90) * .3, (y0 - 5.93) * 8, (a0 + 132.64) * 5, (rep - 3) * .4]
if __name__ == "__main__":
    for fixe in (None,):
        s = least_squares(res, [22.95, 5.93, -132.64, 3, 88, 5.6, .67, .57, .2]); q = s.x; A, B, C, top = res(q, True)
        print("x0 %.2f y %.2f a %.2f repos %.1f tour %.1f L %.2f r1 %.3f r2 %.3f ep %.2f" % tuple(q)); print("t980 jonction", np.round(A, 1), "face", np.round(B, 1), "hls", np.round(C, 1), "haut %.1f" % top)
