import pickle, os, numpy as np
np.set_printoptions(precision=1, suppress=True); D = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "brut.pkl"), "rb")); O = D["objets"]; rep = {k: np.array(r["monde"]) for k, r in D["reperes"].items()}
J1, J2, W = rep["JOINT_01 | Window ball"][:3, 3], rep["JOINT_02 | Tablet angle"][:3, 3], rep["M_WINDOW | contact plane"]; a = (J2 - J1) / np.linalg.norm(J2 - J1); n = -W[:3, 1]
print("bras vers normale de la vitre : %.1f deg ; bras vers axe du berceau : %.1f deg" % (np.degrees(np.arccos(a @ n)), np.degrees(np.arccos(a @ [0, -1, 0]))))
for j, noms, ax, nom in ((J1, [k for k in O if k.startswith(("M_Window end", "M_Base", "M_Arm | split", "M_Arm | internal", "M_Bridge | pivot"))], -n, "axe = du centre de la boule vers la vitre"), (J2, [k for k in O if k.startswith(("M_Cradle", "M_Arm | split", "M_Tray | quick release plate"))], np.array([0, -1., 0]), "axe = du centre de la boule vers la tablette")):
    print("==", nom)
    for k in noms:
        M = np.array(O[k]["monde"]); V = np.array(O[k]["normal"]["v"]) @ M[:3, :3].T + M[:3, 3] - j; r = np.linalg.norm(V, axis=1); t = np.degrees(np.arccos(np.clip(V @ ax / np.maximum(r, 1e-9), -1, 1))); h = V @ ax; q = np.linalg.norm(V - h[:, None] * ax, axis=1)
        pr = max(((np.linalg.norm(np.cross(V[i] - V.mean(0), V[0] - V.mean(0))), i) for i in range(len(V))))[1]
        print("%-32s rayon %5.1f a %5.1f mm | angle depuis l'axe %5.1f a %5.1f | le long de l'axe %6.1f a %6.1f | ecart a l'axe %5.1f a %5.1f" % (k, r.min() * 1e3, r.max() * 1e3, t.min(), t.max(), h.min() * 1e3, h.max() * 1e3, q.min() * 1e3, q.max() * 1e3))
E = rep["M_EXTENSION | locking bar"]
for k in O:
    if O[k]["parent"] in ("M_EXTENSION | locking bar", "JOINT_03 | Clamp knob"):
        M = np.linalg.inv(E) @ np.array(O[k]["monde"]); V = np.array(O[k]["normal"]["v"]) @ M[:3, :3].T + M[:3, 3]; print("%-34s local bras x %6.1f..%6.1f y %6.1f..%6.1f z %6.1f..%6.1f" % (k, *np.c_[V.min(0), V.max(0)].reshape(-1) * 1e3))
print("rotules dans le repere du bras :", (np.linalg.inv(E) @ np.r_[J1, 1])[:3] * 1e3, (np.linalg.inv(E) @ np.r_[J2, 1])[:3] * 1e3)
