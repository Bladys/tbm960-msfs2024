L = [("""    def bilan(self): return""", """    def affleure(self):
        \"\"\"remonte les bords qui plongent sous la tole la ou la bande suit une pliure creuse (couture du pare-brise) : la bande est plate, sa largeur passait sous les deux pans.\"\"\"
        n = 0
        for p in self.p.values():
            V = np.array(p.v, float); t = self.sol.V[self.sol.F]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
            for _ in range(2):
                for j, v in enumerate(V):
                    q, i, d = self.sol.sur(v)
                    if d > .2: continue
                    m = N[i] if N[i] @ self.normale(q[None])[0] > 0 else -N[i]; h = float((v - q) @ m)
                    if h < self.leve - 1e-4: V[j] = v + (self.leve - h) * m; n += 1
            p.v = V
        return n

    def bilan(self): return""")]
