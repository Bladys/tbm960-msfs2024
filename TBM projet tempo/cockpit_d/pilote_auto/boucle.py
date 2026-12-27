"""boucle fermee : avion (echelons a la main) + loi du jeu (v5, v6), puis choix des PID"""
import numpy as np, sys
np.set_printoptions(linewidth=200, precision=3, suppress=True)
h = .02
Q = lambda kt: .5 * .0023769 * (kt * 1.68781) ** 2                                  # pression dynamique, lb/ft2
EP = lambda v: np.interp(Q(v), [0, 30, 50, 85, 130, 180, 240], [1, 1, .65, .33, .22, .17, .14]); EA = lambda v: np.interp(Q(v), [0, 85, 130, 180, 240], [1, 1, .75, .60, .45])
def tangage(v, alt, kt=1.):
    """La, Ma, Mq, Mt(deg/s2 par degre de compensateur) ; mesures a 125 et 170 kt vers 5 000 ft, au dela : pression dynamique et table d'elasticite"""
    s = np.sqrt((1 - 6.8756e-6 * alt) ** 4.2559); s5 = np.sqrt((1 - 6.8756e-6 * 5000) ** 4.2559); f = s / s5; w = min(v, 170)
    La = np.interp(w, [125, 170], [1.30, 1.91]); Ma = np.interp(w, [125, 170], [-5.34, -9.46]); Mq = np.interp(w, [125, 170], [-.95, -1.2]); Mm = np.interp(w, [125, 170], [95.7, 134.])
    if v > 170: r = v / 170; La *= r; Mq *= r; Ma *= r * r; Mm *= r * r * EP(v) / EP(170)
    return La * f, Ma, Mq * f, Mm * .71 / 15 * kt                                       # .71 : compensateur entier = 0,71 manche (equilibre v6 contre echelons)
def roulis(v, alt, kt=1.):
    s = np.sqrt((1 - 6.8756e-6 * alt) ** 4.2559); s5 = np.sqrt((1 - 6.8756e-6 * 5000) ** 4.2559); f = s / s5; w = min(v, 170); Lp = np.interp(w, [125, 170], [-5.1, -6.63]); Lm = np.interp(w, [125, 170], [553., 1027.])
    if v > 170: r = v / 170; Lp *= r; Lm *= r * r * EA(v) / EA(170)
    return Lp * f, Lm * kt
def consigne(cv, e, k, vm, am):
    c = max(-vm, min(vm, k * e)); return cv + max(-am * h, min(am * h, c - cv))
def vol_p(pid, ordre, T, v=148, alt=10000, th0=0., q0=0., I0=0., vm=2., am=1., k=1., kt=1., tau=1.77, kp=1.36, kd=.27, raf=0., gr=0):
    P, I, D = pid; La, Ma, Mq, Mt = tangage(v, alt, kt); th, q, a, lp, i, cv = th0, q0, q0 / La, 0., I0, q0; R = []; rng = np.random.default_rng(gr); w = 0.; ep = 0
    for n in range(int(T / h)):
        t = n * h; o = ordre(t, th, a) if callable(ordre) else ordre; cv = consigne(cv, o - th, k, vm, am); er = cv - q; d = (er - ep) / h if n else 0.; ep = er
        u = kp * P * er + kd * D / 2 * d; lp += (u - lp) * h / (tau + h); i += kp * P * 0 + kp * I * er * h; tr = max(-15, min(15, lp + i))
        w += (-w * h / .8) + raf * np.sqrt(2 * h / .8) * rng.standard_normal(); aw = a + w
        q += h * (Ma * aw + Mq * q + Mt * tr); a += h * (q - La * aw); th += h * q; R.append((t, o, th, q, tr, a + w))
    return np.array(R)
def vol_r(pid, ordre, T, v=148, alt=10000, ph0=0., p0=0., I0=0., vm=3., am=1.8, k=.9, kt=1., tau=.48, kp=.0116, besoin=0., raf=0.):
    P, I, D = pid; Lp, Lm = roulis(v, alt, kt); ph, p, lp, i, cv = ph0, p0, 0., I0, p0; R = []
    for n in range(int(T / h)):
        t = n * h; o = ordre(t) if callable(ordre) else ordre; cv = consigne(cv, o - ph, k, vm, am); er = cv - p; lp += (kp * P * er - lp) * h / (tau + h); i += kp * I * er * h; a = max(-1, min(1, lp + i))
        p += h * (Lp * p + Lm * (a - besoin)); ph += h * p; R.append((t, o, ph, p, a))
    return np.array(R)
def bilan(R, x0):
    t, o, x = R[:, 0], R[:, 1], R[:, 2]; c = o[-1]; s = np.sign(c - x0) or 1; e = abs(x - c); f = np.nonzero(e > .1 * abs(c - x0))[0]; return dict(t90=round(float(t[f[-1]]), 1) if len(f) else 0., dep=round(float((s * (x - c)).max()), 2), taux=round(float(abs(R[:, 3]).max()), 2), fin=round(float(e[-1]), 2))
if __name__ == '__main__':
    print('gains par degre de compensateur : v, alt, La Ma Mq Mt, q permanent')
    for v, al in ((120, 3000), (160, 8000), (200, 10000), (266, 10000), (170, 28000), (200, 28000)):
        La, Ma, Mq, Mt = tangage(v, al); Lp, Lm = roulis(v, al); print(v, al, np.array([La, Ma, Mq, Mt]), 'q/deg %.2f' % (Mt * La / (-Ma - Mq * La)), ' roulis Lp %.2f, taux par aileron entier %.0f' % (Lp, -Lm / Lp))
