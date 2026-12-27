L = [('''def normale_peau(P): t, a = angle_de(P); return SL.normale(t, a)
''', '''def normale_peau(P): t, a = angle_de(P); return SL.normale(t, a)


class Carte(T.Carte):
    """carte (u, a) posee sur la surface reellement maillee (maille_peau.surface) et non sur S : pour toute piece qui touche la peau avant, jusqu'a 2,5 mm plus loin au coin du pare-brise."""

    def point(self, P, d=0.0): P = np.asarray(P, float).reshape(-1, 2); return MP.surface(T.tour(self.theta(P[:, 0], P[:, 1])), P[:, 1], d)

    def normale(self, P): P = np.asarray(P, float).reshape(-1, 2); return SL.normale(T.tour(self.theta(P[:, 0], P[:, 1])), P[:, 1])


def lisse(k): c = Carte(); c.t0 = k.t0; return c


def recale(o, seuil=.9995):
    """piece faite par tolerie.tole sur S : la remet sur la surface maillee. Sommets deplaces de l'ecart entre les deux surfaces, le long du rayon ; coins dont la normale est celle de S (dehors ou dos) : normale de la surface lisse. Rend l'objet."""
    me = o.data; n = len(me.vertices); c = np.empty(3 * n); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; V = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; t, a = angle_de(V); e = MP.rayon(t, a) - S.rayon(np.abs(t), a); V = V + e[:, None] * np.stack([np.sin(t), np.cos(t), 0 * t], 1); me.vertices.foreach_set("co", (np.c_[V[:, 0], -V[:, 2], V[:, 1]] * IN).ravel())
    l = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", l); N = np.empty(3 * len(l)); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; A, B = S.normale(t, a)[l], SL.normale(t, a)[l]; s = (N * A).sum(1); m = np.abs(s) > seuil; N[m] = np.sign(s[m])[:, None] * B[m]; me.normals_split_custom_set(np.c_[N[:, 0], -N[:, 2], N[:, 1]].tolist()); me.update(); o["normales"] = "champ"; return o


def poser_normales(o, seuil=.9995):
    """seulement les normales : pour les portes, posees par leurs auteurs sur S. Leurs reflets se raccordent alors a ceux de la peau, sans deplacer un point."""
    me = o.data; n = len(me.vertices); c = np.empty(3 * n); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; t, a = angle_de(np.c_[c[:, 0], c[:, 2], -c[:, 1]]); l = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", l); N = np.empty(3 * len(l)); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; A, B = S.normale(t, a)[l], SL.normale(t, a)[l]; s = (N * A).sum(1); m = np.abs(s) > seuil; N[m] = np.sign(s[m])[:, None] * B[m]
    me.normals_split_custom_set(np.c_[N[:, 0], -N[:, 2], N[:, 1]].tolist()); me.update(); o["normales"] = "champ"; return int(m.sum())
'''),
('''import surface_lisse as SL
''', '''import surface_lisse as SL
import maille_peau as MP
'''),
]
