"""Pose reelle des etiquettes (atlas.pose_decor) sur les objets de la construction brute ; n'enregistre rien. essai_decors.py -- <blend> <src>"""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, a[1]); sys.dont_write_bytecode = True
bpy.ops.wm.open_mainfile(filepath=a[0])
import atlas as AT, decors as DE, pieces_capot as PC
from formes import repere
for d in DE.DECORS:
    q = d['sur']; o = bpy.data.objects.get(q)
    if o is None: print('DECOR %-24s objet absent : %s' % (d['nom'], q)); continue
    if d['o'] is None:
        l = PC.abscisse(d['s'], y=d['y']) if d.get('y') else PC.abscisse(d['s'], x=d['u']); n = PC.normale(d['s'], l, 1); dedans_ = q.endswith('_INT'); M_ = repere(PC.pt(d['s'], l, 1, PC.EP if dedans_ else 0), -n if dedans_ else n, (0, 0, -1))
    else: M_ = repere(d['o'], d['n'], d['x'])
    try:
        r = AT.pose_decor(o, d, M_); w = np.array([v.co for v in r.data.vertices]); K = np.linalg.inv(M_); w = w[:, [0, 2, 1]] * [1, 1, -1] / .0254; h = (np.c_[w, np.ones(len(w))] @ K.T)[:, 2]; print('DECOR %-24s %-22s hauteurs %.3f a %.3f' % (d['nom'], q, h.min(), h.max()))
    except SystemExit as e: print('DECOR %-24s ECHEC %s' % (d['nom'], e))
    except Exception as e: print('DECOR %-24s ERREUR %s' % (d['nom'], repr(e)[:160]))
