# peindre.py : une famille peut garder le relief a la definition de la couleur pour certaines planches (FA.MOITIE_NORM = lettres dont le relief est a la moitie ; sans elle, rien ne change)
# a lancer :  "$PY" refonte/train_principal/outils/remplace.py refonte/atelier/commun/peindre.py refonte/train_principal/assembleur/peindre_relief_entier.py
R = [
('''MOITIE = getattr(FA, "MOITIE", "".join(JEUX)); VARIANTES''',
 '''MOITIE = getattr(FA, "MOITIE", "".join(JEUX)); MOITIE_NORM = getattr(FA, "MOITIE_NORM", MOITIE); VARIANTES'''),
('''ecris(demi(nor[fond], True) if red else nor[fond], sortie, "NORM", SORTIE)''',
 '''ecris(demi(nor[fond], True) if L in MOITIE_NORM else nor[fond], sortie, "NORM", SORTIE)'''),
]
