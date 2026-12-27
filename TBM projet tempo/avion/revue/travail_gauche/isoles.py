"""Rectangles isoles sans epaisseur (2 triangles, aucun voisin) : sont-ils tournes vers une surface toute proche (donc invisibles dans le simulateur) ?"""
import sys, time; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
try:
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
except Exception as e: print("pas de scipy", e); sys.exit()
t0 = time.time(); S = Scene(); _, inv = np.unique(np.round(S.V, 4), axis=0, return_inverse=True); inv = inv.ravel(); F = inv[S.F]; n = inv.max() + 1
e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); _, lab = connected_components(coo_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False); lt = lab[F[:, 0]]; nb = np.bincount(lt); I = np.nonzero(nb[lt] == 2)[0]
fn = np.cross(S.V[S.F[:, 1]] - S.V[S.F[:, 0]], S.V[S.F[:, 2]] - S.V[S.F[:, 0]]); ar = np.linalg.norm(fn, axis=1); nn = fn / np.maximum(ar[:, None], 1e-12); C = S.V[S.F].mean(1); op = np.array([S.tex[m][4] in ("OPAQUE", "MASK") and S.tex[m][6] not in ("TBM960_ETIQUETTES", "Registration_Number") and not S.tex[m][5] for m in range(len(S.mats))])[S.mat]
I = I[op[I] & (ar[I] > 1e-6)]; print("triangles isoles", len(I), "%.0f s" % (time.time() - t0), flush=True)
# pour chaque triangle isole : surface parallele la plus proche devant et derriere, par projection du centre dans les triangles voisins (grille)
g = 1.0; order = np.argsort(ar); res = []
lo = S.V[S.F].min(1); hi = S.V[S.F].max(1); big = np.nonzero(ar > 0)[0]; key = lambda q: np.floor(q / g).astype(int)
from collections import defaultdict
cell = defaultdict(list); cibles = set(map(tuple, key(C[I]))); k0, k1 = key(lo - .06), key(hi + .06); petits = np.nonzero(((k1 - k0) <= 12).all(1))[0]; KC = np.array(sorted(cibles))
import itertools
CS = {}
for q in map(tuple, KC):
    m = np.nonzero((k0 <= q).all(1) & (k1 >= q).all(1))[0] if len(KC) < 900 else None
    if m is None: break
    CS[q] = m
print("cellules", len(KC), "%.0f s" % (time.time() - t0), flush=True)
mal = []
for i in I:
    q = tuple(key(C[i])); J = CS.get(q)
    if J is None: continue
    J = J[(np.abs(nn[J] @ nn[i]) > .97) & (lt[J] != lt[i])]
    if not len(J): continue
    A, B, D = S.V[S.F[J, 0]], S.V[S.F[J, 1]], S.V[S.F[J, 2]]; h = ((A - C[i]) @ nn[i]) ; P_ = C[i] + h[:, None] * nn[i]; N_ = nn[J]
    h = ((A - C[i]) * N_).sum(1) / (N_ @ nn[i]); P_ = C[i] + h[:, None] * nn[i]; s = [(np.cross(b - a, P_ - a) * N_).sum(1) for a, b in ((A, B), (B, D), (D, A))]; d = (np.array(s) >= -1e-6).all(0)
    if not d.any(): continue
    h = h[d]; av = h[(h > 1e-4) & (h < .035)]; ar_ = h[(h < -1e-4) & (h > -.035)]
    if len(av) and not len(ar_): mal.append(i)
mal = np.array(mal); print("tournes vers une surface a moins de .035 po, rien derriere :", len(mal), "%.0f s" % (time.time() - t0))
if len(mal):
    c3 = np.round(C[mal] / 6).astype(int); u, iv, nu = np.unique(np.c_[S.pid[mal], c3], axis=0, return_inverse=True, return_counts=True); iv = iv.ravel()
    for j in np.argsort(-nu)[:40]:
        s = mal[iv == j]; tx = S.tex[S.mat[s[0]]]; al = lit(S.image(tx[0]), S.U[S.F[s]].mean(1)[:, 0], S.U[S.F[s]].mean(1)[:, 1])[:, :3].mean(0) if tx[0] else 0
        print("  %4d tri  %-34s %-22s centre %.1f %.1f %.1f  couleur %s" % (nu[j], S.noms[S.pid[s[0]]], tx[6], *C[s].mean(0), np.round(al)), flush=True)
