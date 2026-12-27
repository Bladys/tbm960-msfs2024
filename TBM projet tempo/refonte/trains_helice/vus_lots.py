# -*- coding: utf-8 -*-
"""vus.py par lots de moins d'une minute : python vus_lots.py quoi "nom" ; reprend la ou il s'est arrete. Ne garde que les triangles a moins de RAYON du centre de la zone."""
from vus import *
quoi, seul = sys.argv[1], sys.argv[2]; FIN = time.time() + float(sys.argv[3] if len(sys.argv) > 3 else 42); L, H = 900, 700; MESURE = dict(avant=("TRAIN",), gauche=("TRAIN_GAUCHE", "AILE_GAUCHE"), helice=("HELICE",))[quoi]; CENTRE = dict(avant=(0, -.6, -1.6), gauche=(1.6, -.6, -4.0), helice=(0, 0, 0))[quoi]
f = MOI + "travail/vus_%s_%s.npz" % (quoi, seul.replace(" ", "_"))
for nom, S, K in scenes(quoi):
    if nom != seul: continue
    S = [dict(s, V=s["V"][g]) for s in S for g in [np.linalg.norm(s["V"].mean(1) - CENTRE, axis=1) < 1.7] if g.any()]; tri = np.concatenate([s["V"] for s in S]); mo = np.concatenate([np.full(len(s["V"]), s["module"] in MESURE) for s in S])
    if os.path.exists(f): z = np.load(f); vu, dos, ou, i0 = z["vu"], z["dos"], z["ou"], int(z["fait"])
    else: vu = np.zeros(len(tri), int); dos = vu.copy(); ou = np.full(len(tri), -1); i0 = 0
    assert len(vu) == len(tri); i = i0; T0 = time.time()
    while i < len(K) and time.time() < FIN:
        k = K[i]; Y = lance2(tri, k, L, H, 1); q = Y[..., 0].astype(int); q = q[q >= 0]; N = np.cross(tri[q, 1] - tri[q, 0], tri[q, 2] - tri[q, 0]); de = (N * (tri[q, 0] - k[:3])).sum(1) > 0; vu += np.bincount(q[~de], minlength=len(tri)); b = np.bincount(q[de], minlength=len(tri)); ou[b > dos] = i; dos = np.maximum(dos, b); i += 1
    menage(); num, info = pieces(S); np.savez_compressed(f, vu=vu, dos=dos, ou=ou, fait=i, num=num, mo=mo, K=np.array(K), noeud=np.array([q[0][1] for q in info]), module=np.array([q[0][0] for q in info]), nb=np.array([q[1] for q in info]), lo=np.array([q[2] for q in info]), hi=np.array([q[3] for q in info]), mat=np.array([q[4] for q in info]))
    print("%s / %s : %d vues sur %d, %d triangles, %.1f s par vue" % (quoi, nom, i, len(K), len(tri), (time.time() - T0) / max(1, i - i0)), flush=True)
