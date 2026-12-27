"""braque.py <npz> <sortie> <deg> : tourne la profondeur gauche et ce qu'elle porte autour de son axe, pour les controles de vue sans Blender"""
import sys, numpy as np, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "fuselage")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "factice"))
import mouv_fus_empennage as MO
Z = dict(np.load(sys.argv[1])); no = [str(x).split("|")[0] for x in Z["noms"]]; c = lambda t: np.array([t, float(MO.milieu_plan(t, MO.axe_prof(t))), float(MO.axe_prof(t))]) if hasattr(MO, "milieu_plan") else None
A, B = c(40.0), c(90.0); u = (B - A) / np.linalg.norm(B - A); t = math.radians(float(sys.argv[3])); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
G = [i for i, n in enumerate(no) if any(k in n for k in ("PROFONDEUR_G", "BOUDIN_CORNE_G", "TAB_GAUCHE", "GUIGNOL_G", "BIELLETTES_G", "PERDITANCE_G"))]; m = np.isin(Z["K"], G); Z["P"] = Z["P"].astype(float); Z["P"][m] = (Z["P"][m] - A) @ R.T + A; Z["N"] = Z["N"].astype(float); Z["N"][m] = Z["N"][m] @ R.T; np.savez(sys.argv[2], **Z); print([no[i] for i in G])
