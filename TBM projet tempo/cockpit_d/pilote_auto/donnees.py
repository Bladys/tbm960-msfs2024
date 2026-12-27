"""lecture des vols v*.csv, repere pilote : tangage + = cabrer, inclinaison + = droite, ordre idem"""
import csv, os, numpy as np
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jeu')
def lit(n):
    L = [l for l in open(os.path.join(J, n + '.csv'), encoding='utf-8', errors='replace') if not l.startswith('#')]
    R = list(csv.reader(L, delimiter=';')); h = R[0]; k = len(h)
    A = np.array([[float(x.replace(',', '.')) for x in r] for r in R[1:] if len(r) == k])
    d = dict(zip(h, A.T)); m = np.r_[True, np.diff(d['t']) > 0]
    return {a: b[m] for a, b in d.items()}
def liss(t, y, w):
    """derivee par droite glissante de demi largeur w"""
    o = np.empty_like(y); g = np.empty_like(y)
    for i, a in enumerate(t):
        m = abs(t - a) <= w; c = np.polyfit(t[m] - a, y[m], 1); o[i] = c[1]; g[i] = c[0]
    return o, g
