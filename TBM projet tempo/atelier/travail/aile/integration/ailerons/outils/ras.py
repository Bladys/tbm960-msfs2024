# l'aileron et le compensateur au neutre contre le profil : depassement (mm) hors de la peau et ecart des sommets de la peau ; bord de fuite ; <FD> <npz>
import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G
D = np.load(sys.argv[2])
for n in ("AILERON_CORPS_G", "AILERON_CORPS_D", "TAB_CORPS", "SPOILER_PLAQUE", "AILE_EXTRADOS", "AILE_INTRADOS"):
    if n + "|v" not in D: print(n, "absent"); continue
    M = D[n + "|m"][0]; v = D[n + "|v"] @ M[:3, :3].T + M[:3, 3]; T = v[D[n + "|t"]]; nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(nr, axis=1); nr = nr / np.maximum(L, 1e-9)[:, None]; c = T.mean(1)
    h = (v[:, 1] - G.y_haut(v[:, 0], v[:, 2])) * 25.4; b = (G.y_bas(v[:, 0], v[:, 2]) - v[:, 1]) * 25.4; ph, pb = abs(h) < .3, abs(b) < .3
    print("%-16s sommets %5d ; plus haut que l'extrados %+.3f mm (x %.2f, a %.2f) ; plus bas que l'intrados %+.3f mm (x %.2f, a %.2f) ; sur l'extrados %d, ecart max %.4f ; sur l'intrados %d, ecart max %.4f" % (n, len(v), h.max(), *v[h.argmax()][[0, 2]], b.max(), *v[b.argmax()][[0, 2]], ph.sum(), abs(h[ph]).max() if ph.any() else 0, pb.sum(), abs(b[pb]).max() if pb.any() else 0))
