f="refonte/retours_copie8/plafond/convertit.py"; t=open(f,encoding="utf-8").read()
def r(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:60]); t=t.replace(a,b)
r("def coque(src, dst, ecrit):",'''def bord_libre(me, H):
    """points (pas 2 mm) du bord exterieur de la coque : la plus grande boucle de bord ; il touche les habillages voisins et ne doit pas bouger"""
    _, w = np.unique(np.round(H * 2e3).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); P = np.zeros((w.max() + 1, 3)); P[w] = H; E = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", E); L = np.zeros(len(me.loops), int); me.loops.foreach_get("edge_index", L); n = np.bincount(L, minlength=len(me.edges)); e = np.sort(w[E.reshape(-1, 2)], 1); k, inv = np.unique(e, axis=0, return_inverse=True); c = np.bincount(inv.ravel(), weights=n); b = k[(c == 1) & (k[:, 0] != k[:, 1])]
    p = {int(x): int(x) for x in np.unique(b)}
    def tete(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for i, j in b.tolist(): p[tete(i)] = tete(j)
    h = np.array([tete(i) for i in b[:, 0].tolist()]); T_ = [(float(np.ptp(P[b[h == u]].reshape(-1, 3), axis=0).sum()), u) for u in np.unique(h)]; q = b[h == max(T_)[1]]; S = [P[i] + (P[j] - P[i]) * s for i, j in q for s in np.linspace(0, 1, max(2, int(np.linalg.norm(P[j] - P[i]) / MM / 2) + 1))]; print("BILAN bord libre :", len(q), "aretes sur", len(b), "boucles", len(T_), "etendue po", np.ptp(np.array(S), axis=0).round(1).tolist()); return np.array(S)


def coque(src, dst, ecrit):''')
r("Q, D_, w = deplace(H, g);",'''Q, D_, w = deplace(H, g); S = bord_libre(me, H); S = S[(abs(S[:, 0]) < 17) & (S[:, 1] > 24) & (S[:, 2] < -122) & (S[:, 2] > -144)]; d = np.concatenate([np.sqrt(((H[g][i:i + 4000, None] - S[None]) ** 2).sum(2)).min(1) for i in range(0, len(g), 4000)]) / MM; z = np.clip(d / 38, 0, 1); z = z * z * (3 - 2 * z); print("BILAN bord du panneau a", round(float(d[w > .999].min()), 1), "mm du bord libre ; suivi du panneau perdu au plus", round(float((np.linalg.norm(D_, axis=1) * (1 - z))[w > .999].max() / MM), 2), "mm"); D_ = D_ * z[:, None]; w = w * z; Q = H.copy(); Q[g] += D_;''')
open(f,"w",encoding="utf-8",newline="\n").write(t)
