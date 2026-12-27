import sys, json, numpy as np
sys.path[:0] = [".", "../src"]
import surface_fuselage as S, tolerie as T
from calque import calque, proj, rayon
from cab import rot, H
J = json.load(open("contours_ajustes.json"))
def contour(n, pas=.6):
    v = J[n]; V = np.array(v["sommets"] if isinstance(v, dict) else v[0], float); R = v["rayons"] if isinstance(v, dict) else v[1]
    C = T.arrondi([tuple(p) for p in V], list(R)); C = np.asarray(C); D = np.vstack([C, C[:1]]); out = []
    for p, q in zip(D[:-1], D[1:]):
        k = max(1, int(np.hypot(*(q - p)) / pas)); out += [p + (q - p) * i / k for i in range(k)]
    return np.array(out)
if __name__ == "__main__":
    print({k: (list(v.keys()) if isinstance(v, dict) else type(v)) for k, v in J.items()})
    C = contour("pilote"); V = contour("vitre_pilote"); X = S.flanc(C[:, 1], C[:, 0], 1, 0); G = S.flanc(V[:, 1], V[:, 0], 1, 0)
    A = H([(3.83, .65, -.72)])[0]; B = H([(3.86, .65, -1.02)])[0]; print("axe pilote", np.round(A, 2), np.round(B, 2), "peau ici", np.round(S.flanc(A[1], A[2], 1, 0), 2), np.round(S.flanc(B[1], B[2], 1, 0), 2))
    for ph, cadre, out in (("fhahf651", (1370, 930, 180, 380), "vues/p1.jpg"), ("n960dh", (1570, 1050, 200, 420), "vues/p2.jpg")):
        L = []
        for psi, c in ((117, "#ffff00"), (121, "#ff0000"), (125, "#00ff00")): L += [(rot(X, A, B, psi), c), (rot(G, A, B, psi), c)]
        calque(ph, L, cadre, out, taille=1500, gamma=1.3, ep=1)
    from PIL import Image
    a = [Image.open("vues/p%d.jpg" % i) for i in (1, 2)]; o = Image.new("RGB", (sum(i.size[0] for i in a), max(i.size[1] for i in a))); x = 0
    for i in a: o.paste(i, (x, 0)); x += i.size[0]
    o.save("vues/p12.jpg", quality=90); print(o.size)
