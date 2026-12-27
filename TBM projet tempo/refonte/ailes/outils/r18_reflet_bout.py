# -*- coding: utf-8 -*-
"""bout d'aile : les corrections mesurees (bord d'attaque, bord de fuite, dessous du coude) etaient des tables reliees par morceaux ; chaque noeud cassait le reflet (pli de 4 degres sur toute la corde a q 240). Meme mesures, courbes a courbure continue."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
F = R + "/aile/pieces_aile_saumon.py"
T = [
('_AV = S.pchip(NEZ[:, 0], NEZ[:, 1]); _BA0 = S.BA; _AR = S.pchip(ARR[:, 0], ARR[:, 1]); _BF0 = S.BF\n', '''

def _doux(t, a=0.0, b=1.0): u = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return u ** 3 * (10 - 15 * u + 6 * u * u)      # passage de 0 a 1 a courbure continue


def _souple(x, y, pas, fidele=True):
    """courbe a courbure continue (B-spline cubique, un noeud tous les `pas` pouces) au plus pres d'une table de mesures : reliee par morceaux, la table cassait le reflet a chaque ligne"""
    q0 = x[0] - 4 * pas; n = int(math.ceil((x[-1] - x[0]) / pas)) + 9; f = S.pchip(x, y); g = q0 + pas * np.arange(n); c = f(np.clip(g, x[0], x[-1]))
    if fidele: c = c - np.r_[0, np.diff(c, 2), 0] / 6
    def b(q): u = np.clip((np.asarray(q, float) - q0) / pas, 1, n - 3 - 1e-9); i = np.floor(u).astype(int); t = u - i; return ((1 - t) ** 3 * c[i - 1] + (3 * t ** 3 - 6 * t * t + 4) * c[i] + (-3 * t ** 3 + 3 * t * t + 3 * t + 1) * c[i + 1] + t ** 3 * c[i + 2]) / 6
    return b


_AV = _souple(NEZ[:, 0], NEZ[:, 1], 1.1); _BA0 = S.BA; _AR = _souple(ARR[:, 0], ARR[:, 1], 1.6); _BF0 = S.BF
'''),
('COUDE = np.array([(240.0, 0), (241, .08), (242, .22), (243, .32), (244, .34), (245, .27), (246, .18), (247, .10), (248.5, .03), (250, 0)])      # q, descente (in) du bord de fuite, perpendiculaire au chemin vu de face [M] ; partage dans la section [E]\n_CO = S.pchip(COUDE[:, 0], COUDE[:, 1])\n',
 """# mesures [M] : 241 .08, 242 .22, 243 .32, 244 .34, 245 .27, 246 .18, 247 .10, 248,5 .03. Suivies au point pres, elles creusaient puis bombaient le dessous sur deux pouces : une ride dans le reflet, sur toute la corde.
# Courbe retenue : la plus proche des mesures (2,7 mm au plus) dont la courbure totale, chemin compris, ne change presque plus de signe (outils de la refonte : refonte/ailes/travail/coude.py)
COUDE = np.array([(240, 0), (240.5, .0073), (241, .0299), (241.5, .0680), (242, .1166), (242.5, .1682), (243, .2153), (243.5, .2516), (244, .2730), (244.5, .2782), (245, .2679), (245.5, .2446), (246, .2121), (246.5, .1746), (247, .1359), (247.5, .0996), (248, .0679), (248.5, .0424), (249, .0235), (249.5, .0110), (250, .0039), (250.5, .0007), (251, 0)])      # q, descente (in) du bord de fuite, perpendiculaire au chemin vu de face ; partage dans la section [E]
_CO = _souple(COUDE[:, 0], COUDE[:, 1], .5)
"""),
('np.where((q > COUDE[0, 0]) & (q < COUDE[-1, 0]), _CO(np.clip(q, COUDE[0, 0], COUDE[-1, 0])), 0.0)', 'np.where((q > COUDE[0, 0]) & (q < COUDE[-1, 0]), _CO(q), 0.0)      # part de zero sans pli : la peau et l\'aileron s\'arretent la'),
('np.where((q > NEZ[0, 0]) & (q < NEZ[-1, 0]), _AV(np.clip(q, NEZ[0, 0], NEZ[-1, 0])), 0.0)', '_AV(q) * _doux(q, NEZ[0, 0], NEZ[0, 0] + 2.5)'),
('np.where((q > ARR[0, 0]) & (q < ARR[-1, 0]), _AR(np.clip(q, ARR[0, 0], ARR[-1, 0])), 0.0)', '_AR(q) * _doux(q, ARR[0, 0], ARR[0, 0] + 2.5)'),
('_LS = np.array([6.6, 6.9, 7.5, 7.6, 7.7, 10, 13, 16, 14, 12, 16, 40, 60])', '_LS = np.array([6.6, 6.9, 7.5, 7.6, 7.7, 9, 12, 16, 23, 24, 27, 40, 60]); _LO = _souple(np.r_[229.0, _LQ + .4, 270.0], np.r_[6.6, _LS, 70.0], 1.5, False)'),
('d = _coude(q) * S.lisse(np.abs(tau), .30, .92)', 'd = _coude(q) * _doux(np.abs(tau), .22, 1.0)'),
('(1 - S.lisse((_BA0(q) - P0[..., 2]) / np.interp(q, _LQ, _LS), .3, 1.0))', '(1 - _doux((_BA0(q) - P0[..., 2]) / _LO(q), .22, 1.06))'),
('def normale_brute(q, tau, dq=.02, dt=.0008):', 'def normale_brute(q, tau, dq=.12, dt=.0016):'),
]
if "copie" in sys.argv:
    s = open(F, encoding="utf-8").read()
    for a, b in T: assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "saumon_essai.py"), "w", encoding="utf-8", newline="\n").write(s); print("copie ecrite")
else: change(F, textes=T, essai=essai)
