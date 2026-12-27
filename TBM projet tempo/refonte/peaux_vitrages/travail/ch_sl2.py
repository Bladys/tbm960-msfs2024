L = [('''normale = staticmethod(lambda th, a, e=4e-3, da=.12: normale(th, a, e, da)); theta_y''', '''normale = staticmethod(lambda th, a, e=4e-3, da=.12: _normale_mixte(th, a, e, da)); theta_y'''),
('''class Peau:
''', '''def _normale_mixte(th, a, e, da):
    """normale lisse devant a -180, normale de S derriere (exactement celle d'avant : d'autres pieces s'y appuient)."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); q = a < FIN[1] - .13
    if q.all(): return S.normale(th, a)
    N = normale(th, a, e, da)
    if q.any(): N[q] = S.normale(th[q], a[q])
    return N


class Peau:
''')]
