import sys; sys.argv = ["x"]
from prise import *
px = lambda x, y: (X0 + x / k, Y0 + y / k)
def peau(uv):
    d = cam.rayon([uv])[0]; s = np.linspace(60, 160, 5000); Q = cam.pos + s[:, None] * d; best = None
    for q in Q[::5]:
        x, y, a = q
        if -24.6 < y < -12 and -73.2 < a < -64:
            P = K.CAPOT.point(K.CAPOT.flanc([(a, y)]))[0]
            if q[0] < P[0]: return q, d
    return None, d
for n, p in dict(tampon_d=(830, 1090), trait_blanc=(835, 1225), chargeur=(390, 400), rouge2=(395, 330), brillant_g=(270, 430), bas_g=(245, 910), bride_g=(545, 150), bride_d=(730, 270), col_olive=(610, 320), bord_d=(745, 500), bord_g=(195, 500)).items():
    q, d = peau(px(*p)); print(n, None if q is None else (np.round(q, 2).tolist(), "a 1.5 in dedans", np.round(q + 1.5 * d, 2).tolist(), "a 2.5", np.round(q + 2.5 * d, 2).tolist()), "" if q is not None else np.round(cam.sur_plan([px(*p)], 0, 17.0), 2).tolist())
print("U_BAS %.3f U_HAUT %.3f U_LOQ %.3f" % (K.U_BAS, K.U_HAUT, K.U_LOQ)); r = lambda v: np.round(v, 2).tolist()
for u in np.linspace(K.U_BAS, K.U_HAUT, 6): print("u %.2f" % u, r(K.CAPOT.point([(u, -69.3)])[0]), "n", r(K.CAPOT.normale([(u, -69.3)])[0]))
