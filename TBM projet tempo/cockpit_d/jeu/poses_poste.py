# Ecrit les poses de camera du tour du poste, a partir de la place reelle des pieces
import sys, numpy as np
sys.path.insert(0, 'cockpit_d/jeu')
import vise_cockpit as v
dec = np.array([0, 0, -1.10])
def centre(motif, sauf=()):
    P = [np.concatenate(p) + dec for k, i in v.nom.items() if k and k.startswith(motif) and not any(s in k for s in sauf) for p in [v.points(i)] if p]
    P = np.concatenate(P); return (P.min(0) + P.max(0)) / 2, P.max(0) - P.min(0)
for m in ('SUP_', 'DIS_', 'CON_', 'PAL_', 'SIE_', 'GAU_02', 'DRO_', 'CEN_04', 'CEN_008', 'POR_', 'SOL_'):
    try: c, t = centre(m); print('%-8s centre %s taille %s' % (m, np.round(c, 3), np.round(t, 3)))
    except ValueError: print(m, 'rien')
