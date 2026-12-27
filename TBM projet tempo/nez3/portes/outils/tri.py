from mes import *
R5 = 523.636
def ray(im, P):
    C, D = rayon(im, P); return C, D
def tri(obs):
    """obs : {image: (x, y)} -> point 3D (repere du modele), ecart de reprojection en px"""
    A, b = np.zeros((3, 3)), np.zeros(3)
    for im, p in obs.items():
        C, D = rayon(im, [p]); D = D[0]; M = np.eye(3) - np.outer(D, D); A += M; b += M @ C
    X = np.linalg.solve(A, b); X = rv(X)[0]; e = {im: round(float(np.linalg.norm(proj(im, X)[0, :2] - np.array(p))), 1) for im, p in obs.items()}; return X, e
def droite(obs, u):
    """droite de direction u (repere du modele) vue en un pixel par image : point a s=50"""
    uv = np.array([u[0], u[1], u[2] * 1.03413]); uv /= np.linalg.norm(uv); A, b = [], []
    for im, P in obs.items():
        C, D = rayon(im, P if isinstance(P, list) else [P])
        for d in D:
            n = np.cross(uv, d); n /= np.linalg.norm(n); A.append(n); b.append(n @ C)
    A, b = np.array(A), np.array(b); a0 = 1.03413 * (A_S - 50) + 1.280; X, res, _, _ = np.linalg.lstsq(np.vstack([A, [0, 0, 1.0]]), np.r_[b, a0], rcond=None); r = A @ X - b; return rv(X)[0], r
def zz(x0, y0, k): return lambda *P: [(x0 + a / k, y0 + b / k) for a, b in P]
K_ = 1900 / 430; z906 = zz(725, 310, K_); z873 = zz(390, 320, K_); z865 = zz(430, 275, 1900 / 722); z874 = zz(625, 305, K_)
