# pieces_aile_peau.py (fichier de l'auteur des ailes) : le bord plie de l'ouverture du train est peint comme le dessous d'aile ; il faisait un anneau blanc autour des portes fermees et de la poche, tres visible en livree noire
# a lancer :  "$PY" refonte/train_principal/outils/remplace.py refonte/atelier/aile/pieces_aile_peau.py refonte/train_principal/assembleur/bord_train_peau.py
R = [
('''[(.18, -.014), (-.025, -.014), (-.025, -.13), (-.005, -.13), (-.005, -.014)], "composite_blanc", boucle=False, bord=(3., 3.))''',
 '''[(.18, -.014), (-.025, -.014), (-.025, -.13), (-.005, -.13), (-.005, -.014)], "fuselage_ext", boucle=False, bord=(3., 3.))'''),
]
