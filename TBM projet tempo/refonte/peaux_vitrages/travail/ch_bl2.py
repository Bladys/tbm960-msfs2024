# bandes_lisses : les traits vont jusqu'au bord de la bande qu'ils rencontrent (T de joints), et une pose peut en suivre une autre
L = [('''        Q = RB.repartit(P, .08); g = self.libre(Q, l + .01); s = np.split(np.arange(len(Q)), np.nonzero(np.diff(g.astype(int)))[0] + 1); return [Q[i] for i in s if g[i[0]] and len(i) > 2 and RB.longueurs(Q[i])[-1] > mini]
''', '''        Q = RB.repartit(P, .08); g = self.libre(Q, l + .01); s = np.split(np.arange(len(Q)), np.nonzero(np.diff(g.astype(int)))[0] + 1); R = []
        if bout: pres = self.libre(Q, .012)
        for i in s:
            if not g[i[0]] or len(i) < 3 or RB.longueurs(Q[i])[-1] <= mini: continue
            a, b = i[0], i[-1]
            if bout:                                # les deux bouts avancent jusqu'au bord transparent de l'autre bande, pas au-dela
                n = int(1.6 * l / .08) + 1; k = 0
                while k < n and a > 0 and pres[a - 1]: a -= 1; k += 1
                k = 0
                while k < n and b < len(Q) - 1 and pres[b + 1]: b += 1; k += 1
            R.append(Q[a:b + 1])
        return R
'''),
('''    def morceaux(self, P, l, mini):
        """decoupe la ligne devant les bandes deja posees."""
''', '''    def morceaux(self, P, l, mini, bout=False):
        """decoupe la ligne devant les bandes deja posees. bout : joint ou cordon, ses extremites vont toucher la bande rencontree."""
'''),
('''        for Q in ([P] if ferme else self.morceaux(P, l, mini)):
            for R in self.sol.ligne(np.r_[Q, Q[:1]] if ferme else Q):
''', '''        for Q in ([P] if ferme else self.morceaux(P, l, mini, True)):
            for R in self.sol.ligne(np.r_[Q, Q[:1]] if ferme else Q):
'''),
]
