# -*- coding: utf-8 -*-
"""Combien de triangles par piece, et combien ne se voient jamais (ou presque) ? Meme lanceur que vues_moteur.py (vus.exe), aile gauche seule, avion autour comme masque.
bl vus_aile.py <TBM960_AILES.blend ou ens1.blend> <sortie.json> [masque.npz] [n1=300] [n2=1500] [fils=4] [atlas=XYW] [avec=avion.blend]
Pour chaque piece : triangles, triangles jamais vus (aucun rayon ne sort, dans aucun etat), triangles a peine vus (moins de 0,4 % des rayons dans le meilleur etat). masque.npz : par piece, la meilleure part de rayons par face (float32)."""
import sys, os, subprocess, time, json
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); AT = os.path.join(ICI, "..", "..", "atelier"); os.environ.setdefault("FAMILLE", "aile"); sys.path.insert(0, os.path.join(AT, "commun"))
import chemin, famille as FA
import bpy
import numpy as np
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A if "=" in a); P_ = [a for a in A if "=" not in a]; T0 = time.time(); IN = .0254; n1, n2 = int(O.get("n1", 300)), int(O.get("n2", 1500))
bpy.ops.wm.open_mainfile(filepath=P_[0]); SRC = {o.name: o for o in bpy.data.objects if o.type == "MESH" and "os" in o and o.get("cote", "") in ("", O.get("cote", "g")) and len(o.data.polygons)}


def lis(col, prop, k, t=np.float32):
    a = np.zeros(len(col) * k, t); col.foreach_get(prop, a); return a.reshape(-1, k) if k > 1 else a


P = {}
for n, o in SRC.items():
    me = o.data; me.calc_loop_triangles(); c = lis(me.vertices, "co", 3).astype(float) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; P[n] = (np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, lis(me.loop_triangles, "vertices", 3, np.int32), lis(me.loop_triangles, "polygon_index", 1, np.int32), len(me.polygons))
MAS = []                                                                       # avion autour : masque seul, repere H en pouces
if O.get("avec"):
    with bpy.data.libraries.load(O["avec"], link=False) as (src, dst): dst.objects = [n for n in src.objects]
    for o in dst.objects:
        if o and o.type == "MESH" and not o.hide_render and "VITR" not in o.name.upper():
            me = o.data; me.calc_loop_triangles(); c = lis(me.vertices, "co", 3).astype(float) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; t = lis(me.loop_triangles, "vertices", 3, np.int32); q = c[t]; ok = (q[:, :, 0].max(1) > -60) & (q[:, :, 2].min(1) < -80) & (q[:, :, 2].max(1) > -260); MAS.append(q[ok])
MAS = np.concatenate(MAS) if MAS else np.zeros((0, 3, 3)); print("masque : %d triangles, pieces : %d, %.0f s" % (len(MAS), len(P), time.time() - T0), flush=True)
noms = list(P); deb = np.cumsum([0] + [len(P[n][1]) for n in noms]); N = deb[-1]; best = np.zeros(N, np.float32); choix = O.get("atlas", "XYW")
drap = np.concatenate([np.full(len(P[n][1]), (2 if SRC[n]["atlas"] in "VLEHN" else 0) | (4 if SRC[n]["atlas"] in choix else 0), np.uint8) for n in noms])
ETATS = [dict(), dict(volet=.294), dict(volet=.6, aileron=8.0), dict(volet=1.0, aileron=15.0), dict(volet=1.0, aileron=-20.0, tab=14.0), dict(volet=.1, aileron=-10.0)]; ETATS = [K.lit(e) for e in O["etats"].split("|")] if "etats" in O else ETATS; tmp = os.path.join(os.path.dirname(P_[1]), "vus_aile.tmp")
for e in ETATS:
    M = K.etat(**e); full = {**K.CLES, **e}; W = []
    for n in noms:
        c, t, _, _ = P[n]; g = SRC[n]["os"]; w = K.deforme(g, full[K.CHAINES[g]["cle"]], c, M) if g in K.CHAINES else c @ M[g][:3, :3].T + M[g][:3, 3]; W.append(w[t])
    T = np.concatenate(W + [MAS]).astype(np.float32) * IN; d = np.concatenate([drap, np.zeros(len(MAS), np.uint8)])
    open(tmp + ".tri", "wb").write(np.int32(len(T)).tobytes() + T.astype(np.float32).tobytes()); d.tofile(tmp + ".drap")
    r = subprocess.run([os.path.join(ICI, "..", "..", "outils", "vus.exe"), "fuite", tmp + ".tri", tmp + ".drap", tmp + ".oct", str(n1), str(n2), O.get("fils", "4")], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
    R = np.fromfile(tmp + ".oct", np.uint16).reshape(-1, 2)[:N].astype(np.float32); f = np.where(R[:, 0] > 0, R[:, 0] / n1, R[:, 1] / max(n2, 1)); best = np.maximum(best, f); print("%-40s %s" % (e, r.stdout.strip().split("\n")[-1]), flush=True)
for x in (".tri", ".drap", ".oct"): os.remove(tmp + x)
L, MQ = [], {}
for i, n in enumerate(noms):
    b = best[deb[i]:deb[i + 1]]; q = np.zeros(P[n][3], np.float32); np.maximum.at(q, P[n][2], b); MQ[n] = q; L.append(dict(nom=n, atlas=SRC[n]["atlas"], module=SRC[n].get("module", ""), niv=int(SRC[n].get("niv", 0)), tri=int(len(b)), jamais=int((b <= 0).sum()), peine=int((b < .004).sum())))
json.dump(L, open(P_[1], "w", encoding="utf-8"), indent=0)
if len(P_) > 2: np.savez_compressed(P_[2], **MQ)
for l in choix: q = [d for d in L if d["atlas"] == l]; print("planche %s : %d triangles, %d jamais vus, %d a peine" % (l, sum(d["tri"] for d in q), sum(d["jamais"] for d in q), sum(d["peine"] for d in q)))
for d in sorted(L, key=lambda d: -d["tri"])[:110]: print("%-30s %s %-13s niv%d %6d tri  jamais %6d (%3.0f %%)  a peine %6d" % (d["nom"], d["atlas"], d["module"], d["niv"], d["tri"], d["jamais"], 100 * d["jamais"] / max(1, d["tri"]), d["peine"]))
print("%.0f s" % (time.time() - T0))
