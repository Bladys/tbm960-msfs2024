# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
F = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tablette/src/peint_tablette.py"
remplace(F, [
 ("H = np.zeros((TA, TA), np.float32)  ", """couche = plein & (nor[..., 2] < .60); couche = ND.binary_dilation(couche, iterations=2) & plein; nor[couche] = (0, 0, 1); print("   normales couchees remises a plat : %.1f %%" % (100 * couche.sum() / plein.sum()))      # au pied d'une piece, le rayon de cuisson touche la voisine et rapporte sa normale : c'etaient les pointilles des filets et les points brillants
H = np.zeros((TA, TA), np.float32)  """),
 ("P = lis(\"tab_pos\"); q =", """P = lis("tab_pos"); lang = est("ROUGE_PEINT")
def face(p):                                                                       # direction de la face sous chaque pixel, dans les axes de la tablette
    a, b = np.gradient(p.astype(np.float32), axis=(0, 1)); f = np.cross(a, b); return np.abs(f / np.maximum(np.linalg.norm(f, axis=-1, keepdims=True), 1e-14))
gr = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1)[:TA, :TA] if a.shape[0] * 2 == TA else a
j, i_ = np.nonzero(lang); w = slice(max(0, j.min() // 2 - 4), j.max() // 2 + 5), slice(max(0, i_.min() // 2 - 4), i_.max() // 2 + 5); Fa = np.zeros(P.shape, np.float32); Fa[w] = face(P[w] @ AX); print("   languette : part des faces vers x, y, z de la tablette", [round(float((gr(Fa[..., k])[lang] > .9).mean()), 2) for k in range(3)])
x_ = gr((P @ AX[:, 0]).astype(np.float32)) * 1000; dessus = lang & (gr(Fa[..., 0]) < .5); dedans = np.clip((ND.distance_transform_edt(dessus) / MM - 1.0) / .5, 0, 1); H += .30 * dedans * np.clip(.5 + .9 * np.cos(2 * np.pi * x_ / 2.6), 0, 1); del x_, Fa      # stries de prise, tous les 2,6 mm
q ="""),
 ('lisses = est("Bevel • titanium", "Trim • anodized red", "Glass • black bezel")', 'lisses = est("Bevel • titanium", "Trim • anodized red", "Glass • black bezel", "Mount | Red anodized")'),
])
