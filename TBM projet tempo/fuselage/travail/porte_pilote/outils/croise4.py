from croise3 import *
TD = [(319.3,162.9),(327.6,178.5),(344,211.5),(360.6,248.7),(376.3,285.8),(470,464.9),(482.4,487.6),(496.7,506.7)]
TG = [(313,161),(323.4,180.6),(337.9,211.5),(354.4,248.7),(370.9,289)]
HD = [(328.4,306.3),(337.9,351),(351,416.8),(369.5,480),(393,540.5),(414,588),(421,619.5),(419.5,656),(411.6,693),(401,730)]
HG = [(320.5,303.7),(332.6,361.6),(356,445.8),(382.6,519.5),(406,593),(409,630),(403.7,677),(390.5,730)]
TA = [(253,131),(298.7,138),(340,140.6),(381,142),(401.8,145.5),(416,158),(424.5,178.5),(432.8,207),(443,236),(455.5,277.5)]
HA_ = [(327,288),(356,280),(393,269.5),(430,261.6),(446,268),(452,288),(452.6,340.5),(452,382.6),(467,461.6),(480,530),(498,588),(506,619.5)]
def sv(P): r = REL(np.atleast_2d(P)); return [float(Q.LV0[((g - Q.CV0) ** 2).sum(1).argmin()]) for g in r[:2].T]
def dens(L, pas=12): L = np.array(L, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; u = np.arange(0, t[-1], pas); return [(float(np.interp(v, t, L[:, 0])), float(np.interp(v, t, L[:, 1]))) for v in u]
for nom, a, b in (("noir / paroi", TD, HD), ("verre / noir", TG, HG), ("arete face / paroi", TA, HA_)):
    print(nom); S = []
    for px in dens(a, 18): 
        P, R = ligne_t("980", px, -.05, -4.5)
        if not len(P): continue
        q = pcam("ho", P); LB = np.array(b, float); A, B = LB[:-1], LB[1:]; D = B - A; u = np.clip(((q[:, None] - A) * D).sum(2) / (D ** 2).sum(1), 0, 1); e = np.linalg.norm(q[:, None] - (A + u[..., None] * D), axis=2).min(1); i = e.argmin()
        print("   px %s ecart %.1f : s_v %.1f w %.2f d %.2f H %s" % (np.round(px), e[i], sv(P[i])[0], R[4, i], R[2, i], P[i].round(2)))
# ou tombent la levre et le joint de vitrage dans chaque vue
print("lignes du modele, pan oblique : px dans 980 et ho")
for s in (46, 50, 54, 58, 62):
    q = np.array([np.interp(s, Q.LV0, np.r_[Q.CV0[:, k], Q.CV0[:1, k]]) for k in (0, 1)]); W0 = T._dehors(Q.CV0); w = np.array([np.interp(s, Q.LV0, np.r_[W0[:, k], W0[:1, k]]) for k in (0, 1)]); w /= np.linalg.norm(w)
    for n, e, d in (("levre vitrage", -.35, -.65), ("bord", -.04, -.33), ("cible", .15, -.65)): P = K.point((q + e * w)[None], d); print("   s_v %d %-14s 980 %s ho %s dh %s" % (s, n, *(pcam(c, P)[0].round(1).tolist() for c in ("980", "ho", "dh"))))
