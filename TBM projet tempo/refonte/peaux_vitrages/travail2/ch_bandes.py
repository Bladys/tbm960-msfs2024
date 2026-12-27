L = [
('    def ligne(self, P, bande, mini=1.0, ferme=False):\n        """joint ou cordon continu."""', '    def ligne(self, P, bande, mini=1.0, ferme=False, effile=0.0):\n        """joint ou cordon continu. effile : longueur sur laquelle un bout libre (qui ne touche aucune autre bande) se referme en pointe ; sans cela la gorge s\'arrete net et son bout brille."""'),
('                self._ajoute(RB.ruban(R, self.normale(R), bande, leve=self.leve), bande); self._note(bande, R)\n            self.prend(np.r_[Q, Q[:1]] if ferme else Q, l)',
 '''                r = None
                if effile and not ferme:
                    x = RB.longueurs(R); lib = self.libre(R[[0, -1]], .15); e = min(effile, x[-1] / 3)
                    if lib.any():
                        s = np.unique(np.r_[x, e, x[-1] - e]); R = np.stack([np.interp(s, x, R[:, i]) for i in range(3)], 1); k = np.minimum(np.clip(s / e, .06, 1) if lib[0] else 1.0, np.clip((s[-1] - s) / e, .06, 1) if lib[1] else 1.0); r = RB.ruban(R, self.normale(R), bande, leve=self.leve); V = np.asarray(r.v, float).reshape(len(R), 2, 3); c = V.mean(1, keepdims=True); r.v = (c + (V - c) * np.reshape(k, (-1, 1, 1))).reshape(-1, 3)
                self._ajoute(RB.ruban(R, self.normale(R), bande, leve=self.leve) if r is None else r, bande); self._note(bande, R)
            self.prend(np.r_[Q, Q[:1]] if ferme else Q, l)'''),
]
