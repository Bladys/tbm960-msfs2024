"""direction du soleil dans user_1.png : on cherche celle dont l'ombre portee au sol recouvre l'ombre de la photo"""
from cam import *
from scipy.ndimage import binary_dilation, binary_closing, binary_erosion
p = np.load(W + "cam1b.npy"); S = Scene(TOUT, OUVERT)
for nom, (u, v), x in (("roue avant", (338, 676), 0.), ("roue gauche", (762, 735), 1.94)): d = rayon(p, u, v); k = (x - p[0]) / d[0]; print(nom, (p[:3] + d * k).round(3))
# plan du sol passant par les deux contacts, horizontal d'un bord a l'autre
def contact(u, v, x): d = rayon(p, u, v); return p[:3] + d * (x - p[0]) / d[0]
a_, b_ = contact(338, 676, 0.), contact(762, 735, 1.94); pente = (a_[1] - b_[1]) / (a_[2] - b_[2]); n = np.array([0, 1, -pente]); n /= np.linalg.norm(n); print("pente du sol (deg)", np.degrees(np.arctan(pente)).round(2)); sol = b_
np.save(W + "sol.npy", np.r_[sol, n])
f = .25; im = np.asarray(Image.open(REF + "user_1.png").convert("RGB").resize((500, 220), Image.BOX)).astype(float)
r, g, b = im[..., 0], im[..., 1], im[..., 2]; sombre = (r + g + b) / 3 < 92; sombre &= (b >= r - 2)
# zone de sol seulement : sous l'avion
Xs = np.array([[-6., 0], [6, 0]]); I, u_, v_, Z = S.lance(S.C == 0, camera(p[:3], *[base(p)[i] for i in (0, 1)], 879 / 2 / p[6]), 2, 2) if False else (None,) * 4
av, Q, Zz = zone(S, p, (0, 0, 2000, 879), .25, None, mode="piece"); avion = binary_dilation(Q >= 0, iterations=2); yy, xx = np.mgrid[0:Q.shape[0], 0:Q.shape[1]]
zone_sol = (yy > 150) & ~avion; M = sombre[:Q.shape[0], :Q.shape[1]] & zone_sol; Image.fromarray((M * 255).astype(np.uint8)).resize((1000, 440)).save(W + "ombre_photo.png")
rng = np.random.default_rng(0); g_ = S.C == 0; A = S.A * g_; t = rng.choice(len(A), 150000, p=A / A.sum()); w = rng.dirichlet((1, 1, 1), len(t)); Pp = np.einsum("pk,pkc->pc", w, S.P[t])
def masque(az, el):
    s = np.array([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)]); k = ((sol - Pp) @ n) / (-(s @ n)); q = Pp - s * k[:, None]; q = q[k > 0]; uv = proj(p, q) * .25; m = np.zeros(M.shape, bool); i = (uv[:, 0] >= 0) & (uv[:, 0] < m.shape[1]) & (uv[:, 1] >= 0) & (uv[:, 1] < m.shape[0]); m[uv[i, 1].astype(int), uv[i, 0].astype(int)] = True; return binary_closing(m, iterations=1) & zone_sol
best = []
for az in range(0, 360, 6):
    for el in range(16, 84, 6):
        m = masque(np.radians(az), np.radians(el)); best.append(((m & M).sum() / max((m | M).sum(), 1), az, el))
best.sort(reverse=True); print(best[:4]); _, az0, el0 = best[0]; best = []
for az in np.arange(az0 - 6, az0 + 6.1, 1):
    for el in np.arange(el0 - 6, el0 + 6.1, 1): m = masque(np.radians(az), np.radians(el)); best.append(((m & M).sum() / max((m | M).sum(), 1), az, el))
best.sort(reverse=True); print(best[:4]); _, az, el = best[0]; az, el = np.radians(az), np.radians(el); s = np.array([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)]); print("vers le soleil", s.round(3)); np.save(W + "soleil.npy", s)
m = masque(az, el); o = np.stack([M * 255, m * 255, M * 0], 2).astype(np.uint8); Image.fromarray(o).resize((1000, 440)).save(W + "ombre_deux.png")
