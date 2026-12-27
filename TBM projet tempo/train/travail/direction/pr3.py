from profil_rev import *
import pr1 as _p
YL, zb = K.DIR_LIAISON["y"], K.DIR_ARBRE["z"] + K.DIR_LIAISON["bras"]
def y_ligne(q, e, h, x):
    a = proj(np.array([[-9, YL + e, zb + h], [9, YL + e, zb + h]]), q); t = (x - a[0, 0]) / (a[1, 0] - a[0, 0]); return a[0, 1] + t * (a[1, 1] - a[0, 1])
def res(p, det=False):
    q, (e, ec, h, hf, he) = p[:6], p[6:11]; T = []
    a = proj(np.array([[7.2, YL + e, zb], [-7.2, YL + e, zb]]), q); T += list((a - [[37.9, 358.2], [904.6, 358]]).ravel())
    T += [y_ligne(q, 0, 0, 170) - 351.2, y_ligne(q, 0, 0, 775) - 351]
    T += [y_ligne(q, ec, h, 80) - 334, y_ligne(q, ec, h, 860) - 334.7, y_ligne(q, ec, -h, 80) - 378.3, y_ligne(q, ec, -h, 860) - 377.6, y_ligne(q, -ec, h, 80) - 322.3, y_ligne(q, -ec, h, 860) - 323.3]
    T += [y_ligne(q, e, hf, 80) - 347, y_ligne(q, e, hf, 860) - 348, y_ligne(q, e, -hf, 80) - 371.5, y_ligne(q, e, -hf, 860) - 371]
    return np.array(T)
q0 = np.load(D + "pose_liaison.npz")["q"]
for e in (.40, .43, .46, .50):
    s = least_squares(lambda p: np.r_[res(np.r_[p[:6], e, p[6:]]), 2 * (p[6] - .30)], np.r_[q0, .29, .38, .2, 0], loss="soft_l1", f_scale=1.5)
    print("e %.2f cout %.2f ec %.3f h %.3f hf %.3f" % (e, s.cost, *s.x[6:9]), "camera", np.round(centre(s.x[:6]), 2), np.round(res(np.r_[s.x[:6], e, s.x[6:]]), 1).tolist())
    if e == .46: np.savez(D + "pose_liaison_b.npz", q=s.x[:6])
