# -*- coding: utf-8 -*-
import os, py_compile, sys
S = sys.argv[1]
def edite(nom, R):
    f = os.path.join(S, nom); s = open(f, encoding="utf8").read()
    for a, b in R: assert s.count(a) == 1, (nom, s.count(a), a[:100]); s = s.replace(a, b)
    open(f + ".neuf", "w", encoding="utf8", newline="\n").write(s); py_compile.compile(f + ".neuf", cfile=f + ".c_", doraise=True); os.remove(f + ".c_"); os.replace(f + ".neuf", f); print("fait", nom)
edite("pieces_train_bas.py", [
('''def support_etiquette():
    """Mince support cylindrique sous l'etiquette, facettes aux colonnes de la grille du decor : l'etiquette ne s'enfonce nulle part. Piece et champ."""
    n = max(2, round(PRESSION["l"] / .28)); z = [PRESSION["z"] + (i / n - .5) * (PRESSION["l"] - .006) for i in range(n + 1)]; z = [z[0] - .012] + z + [z[-1] + .012]; y0, y1 = (PRESSION["y"] + c * (PRESSION["h"] / 2 + .010) for c in (-1, 1))
    arc = lambda q, Z: [(-math.sqrt(q * q - a * a), -a) for a in Z]; c = arc(R_COLLIER + .012, z) + arc(R_COLLIER - .03, z[::-1]); return extrusion(c, y0, y1, fin="train_blanc").T(AXEY), prisme(c, AXEY, y0, y1, 0)
''',
'''_az = math.radians(16.0); GONFLAGE = dict(y=13.40, z=0.0, l=1.968, h=1.20, n=(math.cos(_az), -math.sin(_az)), x=(-math.sin(_az), -math.cos(_az)))      # tableau de gonflage, cote gauche, tourne de 16 degres vers l'arriere : place, taille et disposition lues sur le film d'un 960 de 2025 [V]


def support_etiquette(E=PRESSION):
    """Mince support cylindrique sous l'etiquette, facettes aux colonnes de la grille du decor : l'etiquette ne s'enfonce nulle part. n, x : normale et sens de lecture dans le plan (X, Z). Piece et champ."""
    (nx, nz), (xx, xz) = E.get("n", (-1.0, 0.0)), E.get("x", (0.0, 1.0)); n = max(2, round(E["l"] / .28)); z = [E["z"] + (i / n - .5) * (E["l"] - .006) for i in range(n + 1)]; z = [z[0] - .012] + z + [z[-1] + .012]; y0, y1 = (E["y"] + c * (E["h"] / 2 + .010) for c in (-1, 1))
    arc = lambda q, Z: [(nx * math.sqrt(q * q - a * a) + xx * a, -(nz * math.sqrt(q * q - a * a) + xz * a)) for a in Z]; c = arc(R_COLLIER + .012, z) + arc(R_COLLIER - .03, z[::-1]); return extrusion(c, y0, y1, fin="train_blanc").T(AXEY), prisme(c, AXEY, y0, y1, 0)
'''),
('plaques=[support_etiquette(), bride()]', 'plaques=[support_etiquette(), support_etiquette(GONFLAGE), bride()]'),
('''    f = moins(f, plan((X1M, 0, 0), (-1, 0, 0)), r=.035)                                                                                 # face usinee du bout
''', '''    f = moins(f, plan((X1M, YE - .90, 0), (-.09, .996, 0)), r=.10)                                                                       # meplat sous le bout du moyeu : 0,90 in sous l'axe [V] film a 1088 s, camera calee
    f = moins(f, plan((X1M, 0, 0), (-1, 0, 0)), r=.035)                                                                                 # face usinee du bout
'''),
('''fins=["acier_nu"] * 3 + [n] * 2 + ["acier_nu"] * 5)
    return p + revx([(b - .43, .606), (b - .43, .634), (b - .035, .634), (b - .050, .606)], YE, ZE, 26, n, ferme=True)''',
'''fins=["acier_nu"] * 3 + ["gris_boitier"] * 2 + ["acier_nu"] * 2 + ["soute_gris"] * 2 + ["soute_gris"])      # alesage peint en gris : il s'eclaire du cote du ciel, la levre reste en metal [V]
    return p + revx([(b - .43, .606), (b - .43, .634), (b - .035, .634), (b - .050, .606)], YE, ZE, 26, "acier_chaud", ferme=True)'''),
('''# ================================================================== mastic noir
def mastic_collier():''', '''def tige_essieu():
    """Le meme boulon traverse l'alesage de l'essieu : tige cadmiee, couleur laiton, vue dans la moitie haute du trou, a 0,5 in du bord ; son ecrou, a l'arriere du moyeu, est noye sous un dome de mastic noir [V] film a 1088 s, camera calee."""
    M = repere((4.47, YE + .04, ZE), UZ, UX); d = [(0, .345), (.055, .350), (.11, .325), (.19, .27), (.245, .18), (.27, 0)]
    return tige(-.90, .90, .145, 16, "cadmium_clair").T(M) + revolution([(-.04, 0)] + [(-.04, .345)] + d, 18, "mastic_noir", seuil=80).T(repere((4.47, YE + .04, ZE - .955), (0, 0, -1.0), UX))


# ================================================================== mastic noir
def mastic_collier():'''),
('''        ("BAS_TRESSE_COLLIER", T,''', '''        ("BAS_TIGE_ESSIEU", C, tige_essieu(), "Tige du boulon qui traverse l'essieu, et son écrou sous mastic à l'arrière", "[V]", (0, -15, -4), dict(densite=1.3)),
        ("BAS_TRESSE_COLLIER", T,'''),
('''    dict(nom="bas_reference",''', '''    dict(nom="bas_gonflage", sur="BAS_COLLIER", o=K.t(R_COLLIER * GONFLAGE["n"][0], GONFLAGE["y"], R_COLLIER * GONFLAGE["n"][1]), n=K.dt(GONFLAGE["n"][0], 0, GONFLAGE["n"][1]), x=K.dt(GONFLAGE["x"][0], 0, GONFLAGE["x"][1]), l=GONFLAGE["l"], h=GONFLAGE["h"], forme="rect",
         libelle="Tableau de gonflage du pneu : pressions sur roues et sur vérins", ref="[V] place et disposition, film d'un 960 de 2025 ; texte du manuel du TBM 980, même étiquette ; 98 psi (6,7 bar) et 94 psi (6,5 bar) sont aussi au manuel du 960 ; chiffres illisibles sur le film [E]"),
    dict(nom="bas_reference",'''),
('l=1.04, h=.17, pose=.004, forme="rect", rug=.12,', 'l=1.04, h=.17, pose=.004, forme="rect", rug=.33,'),
])
edite("dessins_train_bas.py", [
('''"""Etiquettes du module bas, redessinees : pression du pneu, reference peinte sur le bras."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
''', '''"""Etiquettes du module bas, redessinees : pression du pneu, tableau de gonflage, reference peinte sur le bras."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from finitions import F
'''),
('''BLANC = (228, 228, 227)                           # peinture du train (train_blanc) : le fond d'une inscription peinte se confond avec la piece
''', '''BLANC = tuple(round(255 * (1.055 * v ** (1 / 2.4) - .055)) for v in F["train_blanc"][0])                           # peinture du train (train_blanc) : le fond d'une inscription peinte se confond avec la piece
'''),
('''def reference(dossier):''', '''def gonflage(dossier, R=1.472):
    """Tableau de gonflage du collier gauche. Disposition relevee sur le film d'un 960 de 2025 [V] : deux lignes de titre, deux rangs (sur roues, sur verins), BAR et PSI entre les rangs ; texte de la meme etiquette au manuel du TBM 980.
    Le decor est projete a plat sur un cylindre de rayon R : dessine d'abord developpe, puis resserre vers les bords pour garder des lettres egales."""
    l, h = 1.968, 1.20; u = PPP * SUR; A = 2 * R * math.asin(l / 2 / R); im = _toile(A, h, (229, 227, 220)); d = ImageDraw.Draw(im); n = (26, 26, 28); g = _police("arialbd.ttf", .070 * u); q = _police("arialbd.ttf", .058 * u); p = _police("arialbd.ttf", .046 * u); X = lambda f: (.05 + f * (A - .10)) * u
    c = lambda x, y, t, f: d.text((X(x), y * u), t, font=f, fill=n, anchor="mm")
    def titre(y, t, x0, x1): _ligne(d, X(x0), y * u, t, g, n, X(x1) - X(x0))
    for x in (.245, .620): d.line((X(x), .37 * u, X(x), 1.14 * u), fill=(196, 194, 187), width=round(.006 * u))
    titre(.115, "NOSE LANDING GEAR", .17, .82); titre(.245, "COLD TIRE INFLATION PRESSURE", .0, 1.0)
    for y, a, b, V in ((.44, "ON", "WHEELS", ("6.7", "7.1", "98", "103")), (.90, "ON", "JACKS", ("6.5", "6.8", "94", "99"))):
        c(.112, y - .015, a, q); c(.112, y + .105, b, q)
        for x, v, m in zip((.350, .520, .720, .895), V, ("MIN", "MAX") * 2): c(x, y, v, q); c(x, y + .120, m, p)
    c(.435, .735, "BAR", q); c(.807, .735, "PSI", q)
    a = np.asarray(im, np.float32); W = round(l * u); x = (np.arange(W) + .5) / u - l / 2; s = (R * np.arcsin(np.clip(x / R, -1, 1)) + A / 2) * u - .5; i = np.clip(np.floor(s).astype(int), 0, a.shape[1] - 2); w = (s - i)[None, :, None]; _finit(Image.fromarray((a[:, i] * (1 - w) + a[:, i + 1] * w).clip(0, 255).astype(np.uint8)), dossier, "bas_gonflage")


def reference(dossier):'''),
('l, h = 1.04, .17; im = _toile(l, h, (227, 227, 226));', 'l, h = 1.04, .17; im = _toile(l, h, BLANC);'),
('os.makedirs(dossier, exist_ok=True); pression(dossier); reference(dossier)', 'os.makedirs(dossier, exist_ok=True); pression(dossier); gonflage(dossier); reference(dossier)'),
])
