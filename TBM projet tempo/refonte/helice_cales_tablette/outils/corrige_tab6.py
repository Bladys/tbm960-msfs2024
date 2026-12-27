# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tablette/src/"
remplace(S + "fabrique_tablette.py", [
 ("    n = 2      # une face vue depuis une seule direction sur 256 est au fond d'une fente d'un dixieme de millimetre : elle ne compte pas\n", "    n = 1      # une face vue depuis une seule direction sur 256 est au fond d'une fente d'un dixieme de millimetre : elle ne compte pas ; sur la coque, tout compte (la gorge du verre laissait un jour d'un pixel)\n"),
 ('(a[s + h:s + h + t, 0] > n) | (c[:t, 0] > n)', '(a[s + h:s + h + t, 0] > 0) | (c[:t, 0] > 0)'),
])
remplace(S + "peint_tablette.py", [
 ('''couche = plein & (nor[..., 2] < .60); couche = ND.binary_dilation(couche, iterations=2) & plein; nor[couche] = (0, 0, 1); print("   normales couchees remises a plat : %.1f %%" % (100 * couche.sum() / plein.sum()))''',
  '''couche = plein & (nor[..., 2] < .60); plat = ND.binary_dilation(couche & est("Mount | Silicone"), iterations=2) & est("Mount | Silicone"); nor[plat] = (0, 0, 1); couche &= ~plat; t_ = nor[couche][:, :2]; t_ /= np.maximum(np.linalg.norm(t_, axis=1, keepdims=True), 1e-6); nor[couche] = np.c_[t_ * .8, np.full(len(t_), .6)]; print("   normales couchees : %.1f %% redressees a 53 degres, %.1f %% de silicone remises a plat" % (100 * couche.sum() / plein.sum(), 100 * plat.sum() / plein.sum()))'''),
])
