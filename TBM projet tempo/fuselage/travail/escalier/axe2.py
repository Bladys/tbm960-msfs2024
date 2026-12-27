from axe import *
from coupe import *
V = charge("voisins.npz")
def montre(p, nom):
    q, *e = bilan(p, True); print(np.round(p, 2), "penalite", round(bilan(p), 3), "depassements max", [round(float(x.max()), 2) for x in e]); im = []
    n1, n2 = len(AV[1:12]), len(AR[1:14]); C = [("av", q[:n1]), ("av i", q[n1:2 * n1]), ("ar", q[2 * n1:2 * n1 + n2])]; k = 2 * n1 + 2 * n2; C += [("mi av", q[k:k + 5]), ("mi ar", q[k + 5:k + 10]), ("ba av", q[k + 10:k + 16]), ("ba ar", q[k + 16:])]; M = releve(p)
    for t, a, L in (("av", None, ("av", "mi av", "ba av")), ("ar", None, ("ar", "mi ar", "ba ar"))):
        D = dict(C); a = D[t][:, 2].mean(); S = [(n, segments(v, tt, (0, 0, a), (1, 0, 0), (0, 1, 0))) for n, g, m, v, tt in V]; y = np.linspace(-17.6, 8.2, 60); lim = np.c_[F.x_escalier(y, np.full(60, a)), y]
        A = F.applique(E0, np.array([[p[0], p[1], 8.05 if t == "av" else -8.05]]))[0, :2]; c = [(A[0] + .42 * np.cos(s), A[1] + .42 * np.sin(s)) for s in np.linspace(0, 6.28, 24)]; P, f = (AV, 8.05) if t == "av" else (AR, -8.05); dep = F.applique(E0, h(P, f))[:, :2]
        trace(S, "x_%s_%s.png" % (nom, t), (15, -20, 29, 9), 52, "%s a = %.1f" % (t, a), [(D[L[0]][:, :2], (220, 0, 0), True), (D[L[1]][:, :2], (230, 120, 0), True), (D[L[2]][:, :2], (200, 0, 200), True), (lim, (0, 160, 0), False), (c, (0, 0, 0), True), (dep, (0, 0, 0), True)])
    a = [Image.open(T_ + "x_%s_%s.png" % (nom, t)) for t in ("av", "ar")]; im = Image.new("RGB", (a[0].width * 2, a[0].height)); im.paste(a[0], (0, 0)); im.paste(a[1], (a[0].width, 0)); im.save(T_ + "x_%s.png" % nom)
montre([-1.2, .72, 5.4, -.8, 139], "a")
