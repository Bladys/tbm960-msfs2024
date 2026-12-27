"""profil.py fonctions,... : faces par ligne et par outil, pour alleger"""
import sys, collections, re
A = open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils/apercu.py', encoding='utf-8').read(); exec(compile(A[:A.index('import finitions as FI')], 'faux', 'exec'))
import pieces_alentour as P
from geo import Piece
T = collections.Counter(); prof = [0]
def enrobe(n, g):
    def h(*a, **k):
        fr = sys._getframe(1); prof[0] += 1
        try: r = g(*a, **k)
        finally: prof[0] -= 1
        if prof[0] == 0 and isinstance(r, Piece): T[(fr.f_code.co_name, fr.f_lineno, n)] += len(r.f)
        return r
    return h
for n in 'revolution extrusion bloc loft balaye manchon collier ligature ecrou chc bombee six_pans aux connecteur tige tube tore somme boite _tete_hexa _conge rivet'.split():
    if hasattr(P, n): setattr(P, n, enrobe(n, getattr(P, n)))
tot = 0
for f in sys.argv[1].split(','):
    T.clear(); r = getattr(P, f)(); r = r if isinstance(r, tuple) else (r,); print(f, [len(x.f) for x in r]); tot += sum(len(x.f) for x in r)
    for (c, l, n), v in T.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 16): print('   %5d  l.%d %s (%s)' % (v, l, n, c))
print('total', tot)
