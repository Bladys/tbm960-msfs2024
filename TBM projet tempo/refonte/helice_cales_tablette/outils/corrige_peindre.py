# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"
remplace(S + "peindre.py", [
('''"""Peint les pales, l'autocollant et la plaque du cylindre, puis assemble les textures finales.
python peindre.py <dossier de travail> <dossier texture>      (numpy, pillow, scipy)"""''', '''"""Peint les pales, l'autocollant et la plaque du cylindre, puis assemble les textures finales.
python peindre.py <dossier de travail> <dossier texture>      (numpy, pillow, scipy)
Couleur 4096 ; occlusion, rugosite, metal et relief 2048 (PLEIN=1 dans l'environnement : tout en 4096). Chaque image est ecrite a cote puis mise en place d'un coup : les anciennes sont des liens partages avec les copies stables."""'''),
('''# peinture de base noir satine
base = np.array([.0181, .0184, .0192], np.float32)
c = base * (1 + .05 * n_gr + .035 * n_mo + .035 * n_fin)[..., None]
rug = .405 + .009 * n_gr + .009 * n_mo + .009 * n_fin
''', '''# peinture de base : noir satine devant ; derriere, face que voit le pilote, noir mat contre l'eblouissement. Teinte et brillant unis : ni nuage, ni difference quand la livree recopie un carreau de peinture
RUG_AV, RUG_AR = .40, .78
base = np.array([.0181, .0184, .0192], np.float32); mat_ar = np.clip(.5 - S * PX / 2.5, 0, 1).astype(np.float32)[None, :]      # 1 derriere, 0 devant ; limite sur le bord d'attaque
c = (base * (1 - mat_ar[..., None]) + np.array([.0200, .0202, .0208], np.float32) * mat_ar[..., None]) * (1 + .006 * n_fin)[..., None]
rug = RUG_AV + (RUG_AR - RUG_AV) * mat_ar + .003 * n_fin
'''),
('''bla = np.array([.600, .600, .575], np.float32) * (1 + .010 * n_mo + .006 * n_gr)[..., None]
''', '''bla = np.array([.600, .600, .575], np.float32) * (1 + .004 * n_mo)[..., None]
'''),
('''c *= (1 + .14 * film)[..., None]; rug = rug * (1 - film) + (.47 + .010 * n_mo) * film; h += .0018 * rampe(d_film, .02)
cd = np.array([.0205, .0206, .0208], np.float32) * (1 + .06 * n_gr + .04 * n_mo)[..., None]
c = c * (1 - deg[..., None]) + cd * deg[..., None]; rug = rug * (1 - deg) + (.52 + .012 * n_gr + .012 * n_mo + .03 * rampe(d_tapis, .1)) * deg
''', '''c *= (1 + .14 * film)[..., None]; rug = rug * (1 - film) + (np.maximum(rug, .50)) * film; h += .0018 * rampe(d_film, .02)
cd = np.array([.0205, .0206, .0208], np.float32) * (1 + .012 * n_mo + .010 * n_fin)[..., None]
c = c * (1 - deg[..., None]) + cd * deg[..., None]; rug = rug * (1 - deg) + (.56 + .16 * mat_ar + .008 * n_mo + .03 * rampe(d_tapis, .1)) * deg      # caoutchouc : plus mat que la laque de devant (photo 4ycod7) ; repeint en mat derriere
'''),
('''cb = np.array([.300, .299, .294], np.float32) * (1 + .025 * n_mo + .02 * n_gr)[..., None] * (1 - .25 * imp)[..., None]
''', '''cb = np.array([.300, .299, .294], np.float32) * (1 + .010 * n_mo)[..., None] * (1 - .25 * imp)[..., None]
'''),
('''    im = Image.open(os.path.join(T, nom + ".png")).convert(mode)
''', '''    im = Image.open(os.path.join(T, nom + ".png")).convert(mode)                   # une cuisson d'essai (ATLAS=1024 ou 2048) est agrandie
'''),
('''def ecris(a, nom, dossier=SORTIE):
    os.makedirs(dossier, exist_ok=True); a = np.clip(a[::-1] * 255 + .5, 0, 255).astype(np.uint8); Image.fromarray(a).save(os.path.join(dossier, nom), optimize=False, compress_level=6)
    print("  ", nom, a.shape)
''', '''def reduit(a, relief=False):
    """Moitie de la taille, moyenne de quatre pixels ; un relief est remis a la longueur 1."""
    a = .25 * (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2])
    if relief:
        n = a * 2 - 1; a = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6) * .5 + .5
    return a


def ecris(a, nom, dossier=SORTIE):
    if a.shape[0] == 4096 and not nom.endswith("_ALBD.png") and not os.environ.get("PLEIN"):
        a = reduit(a, nom.endswith("_NORM.png"))
    os.makedirs(dossier, exist_ok=True); a = np.clip(a[::-1] * 255 + .5, 0, 255).astype(np.uint8); f = os.path.join(dossier, nom); Image.fromarray(a).save(f + ".neuf", "PNG", optimize=False, compress_level=6); os.replace(f + ".neuf", f)
    print("  ", nom, a.shape)
'''),
('''coul = mc.copy(); coul[:, :L] = srgb(c)
''', '''ombre = np.clip(ma / .42, 0, 1); ombre = .22 + .78 * ombre * ombre * (3 - 2 * ombre)      # fond des decoupes : noir en photo ; l'occlusion seule laisse passer trop de ciel dans le jeu
coul = srgb(lineaire(mc) * ombre[..., None]); coul[:, :L] = srgb(c)
'''),
('''occ = .12 + .88 * ma; occ[:, :L] = np.maximum(occ[:, :L], .35)
''', '''occ = .04 + .96 * ma; occ[:, :L] = np.maximum(occ[:, :L], .35)
'''),
])
remplace(S + "finaliser.py", [
('''    m = M["cone"] if o["groupe"] == "CONE" else M["interne"] if o["groupe"] == "INTERNE" else M["helice"]
''', '''    m = M["cone"] if o["groupe"] == "CONE" else M["helice"]
'''),
('''bpy.data.collections["INTERNE"].hide_render = False
''', ''),
])
