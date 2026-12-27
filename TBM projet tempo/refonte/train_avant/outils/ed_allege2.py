import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
# corps
edite("pieces_train_corps.py", [('"CORPS_FUT", 10400, zones=', '"CORPS_FUT", 9000, zones=')])
# bas
edite("pieces_train_bas.py", [('3090 if haut else 3005)', '2820 if haut else 2860)'), ('(X1M + .02, Y1F + .05, 3.18), 4110)', '(X1M + .02, Y1F + .05, 3.18), 3900)')])
# logement
edite("pieces_train_soute.py", [
('return balaye([(-.280, .21, -.03), (-.195, -.02, .050), (0, -.29, .088), (.195, -.02, .050), (.280, .21, -.03)], r, 4, KAKI, aplat=(.85, 2.2, (0, 0, 1)))', 'return balaye([(-.280, .21, -.03), (0, -.29, .088), (.280, .21, -.03)], r, 4, KAKI, aplat=(.85, 2.2, (0, 0, 1)))'),
('    n = 30; L = G_L; ri = G_R - .27; S, F = [], []\n', '    n = 24; L = G_L; ri = G_R - .27; S, F = [], []\n'),
('(.24, G_R + .05), (.24, G_R - .04)], 24, "composite_noir", ferme=True)', '(.24, G_R + .05), (.24, G_R - .04)], 20, "composite_noir", ferme=True)'),
('def _ovale(r, n=24):', 'def _ovale(r, n=18):'),
])
# verin
edite("pieces_train_verin.py", [
('for a in np.linspace(a0, 2 * math.pi - a0, 19)[1:-1]]; N.append((y, t + arc', 'for a in np.linspace(a0, 2 * math.pi - a0, 16)[1:-1]]; N.append((y, t + arc'),
('return loft(N, CORPS, [cercle(0, 0, .985, 22)])', 'return loft(N, CORPS, [cercle(0, 0, .985, 18)])'),
('    p = revolution(P, 28, CORPS, seuil=32, fins=', '    p = revolution(P, 22, CORPS, seuil=32, fins='),
('for t in np.linspace(a, 146, 8)] + [(1.77, .395)', 'for t in np.linspace(a, 146, 7)] + [(1.77, .395)'),
('n + "_noeud", 660, BLANC', 'n + "_noeud", 560, BLANC'),
('def cordon(p, d, r, w=.11, h=.05, n=13, g=0', 'def cordon(p, d, r, w=.11, h=.05, n=11, g=0'),
('(7.05, .905)], 26, BLANC, ferme=True, seuil=47)', '(7.05, .905)], 22, BLANC, ferme=True, seuil=47)'),
('"ATTACHE_PLATINES_%d" % c, 480 if c > 0 else 220, NOIR_P', '"ATTACHE_PLATINES_%d" % c, 400 if c > 0 else 180, NOIR_P'),
('p = balaye(souple([v_(q) for q in BRAS], .85), .185, 8, NOIR_P)', 'p = balaye(souple([v_(q) for q in BRAS], 1.0), .185, 7, NOIR_P)'),
('for t in np.linspace(0, 1, 12)], .20, 8, "flexible_noir")', 'for t in np.linspace(0, 1, 11)], .20, 7, "flexible_noir")'),
])
# direction
edite("pieces_train_direction.py", [
('def filetage(z0, z1, d, n=8, fin="visserie", pas=.125):\n    """Tige filetee : gorges visibles, pas elargi pour rester leger."""\n', 'def filetage(z0, z1, d, n=8, fin="visserie", pas=.125):\n    """Tige filetee : gorges visibles, pas elargi pour rester leger."""\n    n = min(n, 7)\n'),
('def roulement(M, e, re=.46, ri=.155, b=.25, n=16, fin="acier_phosphate"):', 'def roulement(M, e, re=.46, ri=.155, b=.25, n=14, fin="acier_phosphate"):'),
('"DIR_CAME", 1560, pas=.042)', '"DIR_CAME", 1350, pas=.042)'),
('hi if s > 0 else (-3.0, 31.5, .6), "g", 860, pas=.042, vif=.03)', 'hi if s > 0 else (-3.0, 31.5, .6), "g", 760, pas=.042, vif=.03)'),
('YB1 + .05, z + b + .8), "g", 800, pas=.042, vif=.03)', 'YB1 + .05, z + b + .8), "g", 720, pas=.042, vif=.03)'),
('max(YB1, yt) + .06, z + b + .8), "g", 1130, pas=.042, vif=.03)', 'max(YB1, yt) + .06, z + b + .8), "g", 1020, pas=.042, vif=.03)'),
('C = arc(0, 0, .766, 97.3, 278.2, 14)', 'C = arc(0, 0, .766, 97.3, 278.2, 18)'), ('arc(a[0], a[1], .733, -130, 70, 14.5)', 'arc(a[0], a[1], .733, -130, 70, 18)'), ('arc(b[0], b[1], .717, 15, 118, 15)', 'arc(b[0], b[1], .717, 15, 118, 18)'),
('(zc + .57, r + .012), (zc + .50, r - .06)], 24, "train_blanc", ferme=True, seuil=30)', '(zc + .57, r + .012), (zc + .50, r - .06)], 20, "train_blanc", ferme=True, seuil=30)'),
('(zt, r - .015), (zt, 0)], 24, "train_blanc")', '(zt, r - .015), (zt, 0)], 20, "train_blanc")'),
])
# phare
edite("pieces_train_phare.py", [
('TOUR = 52 ', 'TOUR = 46 '), ('def filets(z0, z1, r, pas, fin, n=8, creux=.018):\n    """Tige filetée simplifiée : un anneau en V par filet."""\n', 'def filets(z0, z1, r, pas, fin, n=8, creux=.018):\n    """Tige filetée simplifiée : un anneau en V par filet."""\n    n = min(n, 6)\n'),
('(-1.440, .400), (-1.440, 0)], 44, f, seuil=30)', '(-1.440, .400), (-1.440, 0)], 36, f, seuil=30)'),
('(.052, .188), (.052, 0)], 12, jaune, seuil=20) + six(.315', '(.052, .188), (.052, 0)], 10, jaune, seuil=20) + six(.315'),
('(.042, .309), (.052, .295), (.052, 0)], 16, jaune, seuil=20)', '(.042, .309), (.052, .295), (.052, 0)], 13, jaune, seuil=20)'),
('(.318, .128), (.285, .122), (.285, 0)], 15, poli, seuil=40', '(.318, .128), (.285, .122), (.285, 0)], 12, poli, seuil=40'),
])
# roue : les O du flanc
edite("pieces_train_lettres.py", [('_O = (_ovale(.625, .5, .625, .5, 28), [_ovale(.625, .5, .215, .26, 16)])', '_O = (_ovale(.625, .5, .625, .5, 22), [_ovale(.625, .5, .215, .26, 12)])')])
# trappes
edite("pieces_train_trappes.py", [
('(um - .015, .235, 1), (.42, .235, 1), (.365, .246, 1), (.330, .278, .5), (.314, .32, 0)', '(um - .015, .235, 1), (.42, .235, 1), (.345, .260, .7), (.314, .32, 0)'),
('def vis(r=.125, h=.07, n=8, fin="cadmium_jaune"):\n    """Vis a tete bombee avec son empreinte, base en z = 0."""\n    return revolution([(-.02, 0), (-.02, r), (h * .55, r * .88), (h, r * .50), (h * .30, 0)], n, fin, seuil=50)', 'def vis(r=.125, h=.07, n=8, fin="cadmium_jaune", petite=False):\n    """Vis a tete bombee avec son empreinte, base en z = 0. petite : tete de 4 mm, un seul pan bombe."""\n    return revolution([(-.02, 0), (-.02, r)] + ([(h, r * .60)] if petite else [(h * .55, r * .88), (h, r * .50)]) + [(h * .30, 0)], n, fin, seuil=50)'),
('pose_peau(vis(.082, .052, 7, BRUNI), c, float(a)', 'pose_peau(vis(.082, .052, 7, BRUNI, True), c, float(a)'),
('(.073, .084), (.073, .052), (.015, 0)], 12, "cadmium_jaune"), A0', '(.073, .084), (.073, .052), (.015, 0)], 10, "cadmium_jaune"), A0'),
('A(vis(.13, .05, 9, "acier_phosphate"), a, at=(.79, -x, .182))', 'A(vis(.13, .05, 7, "acier_phosphate"), a, at=(.79, -x, .182))'),
('(.0095, .154 - p / 3), (.0095, 0)], 12, NOIR), a', '(.0095, .154 - p / 3), (.0095, 0)], 9, NOIR), a'),
])
