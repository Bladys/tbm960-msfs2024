# -*- coding: utf-8 -*-
"""jamais_2.py <dossier> fuite|cameras|bilan [fils=3] : 1. fuite : depuis chaque triangle, combien de rayons sortent (tous les etats) ; 2. cameras : pixels vus par un joueur (sol) et par une camera libre (vol) ; 3. bilan par piece."""
import sys, os, json, subprocess, numpy as np
sys.dont_write_bytecode = True; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; EXE = T + "refonte/outils/vus.exe"; D, QUOI = sys.argv[1], sys.argv[2]; O = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a); FILS = O.get("fils", "3"); Z = np.load(D + "/pieces.npz"); ETATS = json.load(open(D + "/etats.json")); nt, vis, mien, nf = Z["nt"], Z["vis"], Z["mien"], int(Z["fus"]); n = len(vis); tout = n + nf; lab = np.repeat(np.arange(len(nt)), nt); noms = Z["noms"]
def lance(*a):
    p = subprocess.run([EXE, *a], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); assert p.returncode == 0, p.stderr + p.stdout; print("  ", p.stdout.strip().splitlines()[-1], flush=True)
def drapeaux(f, extra=None):
    d = np.zeros(tout, np.uint8); d[:n][mien] |= 4; d[:n][~vis & ~mien] |= 2                 # faces des autres pieces retirees par l'exporteur : elles n'arretent rien
    if extra is not None: d[:n] |= extra
    d.tofile(f)
if QUOI == "fuite":
    n1, n2 = int(O.get("n1", 64)), int(O.get("n2", 1500)); B = np.zeros(n); drapeaux(D + "/drap"); ou = np.full(n, -1)
    for k, e in enumerate(ETATS):
        lance("fuite", D + "/etat_%02d.tri" % k, D + "/drap", D + "/f.bin", str(n1), str(n2), FILS); R = np.fromfile(D + "/f.bin", np.uint16).reshape(-1, 2)[:n].astype(float); f = np.where(R[:, 0] > 0, R[:, 0] / n1, R[:, 1] / n2); g = f > B; B[g] = f[g]; ou[g] = k; print("etat", k, e, "jamais", int(((B == 0) & mien).sum()), flush=True)
    np.savez_compressed(D + "/fuite.npz", f=B, ou=ou)
if QUOI == "cameras":
    SOL = -1.372; rng = np.random.default_rng(4)
    def cam(o, v, g):
        o, v = np.array(o, float), np.array(v, float); a = v - o; a /= np.linalg.norm(a); r = np.cross(a, (0, 1.0, 0)); r /= np.linalg.norm(r); return np.r_[o, a, r, g]
    C = [np.array(c) for c in ((1.94, -.62, -4.09), (1.94, -.98, -4.12), (2.0, -1.2, -4.13), (1.5, -.45, -4.1))]; K = {}
    sol = [cam(c + np.array((d * np.sin(a), 0, d * np.cos(a))) * (1, 0, 1) + (0, SOL + h - c[1], 0), c, min(.75, .55 / d)) for c in C for d, hs in ((.55, (.12, .35, .7)), (.9, (.15, .45, .85)), (1.6, (.3, .8, 1.3, 1.75)), (3.0, (.5, 1.1, 1.7))) for h in hs for a in rng.uniform(0, 2 * np.pi) + np.arange(10) * 2 * np.pi / 10]
    vol = [cam(np.array((1.6, -.5, -4.1)) + d * np.array((np.cos(b) * np.sin(a), -np.sin(b), np.cos(b) * np.cos(a))), (1.6 + .35 * np.sin(q), -.5, -4.1), min(.8, .75 / d)) for q, d in enumerate((.7, 1.1, 2.0, 4.0)) for b in (.15, .5, .95, 1.4) for a in rng.uniform(0, 2 * np.pi) + np.arange(9) * 2 * np.pi / 9]
    dehors = lambda L: [k for k in L if not (k[1] > -.55 and .6 < k[0] < 6 and -5.0 < k[2] < -3.3) and not (abs(k[0]) < .72 and k[1] > -.78) and k[1] > -60]      # ni dans l'aile, ni dans le fuselage
    sol, vol = dehors(sol), dehors(vol); print(len(sol), "points au sol,", len(vol), "en vol"); px = np.zeros((len(ETATS), n), np.int64); drapeaux(D + "/drapc", (np.where(~vis, 2, 0)).astype(np.uint8)); cote = O.get("cote", "700")
    for k, e in enumerate(ETATS):
        L = (sol + vol if not e or "volet" in e else sol) if "train" not in e else vol; open(D + "/cam", "wb").write(np.int32(len(L)).tobytes() + np.array(L, np.float32).tobytes()); lance("vues", D + "/etat_%02d.tri" % k, D + "/drapc", D + "/v.bin", D + "/cam", cote, FILS); px[k] = np.fromfile(D + "/v.bin", np.int32)[:n]; print("etat", k, e, flush=True)
    np.savez_compressed(D + "/cameras.npz", px=px)
if QUOI == "bilan":
    f = np.load(D + "/fuite.npz")["f"]; px = np.load(D + "/cameras.npz")["px"].sum(0) if os.path.exists(D + "/cameras.npz") else np.ones(n); s = float(O.get("seuil", .002)); S = []
    for i in np.unique(lab[mien]):
        g = lab == i; v = vis[g]; S.append((noms[i], int(g.sum()), int(v.sum()), int((v & (f[g] == 0)).sum()), int((v & (f[g] < s)).sum()), int((v & (px[g] == 0)).sum()), int((v & (px[g] == 0) & (f[g] < .01)).sum()), int((~v & (f[g] > s)).sum()), float(f[g][~v].max()) if (~v).any() else 0))
    S.sort(key=lambda r: -r[2]); print("%-28s construits exportes jamais<%.2f%% sans pixel  (et <1%%)  retires a tort, pire fuite" % ("piece", 100 * s)); [print("%-28s %6d %6d %6d %6d %6d %6d %6d  %.3f" % r) for r in S]; print("%-28s %6d %6d %6d %6d %6d %6d %6d" % ("TOTAL", *(sum(r[k] for r in S) for k in range(1, 8))))
