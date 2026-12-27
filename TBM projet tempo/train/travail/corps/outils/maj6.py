# -*- coding: utf-8 -*-
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
r('''def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", pas=.05, zones=(), vif=.035):
    """Comme fonte.coule, avec des aretes usinees nettes."""
    m0 = fd.maille
''', '''class _Passe:
    """Module dont quelques fonctions sont remplacees."""
    def __init__(self, m, **k): self.__dict__.update(k, _m=m)
    def __getattr__(self, n): return getattr(self._m, n)


def _sans_fente(bm, edges, dist):
    """Retire les facettes ecrasees, puis rebouche les fentes que cela laisse dans la coque."""
    bmesh.ops.dissolve_degenerate(bm, edges=edges, dist=dist); L = [e for e in bm.edges if e.is_boundary]
    if L: bmesh.ops.holes_fill(bm, edges=L, sides=0)


def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", pas=.05, zones=(), vif=.035):
    """Comme fonte.coule, avec des aretes usinees nettes et une coque sans fente."""
    m0, b0 = fd.maille, fd.bmesh
''')
r('    fd.maille = m1\n', '    fd.maille = m1; fd.bmesh = _Passe(bmesh, ops=_Passe(bmesh.ops, dissolve_degenerate=_sans_fente))\n')
r('        fd.maille = m0\n', '        fd.maille, fd.bmesh = m0, b0\n')
r('p.m = ["rouge_vif" if min(p.v[i][2] for i in f) > 2.83 else m for f, m in zip(p.f, p.m)]', 'p.m = ["rouge_vif" if min(p.v[i][2] for i in f) > 2.755 else m for f, m in zip(p.f, p.m)]')
r('flanc de contact taille a 28 degres et perce, face avant rouge, aretes cassees.', 'flanc de contact taille a 28 degres et perce, face avant et son chanfrein rouges, aretes cassees.')
r('(18.9, -3.12), (18.9, -1.5)], .05), PYZ, -.445, .445, .0))', '(18.9, -3.12), (18.9, -1.5)], .05), PYZ, -.445, .445, .16))')
r('revolution([(-.6, .118), (.37, .118), (.40, .09), (.40, 0)], 10, v)', 'revolution([(-.6, 0), (-.6, .118), (.37, .118), (.40, .09), (.40, 0)], 10, v)')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
