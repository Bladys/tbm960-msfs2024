f = "rendu.py"; t = open(f, encoding="utf-8").read()
a = "    def ombre_du_soleil(self, so, n=2600):\n"; assert t.count(a) == 1
t = t.replace(a, "    def ombre_du_soleil(self, so, n=2600):\n        k = tuple(np.round(so, 4))\n        if k not in self.__dict__.setdefault('_om', {}): self._om[k] = self._ombre(so, n)\n        return self._om[k]\n    def _ombre(self, so, n):\n")
a = '        if mode == "facette":'; assert t.count(a) == 1
t = t.replace(a, '''        if mode == "maille":
            J = np.full((H, L), -1); J[ok] = t; e = np.zeros((H, L), bool); e[:, 1:] |= J[:, 1:] != J[:, :-1]; e[1:] |= J[1:] != J[:-1]; b = .35 + .5 * np.clip(-(n * Vo).sum(1), 0, 1); C = np.repeat(b[:, None], 3, 1) * np.array([.75, .85, 1.]); C[e[ok]] = (.02, .02, .05); return ok, C, al, I, Z
''' + a)
open(f, "w", encoding="utf-8", newline="\n").write(t)
