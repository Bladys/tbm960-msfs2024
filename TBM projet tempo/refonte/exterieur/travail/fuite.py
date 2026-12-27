"""fuite.py : pour chaque triangle, combien de rayons partis de sa face visible atteignent le dehors (0 = personne ne peut le voir du dehors). Etat ferme puis tout ouvert."""
from rendu import *
import time, pickle
MOD = ["FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "HELICE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT", "MOTEUR", "COCKPIT"]; CIB = ("FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE")
TOUT_OUVERT = dict(FUSELAGE=dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=3.33, TRAPPE_GPU=2.0, ISSUE_SECOURS=4.0, TRAPPE_OXYGENE=2.0), COCKPIT=dict(POR_013=5.33), CAPOT=dict(CAPOT_PORTE_G=3.33, CAPOT_PORTE_D=3.33), AILE_GAUCHE=dict(VOLET_G=11.33), AILE_DROITE=dict(VOLET_D=11.33))
def passe(nom, temps, n1, n2):
    t0 = time.time(); S = Scene(MOD, temps, livree=None, q=64, saute=("GPU_CABLE",)); vit = S.C == 2; g = ~vit; ids = np.flatnonzero(g); cib = np.array([p["module"] in CIB for p in S.pieces])[S.M]; dec = S.C == 1
    f = np.array([p["deux"] for p in S.pieces], np.uint8)[S.M].copy(); f |= (cib.astype(np.uint8) * 4); g2 = g & ~dec; ids = np.flatnonzero(g2); t = W + "tmp_f_%d" % os.getpid(); tri = S.P[g2]; open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); f[g2].tofile(t + ".drap"); print(nom, len(tri), "triangles,", int((f[g2] & 4 > 0).sum()), "cibles", round(time.time() - t0, 1), "s", flush=True)
    place = file_attente.prend("rayon", 2, 600)
    try: r = subprocess.run([EXE, "fuite", t + ".tri", t + ".drap", t + ".s", str(n1), str(n2), "3"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); print(r.stdout[-300:], r.stderr[-300:], flush=True); R = np.fromfile(t + ".s", np.uint16).reshape(-1, 2)
    finally:
        file_attente.rend(place)
        for e in (".tri", ".drap", ".s"):
            if os.path.exists(t + e): os.remove(t + e)
    k = np.full((len(S.M), 2), 65535, np.int32); k[ids] = R; pickle.dump(dict(k=k, M=S.M, A=S.A, pieces=[(p["module"], p["noeud"], p["mat"]) for p in S.pieces], n=(n1, n2), P=S.P.astype(np.float32), G=S.G.astype(np.float32), C=S.C, dens=S.dens), open(W + "fuite_%s.pkl" % nom, "wb")); print(nom, round(time.time() - t0, 1), "s", flush=True)
if __name__ == "__main__":
    for e in sys.argv[1:]: passe(e, FERME if e == "ferme" else TOUT_OUVERT, 32, 160)
