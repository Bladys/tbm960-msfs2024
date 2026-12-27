from camera import *
import sys
c = charge("LVYd")
def x_porte(y): return S.flanc(np.array([y]), np.array([-83.0]), 1)[0, 0]
def plan(uv, d):          # plan de la porte (passe par les 4 coins) recule de d vers l'interieur
    V = S.flanc(np.array([7.8, -14.0, 7.8, -13.8]), np.array([-91, -90.6, -76, -75.6]), 1); n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n); n = n if n[0] > 0 else -n; return c.sur(uv, V.mean(0) - n * d, n)
P = dict(levre_av_int=(847, 330), levre_ar_int=(1029, 380), levre_haut_int=(930, 213), levre_bas_int=(930, 423.5), feu_g=(903, 210), feu_d=(946, 208), poussoir=(978, 192), tab_bord_av=(858, 252), tab_bord_ar=(976, 250), tab_mil=(920, 251))
for k, uv in P.items(): print("%-16s" % k, " | ".join("d=%.1f %s" % (d, np.round(plan(uv, d)[0], 1)) for d in (0, 1.0, 2.0, 4.0, 6.0)))
