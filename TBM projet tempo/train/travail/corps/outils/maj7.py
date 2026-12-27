# -*- coding: utf-8 -*-
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
r('''def _sans_fente(bm, edges, dist):
    """Retire les facettes ecrasees, puis rebouche les fentes que cela laisse dans la coque."""
    bmesh.ops.dissolve_degenerate(bm, edges=edges, dist=dist); L = [e for e in bm.edges if e.is_boundary]
    if L: bmesh.ops.holes_fill(bm, edges=L, sides=0)
''', '''def _sans_fente(bm, edges, dist):
    """Facettes ecrasees : l'arete trop courte est soudee, sinon la plus longue est retournee. La coque reste fermee, ce que dissolve_degenerate ne garantit pas."""
    for _ in range(8):
        L = [f for f in bm.faces if f.calc_area() < 2 * dist * max(e.calc_length() for e in f.edges)]
        if not L: return
        for f in L:
            if not f.is_valid: continue
            E = sorted(f.edges, key=lambda e: e.calc_length()); a, b = E[0].verts
            if E[0].calc_length() < 10 * dist: bmesh.ops.weld_verts(bm, targetmap={b: a})
            else: bmesh.utils.edge_rotate(E[2], True)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
