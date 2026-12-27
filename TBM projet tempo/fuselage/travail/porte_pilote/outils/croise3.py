"""croisement de courbes entre t980, ho et dh (cameras ramenees dans le repere ferme de la porte)"""
from pts25 import *
_Z = {z: np.load("c%s.npz" % z) for z in ("ho", "dh")}
def pcam(c, P):
    P = np.atleast_2d(P)
    if c == "980": return np.asarray(p980(P)).reshape(-1, 2)
    if c == "330": return np.asarray(N3.p330(P)).reshape(-1, 2)
    z = _Z[c]; X = (P - z["pos"]) @ z["R"].T; return np.stack([z["cx"] + z["f"] * X[:, 0] / X[:, 2], z["cy"] + z["f"] * X[:, 1] / X[:, 2]], 1)
def rcam(c, px):
    if c in ("980", "330"): return ray2(c, px)
    z = _Z[c]; v = np.array([(px[0] - z["cx"]) / z["f"], (px[1] - z["cy"]) / z["f"], 1.0]) @ z["R"]; return np.array(z["pos"], float), v / np.linalg.norm(v)
def ligne_t(c, px, dmax=-.3, dmin=-6):
    """points du rayon qui sont dans l'epaisseur de la porte"""
    o, r = rcam(c, px); L = float(np.linalg.norm(np.array([22, 10, -130.]) - o)); t = np.arange(L - 35, L + 35, .02); P = o + t[:, None] * r; R = REL(P); ok = (R[2] < dmax) & (R[2] > dmin) & (np.abs(R[3]) < 5) & (P[:, 0] > 14.2) & (P[:, 0] < 27); return P[ok], R[:, ok]
def croise(cA, LA, cB, LB, nom=""):
    LB = np.array(LB, float); a, b = LB[:-1], LB[1:]; D = b - a; S = []
    for px in LA:
        P, R = ligne_t(cA, px)
        if not len(P): continue
        q = pcam(cB, P); u = np.clip(((q[:, None] - a) * D).sum(2) / (D ** 2).sum(1), 0, 1); e = np.linalg.norm(q[:, None] - (a + u[..., None] * D), axis=2).min(1); i = e.argmin()
        if e[i] < 2.0: S.append((s_ex(P[i]), R[3, i], R[2, i], R[4, i], *P[i])); print("%s %s %-14s : s %6.2f e %5.2f d %5.2f w %5.2f H (%.2f %.2f %.2f)" % (nom, cA + "/" + cB, px, *S[-1]))
    return np.array(S)
T_C = [(265.7,42.4),(298.7,47.3),(340,54),(373,59.7),(397.7,65),(414.2,70.4),(426.6,78.7),(437,92),(443,104.3),(448,120.8),(453.4,145.5),(459.6,174.4),(467.9,203.3),(479.4,236.3),(482.4,248),(494.8,279),(509,312),(519.5,345),(532,372),(542,394.7),(552.5,415),(557.5,434),(562.8,454.5),(569,483),(572,500)]
H_C = [(446,180.5),(462.7,183),(472.6,193),(475,206),(473.6,226),(472,259),(471,282),(474,305.5),(479,338.6),(484,365),(494,408),(501,430),(508,463),(514.6,489.5),(518,506),(520,529),(522,552),(524.5,579),(528,615),(531,648),(533.4,674.7),(539,694.5),(542.7,710)]
D_C = [(385.4,201.5),(398.6,201.5),(406,206.5),(407,216),(402,233),(395,253),(387,279),(379,302),(373,322),(367,352),(361.6,378),(358,405),(355.6,428),(356,446.5),(350,463),(342.7,483),(337.8,502.7),(335.5,522.6),(336,542),(339.4,569),(344.4,595),(349,628),(355,661.5),(361,688),(364,704.5)]
T_R = [(228,60),(220,68),(212,80),(205,94),(200,105),(195,122),(191,140),(187,158)]
H_R = [(303.7,293),(330,268),(356,243),(380,222.8),(399.8,206.3),(423,195.7),(446,190.4),(459.4,191.4),(467.6,196.4)]
D_R = [(403.7,209),(388,217),(366.8,235),(345.8,256),(324.7,277.4),(303.7,295.8),(288,314)]
if __name__ == "__main__":
    croise("ho", H_C[2:], "980", T_C, "crete avant"); print(); croise("dh", D_C[2:], "980", T_C, "crete avant"); print(); croise("ho", H_C[2:], "dh", D_C, "crete avant"); print()
    croise("980", T_R, "ho", H_R, "crete arriere"); croise("980", T_R, "dh", D_R, "crete arriere"); croise("ho", H_R, "dh", D_R, "crete arriere")
