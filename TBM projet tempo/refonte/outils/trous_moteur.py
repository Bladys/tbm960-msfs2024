# -*- coding: utf-8 -*-
"""Les faces retirees du moteur et du capot laissent-elles un trou visible ? Photos simulees NEUVES (pas celles qui ont servi au calcul), de tout pres du capot ouvert, des deux cotes, par dessous, a d'autres ouvertures de portes : chaque pixel dit s'il tombe sur une face retiree.
blender -b --factory-startup --python refonte/outils/trous_moteur.py -- <dossier de moteur1.blend> [nombre de photos par etat] [rapport.json]          code de sortie 5 au-dela de 5 pixels sur 100 000"""
import sys, os, json, time
sys.dont_write_bytecode = True
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "avion", "src"); sys.path.insert(0, S)
import bpy
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; D = A[0]; NB = int(A[1]) if len(A) > 1 else 40; T0 = time.time(); COTE = 640
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "moteur1.blend"))
import faces_moteur as FM, articulations as AR
from coques_moteur import lance
O = {o.name: o for o in bpy.data.objects if o.type == "MESH" and "groupe" in o and len(o.data.polygons)}; G = FM.geometrie(list(O.values())); art = AR.liste(bpy.context.scene["portes"]); noms = list(G); h = np.random.default_rng(int(os.environ.get("GRAINE", "977")))
par = lambda f: np.repeat([f(O[n]) for n in noms], [len(G[n][1]) for n in noms]); capot = par(lambda o: o["groupe"] == "CAPOT"); toujours = par(lambda o: o.name in FM.OUVERTURES + ["ARBRE_HELICE", "GRILLE_ENTREE"]); sans = par(lambda o: o.name in FM.SANS_ARRET); deux = par(lambda o: o.name == "GRILLE_ENTREE")
vue = np.concatenate([FM.lit(O[n], "vue", 1)[G[n][2]] for n in noms]); puits = np.concatenate([FM.lit(O[n], "puits", 0)[G[n][2]] for n in noms]); F = FM.fond(G)
cote_ = lambda n: np.stack([h.choice((-1, 1), n) * h.uniform(.55, 1.6, n), h.uniform(-.3, 2.3, n), h.uniform(-1.05, 1.0, n)], 1); bas = lambda n: np.stack([h.uniform(-.7, .7, n), h.uniform(-.4, 2.0, n), h.uniform(-1.08, -.70, n)], 1); nez = lambda n: np.stack([h.uniform(-.45, .45, n), np.full(n, -.60), h.uniform(-.8, 0, n)], 1)
ETATS = [("deux portes ouvertes", (100, 100), 0, cote_), ("gauche ouverte", (100, 0), 0, cote_), ("droite ouverte", (0, 100), 0, cote_), ("a mi-course", (50, 50), 0, cote_), ("a un quart", (25, 25), 0, cote_), ("a peine ouvertes", (9, 9), 0, cote_), ("ouvertes, d'en dessous", (100, 100), 0, bas), ("fermees, sans compartiment, dessous", (0, 0), 1, bas), ("fermees, par la prise d'air", (0, 0), 1, nez), ("fermees, par le puits", (0, 0), 2, bas)]
tot, ret, qui, R = 0, 0, {}, []
for nom, i, mode, ou in ETATS:
    X = np.concatenate([(lambda M: (G[n][0] @ M[:3, :3].T + M[:3, 3])[G[n][1]])(FM.pose(O[n], art, i)) for n in noms] + [F]).astype(np.float32); m = np.r_[capot | toujours if mode == 1 else np.ones(len(capot), bool), np.ones(len(F), bool)]
    parti = (vue == 0) if mode < 2 else np.where(capot | toujours, vue == 0, puits == 0); d = np.r_[np.where(parti, 8, 0) | np.where(sans, 2, 0) | np.where(deux, 1, 0), np.ones(len(F), int)].astype(np.uint8)
    z, _, t = lance("vues", X[m], d[m], D, COTE, cameras=FM.appareils(ou(NB), h), fils=6, nom="trous"); c = np.zeros(len(m), np.int64); c[m] = np.frombuffer(z, np.int32); c = c[:len(capot)]; a, b = int(c.sum()), int(c[parti].sum()); tot += a; ret += b; R.append(dict(etat=nom, pixels=a, sur_retire=b)); print("%-36s %9d pixels sur l'avion, %5d sur une face retiree (%.1f sur 100 000)" % (nom, a, b, 1e5 * b / max(1, a)), flush=True)
    k = 0
    for n in noms:
        e = c[k:k + len(G[n][1])]; p = parti[k:k + len(G[n][1])]; k += len(e); s = int(e[p].sum())
        if s: qui[n] = qui.get(n, 0) + s
print("trous : %d pixels sur %d (%.2f sur 100 000) ; pieces %s ; %.0f s" % (ret, tot, 1e5 * ret / max(1, tot), sorted(qui.items(), key=lambda x: -x[1])[:10], time.time() - T0))
if len(A) > 2: json.dump(dict(etats=R, pieces=qui, pour_cent_mille=1e5 * ret / max(1, tot)), open(A[2], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
sys.stdout.flush(); os._exit(5 if 1e5 * ret / max(1, tot) > 5 else 0)
