f="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/repere.py"; t=open(f,encoding="utf-8").read(); assert "BombeAncienne" not in t
a=t.index("class Bombe(Plan):"); b=t.index("_k = lambda s:"); old=t[a:b]; anc=old.replace("class Bombe(Plan):","class BombeAncienne(Plan):").replace('"""Panneau superieur, bombe suivant x.','"""Montage d\'avant le 28/12/2026 (montants tous paralleles a l\'axe : le trace penchait de 0 au centre a 10 degres aux bouts). Garde pour convertir ce qui a ete construit avec. Panneau superieur, bombe suivant x.')
new='''class Bombe(BombeAncienne):
    """Panneau superieur, meme surface et meme bord avant que BombeAncienne, mais d'equerre partout : u suit la ligne du bas des cadres, v lui est perpendiculaire dans la tole (montants en eventail).
    Mesure du 28/12/2026 sur trois photos calees du vrai 960 (refonte/retours_copie8/plafond) : montants, platine de la balise, touches et textes y sont paralleles entre eux ; platine retrouvee a 26,6 x 43,9 mm (vraie : 26,4 x 43,9) avec des coins droits, contre 27,0 x 45,2 et 95 degres avec l'ancien montage. Les nombres (u, v) gardent leur sens et leurs valeurs."""

    def axes(self, u, v):
        x = float(np.interp(-u, self._A, self._X)); d = np.array([1, -2 * .00883 * x, -2 * .01798 * x]); N = np.cross(-_u(d - (d @ self.v) * self.v), self.v); U = -_u(d); V = np.cross(N, U); return U, V, N, self._base(x) + V * v * MM

    def uv(self, P):
        P = np.asarray(P, float); u, v = -float(np.interp(float(P[0]), self._X, self._A)), 0.0
        for _ in range(9):
            U, V, N, Q = self.axes(u, v); d = (P - Q) / MM; u += float(d @ U); v += float(d @ V)
        U, V, N, Q = self.axes(u, v); return np.array([u, v, float((P - Q) @ N) / MM])


'''
t=t[:a]+anc+new+t[b:]; open(f,"w",encoding="utf-8",newline="\n").write(t); print("pose")
