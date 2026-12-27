# famille.py : le relief de la planche des trains garde la definition de la couleur (4096), les autres sont a la moitie ; sans effet tant que peindre.py n'a pas recu assembleur/peindre_relief_entier.py
R = [
('''MINI = dict(W=.13, Y=.09, J=.06, X=.06, P=.06)                                           # largeur minimale d'un ilot, en pouces : trois pixels
''', '''MINI = dict(W=.13, Y=.09, J=.06, X=.06, P=.06)                                           # largeur minimale d'un ilot, en pouces : trois pixels
MOITIE_NORM = "WYXP"                                                                  # relief a la moitie de la couleur ; celui des trains (J) garde la pleine definition : lettres du pneu, fonderies (lu par peindre.py)
'''),
]
