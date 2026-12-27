from camgh import *
Z = np.load("corps.npz"); V = Z["CORPS_FUT|V"]; t_ = V @ np.asarray(K.H2T)[:3, :3].T + np.asarray(K.H2T)[:3, 3]; u = pj(V)
for n, m in (("grande oreille", (t_[:, 0] > -2.8) & (t_[:, 0] < -1.7) & (t_[:, 1] > 20.5) & (t_[:, 1] < 23.6) & (t_[:, 2] > .8)), ("petite oreille", (t_[:, 0] > .5) & (t_[:, 0] < 1.4) & (t_[:, 1] > 21) & (t_[:, 1] < 23.6) & (t_[:, 2] > 1.8))):
    i = np.where(m)[0]; j = i[np.argmin(u[i, 1])]; print(n, "sommet le plus haut dans l'image", np.round(u[j], 1), "T", np.round(t_[j], 2)); j = i[np.argmax(u[i, 1])]; print("   le plus bas", np.round(u[j], 1), "T", np.round(t_[j], 2))
Vc = Z["CORPS_AXE_CHROME|V"]; tc = Vc @ np.asarray(K.H2T)[:3, :3].T + np.asarray(K.H2T)[:3, 3]; r = np.hypot(tc[:, 1] - 21.95, tc[:, 2] - 2.55)
for a, b in ((-4.8, -4.2), (-4.2, -3.2), (-1.5, .4), (1, 1.42)): m = (tc[:, 0] > a) & (tc[:, 0] < b); print("axe chrome X", a, b, "rayon", np.round((r[m].min(), r[m].max()), 3) if m.any() else None, "v", np.round((pj(Vc[m])[:, 1].min(), pj(Vc[m])[:, 1].max()), 1) if m.any() else None)
