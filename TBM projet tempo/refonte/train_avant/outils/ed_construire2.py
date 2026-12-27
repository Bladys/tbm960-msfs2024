# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite, S
s = open(S + "construire_train.py", encoding="utf8").read(); a = s.index("def cherche_cachees():"); b = s.index("def met_a_part(R):")
neuf = '''def cherche_cachees():
    """Masque des faces a garder de chaque piece. Chaque triangle lance RAYONS rayons au hasard : la part qui sort de l'avion est son ouverture, au mieux de quatre etats du mecanisme (pose ; mi-course ; braque a fond de chaque cote).
    Il part s'il ne se voit pas (ouverture sous O_MIN) ou s'il est a la fois petit et au fond d'un creux (ouverture sous O_MAX et ouverture x aire sous A_VUE mm2). Les triangles qui partagent leur texture (tours repetes, optiques) gardent tous ou partent tous,
    pour que l'atlas les empile encore. Ensuite un trou isole d'une surface gardee est rebouche et un triangle garde sans voisin est retire."""
    RAYONS, O_MIN, O_MAX, A_VUE = 320, .0045, float(OPT.get("omax", .04)), float(OPT.get("avue", .10)); P = [o for o in PIECES if len(o.data.polygons)]; T, Q, N, U, V_ = [], [], [], [], []
    for o in P:
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); t, l, q, m = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32), np.empty(n, np.int32), np.empty(n, np.int32)
        me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("loops", l); me.loop_triangles.foreach_get("polygon_index", q); me.loop_triangles.foreach_get("material_index", m); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv)
        T.append((np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN)[t.reshape(-1, 3)]); Q.append(q); N.append(len(me.polygons)); u = np.round(uv.reshape(-1, 2)[l.reshape(-1, 3)] * 100).astype(np.int64).reshape(n, 6); U.append(np.unique(np.c_[m, u], axis=0, return_inverse=True)[1].ravel())
        V_.append(np.unique(np.round(c / IN * 2000).astype(np.int64), axis=0, return_inverse=True)[1].ravel()[t.reshape(-1, 3)])
    deb = np.cumsum([0] + [len(t) for t in T]); sign = "%d %.3f %d %d" % (deb[-1], sum(float(t.sum()) for t in T), os.path.getsize(ECRANS) if os.path.exists(ECRANS) else 0, RAYONS); f = os.path.join(SORTIE, "cachees.npz"); entier = [o.name.startswith(ENTIERES) for o in P]
    if os.path.exists(f) and str(np.load(f)["signature"]) == sign: H = np.load(f)["ouverture"]; print("faces cachees : calcul deja fait")
    else:
        E = np.load(ECRANS)["P"].astype(float) if os.path.exists(ECRANS) else np.zeros((0, 3, 3)); print("ecrans : %d triangles" % len(E) if len(E) else "ATTENTION : pas d'ecrans (%s), les pieces ne se cachent qu'entre elles" % ECRANS)
        drap = np.concatenate([np.full(len(t), 2 if e else 4, np.uint8) for e, t in zip(entier, T)] + [np.zeros(len(E), np.uint8)]); H = np.zeros(deb[-1], np.float32); tmp = os.path.join(SORTIE, "cachees_tmp")
        for e in ((1, 0, 0, 0), (.5, None, 0, 160), (1, 0, 28, 280), (1, 0, -28, 320)):
            M = K.etat(*e); W = np.concatenate([(t @ M[o["os"]][:3, :3].T + M[o["os"]][:3, 3]) for o, t in zip(P, T)] + [E]) * IN
            open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + W.astype(np.float32).tobytes()); drap.tofile(tmp + ".drap")
            r = subprocess.run([VUS, "fuite", tmp + ".tri", tmp + ".drap", tmp + ".oct", str(RAYONS), "0", os.environ.get("FILS", "8")], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
            H = np.maximum(H, np.fromfile(tmp + ".oct", np.uint16).reshape(-1, 2)[:deb[-1], 0] / RAYONS); print("   etat %-22s %d rayons par triangle : %d triangles jamais vus, %.0f s" % (e, RAYONS, int(((H == 0) & (drap[:deb[-1]] == 4)).sum()), time.time() - T0), flush=True)
        for x in (".tri", ".drap", ".oct"): os.remove(tmp + x)
        np.savez_compressed(f, signature=sign, ouverture=H)
    R = []
    for k, (o, q) in enumerate(zip(P, Q)):
        g = np.ones(N[k], bool)
        if not entier[k]:
            h = np.zeros(U[k].max() + 1); np.maximum.at(h, U[k], H[deb[k]:deb[k + 1]]); h = h[U[k]]; a = np.linalg.norm(np.cross(T[k][:, 1] - T[k][:, 0], T[k][:, 2] - T[k][:, 0]), axis=1) / 2 * 645.16; vu = (h >= O_MIN) & ((h >= O_MAX) | (a * h >= A_VUE)); n = len(vu)
            e = np.sort(V_[k][:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); w = np.repeat(np.arange(n), 3); od = np.lexsort((e[:, 1], e[:, 0])); e, w = e[od], w[od]; i = np.nonzero((e[1:] == e[:-1]).all(1))[0]; x, y = w[i], w[i + 1]; ok = x != y; x, y = x[ok], y[ok]
            for tour in range(2): v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu = vu | (v >= 2)
            v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu &= ~((v == 0) & (a * h < .4) & (h < .10)); h = np.zeros(U[k].max() + 1); np.maximum.at(h, U[k], vu); g[:] = False; np.logical_or.at(g, q, h[U[k]] > 0)
        R.append((o, g))
    return R


'''
s = s[:a] + neuf + s[b:]; s0 = s
import re
i = s.index("ENTIERES = "); print(s[i:s.index("\n", i)][:300])
s = s.replace('ENTIERES = ("PHARE_GLACE","PHARE_OPTIQUES","PHARE_MARQUAGE","ETIQUETTE_")', 'ENTIERES = ("PHARE_GLACE", "PHARE_MARQUAGE", "ETIQUETTE_")').replace('ENTIERES = ("PHARE_GLACE", "PHARE_OPTIQUES", "PHARE_MARQUAGE", "ETIQUETTE_")', 'ENTIERES = ("PHARE_GLACE", "PHARE_MARQUAGE", "ETIQUETTE_")')
i = s.index("ENTIERES = "); print(s[i:s.index("\n", i)][:300])
import os, py_compile
f = S + "construire_train.py"; open(f + ".neuf", "w", encoding="utf8", newline="\n").write(s); py_compile.compile(f + ".neuf", cfile=f + ".c_", doraise=True); os.remove(f + ".c_"); os.replace(f + ".neuf", f); print("fait")
