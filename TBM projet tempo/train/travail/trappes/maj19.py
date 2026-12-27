# -*- coding: utf-8 -*-
"""maj19 : section des portes reprise sur l'ajustement global des deux portes du 960 (m_global) et sur la porte du 900 recalee (m_porte900g, m_arriere900)."""
import shutil
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; shutil.copy(F,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes/anciens/pieces_v11.py")
s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i,j=s.index("def profil_porte(c, a):"),s.index("def porte(c):")
s=s[:i]+'''def profil_porte(c, a):
    """Section de l'interieur a l'abscisse a : pied et arete de la rampe cote charniere (u), hauteur du plateau, hauteur pres de la ferrure, puis distance AU MILIEU de l'avion du pied et de l'arete de la rampe du bord libre.
    Releve sur les deux portes du 960 a la fois (angles d'ouverture inconnus) : plateau a 0,72, levre large de 0,95 devant, arete qui s'ecarte du bord en allant vers l'arriere [P] ; derriere le pli, l'arete revient a 1,08 du bord [V]."""
    t = min(max((-a - 66.68) / .82, 0.0), max((71.8 + a) / .82, 0.0), 1.0); s = t * t * (3 - 2 * t); r0 = 1.62 if a > -69 else 1.95; f1, r1 = 1.15 - .18 * s, r0 - (r0 - 1.16) * s          # le plateau avance vers la charniere au droit de la ferrure, par un bord en S [V]
    i = lambda X, Y: float(np.interp(-a, X, Y)); h = i(*CREUX_PHARE) if c > 0 else .72; hf = h + (max(h, K.BIELLE_PORTE[c]["v"] - .72) - h) * s      # le relief sous la ferrure depend de la hauteur de l'accroche dans les cotes communes
    return f1, r1, h, float(hf), i([47.5, 65.0], [.95, .68]), i([47.05, 62.05, -PLI, 82.45], [1.27, 1.72, 1.72, 1.08]) + (i([48.85, 51.6, 56.4, 60.3, 62.6, 66.4], [0, .06, .2, .2, .1, 0]) if c > 0 else 0)


'''+s[j:]
ech('CREUX = .105                                                                  # profondeur des cuvettes du nid d\'abeilles du nez [E]\n','''CREUX = .088                                                                  # profondeur des cuvettes du nid d'abeilles du nez [E]
CREUX_PHARE = [48.85, 51.6, 56.4, 60.3, 62.6, 66.4], [.72, .68, .55, .55, .63, .72]      # trappe gauche : le phare rentre passe a 0,63 de la peau (module phare), le plateau s'y abaisse en pente douce ; la photo ne montre pas ce creux
''')
ech('(b(.84), .21, None, 0, 1), (b(.97), .21, None, .055, 1), (b(2.11), .21, None, .968, 1), (b(2.17), .21, None, 1, 1)','(b(.92), .21, None, 0, 1), (b(1.03), .21, None, .055, 1), (b(1.62), .21, None, .968, 1), (b(1.68), .21, None, 1, 1)')
ech('((-48.85, -51.40, -60.70, -61.70) if c > 0 else (-51.0, -57.0))','((-48.85, -51.6, -56.4, -60.3, -62.6) if c > 0 else (-51.0, -57.0))')
ech('(-67.10, -67.32, -67.5, -71.0, -71.25, -71.5, -71.8) + (() if c > 0 else (-76.55, -76.85)) + (-78.4,','(-67.10, -67.32, -67.5, -71.0, -71.25, -71.5, -71.8, -78.4,')
ech('f1, r_, h, hf = profil_porte(c, a); uf = xch(a) - JEU; e2, p2 = uf - 1.52, uf - .63;','f1, r_, h, hf, x1, x2 = profil_porte(c, a); uf = xch(a) - JEU; e2, p2 = xch(a) - x2, xch(a) - x1;')
# nid d'abeilles : files alignees le long de la crete
ech('''rangs de cuvettes espaces de 0,325 le long du bord, decales d'une demi-maille [P]''','''files de cuvettes paralleles a la crete, au pas de 0,31, decalees d'une demi-maille d'une file a l'autre [P]''')
ech('pas_s = .375; pas_u = pas_s * math.sqrt(3) / 2; rh = pas_u / 1.5; pts, nt = [], len(tour)          # maille hexagonale de 3/8 de pouce','pas = .3125; rh = pas / math.sqrt(3); pas_s = 1.5 * rh; pts, nt = [], len(tour)          # maille hexagonale de 5/16 de pouce')
ech('for j in range(16):','for j in range(15):')
ech('for m in range(-1, 5):','for m in range(3):')
ech("sc, uc = .10 + (m + .5 * (j % 2)) * pas_s, C2[:, 1].min() + .12 + j * pas_u;","sc, uc = sl / 2 + (m - 1) * pas_s, C2[:, 1].min() + .10 + (j + .5 * (m % 2)) * pas;")
ech('for p, q in dirs[::2]]; [point(sc + rh * p, uc + rh * q, 0.0) for p, q in dirs[1::2]]','for p, q in dirs[1::2]]; [point(sc + rh * p, uc + rh * q, 0.0) for p, q in dirs[::2]]')
# ilots et texture deroulee sur les rampes
ech('ile = lambda a: int(np.searchsorted([51.45 if c > 0 else 57.05, 61.75, 71.85, 80.75], -a)); piece = Piece()','''ile = lambda a: int(np.searchsorted([51.65, 62.65, 71.85, 80.75] if c > 0 else [57.05, 61.75, 71.85, 80.75], -a)); piece = Piece()

    def deroule(u, a):
        """Place dans la texture d'un point de la face interieure : les rampes y gardent leur vraie longueur."""
        f1, r1, h, hf, x1, x2 = profil_porte(c, a); q = lambda l, dz: (math.hypot(l, dz) / l - 1); w1, w2, z = r1 - f1, x2 - x1, h - LEVRE; lim = lambda t, l: min(max(t, 0.0), l)
        return u + q(w2, z) * lim(u - (xch(a) - x2), w2) - q(w1, z) * lim(r1 - u, w1) * (a > PLI), q(.59, z) * lim(1.62 - (A0 - a), .59) - q(.56, z) * lim(-85.82 - a, .56)''')
ech('def nappe(F, V, fin, dec):','def nappe(F, V, fin, dec, plat=False):')
ech("UV = [[(W[j, 0] + glisse(j) + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1]) for j in f] for f in F];","T = {j: (W[j, 0], 0.0) if plat else deroule(W[j, 0], W[j, 1]) for f in F for j in f}; UV = [[(T[j][0] + glisse(j) + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1] - T[j][1]) for j in f] for f in F];")
ech('piece.ajoute(*nappe(Fe, Ve, NOIR, 200))','piece.ajoute(*nappe(Fe, Ve, NOIR, 200, True))')
# tampon : 1,1 sur 0,5 pouce, contre l'arete basse
i,j=s.index("def patin():"),s.index("# ------------------------------------------------------------------ liste des pieces et decor")
s=s[:i]+'''def patin():
    """Petit tampon sombre au bas arriere de la porte droite, contre l'arete basse du plateau : cadre de caoutchouc et fond gris en retrait ; place et taille mesurees sur la photo du 900 [V]."""
    c = -1; f = lambda u, a, z: pt(c, u, profil_porte(c, a)[2] - TAN * (PLI - a) - .02 + z, a); q = [(5.02, -85.28), (5.03, -85.62), (5.10, -85.95), (5.24, -86.22), (5.46, -86.32), (5.52, -86.05), (5.49, -85.28)]
    p = bloc(q, 0, .085, c=.018, trous=[rentre(q[::-1], .075)[::-1]], fin="caoutchouc_noir") + bloc(rentre(q, .05), 0, .05, c=0, fin="acier_phosphate"); p.v = np.array([f(u, a, z) for u, a, z in p.v]); return p.T(ouvre(c))


'''+s[j:]
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
