# Module volet : état (mis à jour 14:15)
- FAIT : 11 objets, 9 552 triangles, controle « conforme ». Corps, nez relevé de 16 mm au-dessus du chariot I, parois, plaques de bout prolongées jusqu'au joint des carénages, vis sombres (2 + 2), fentes noires, doublure C rétrécie, bande du nez, mèche.
- Bout externe : la plaque (face à t = 24,3) descend 16,5 à 10,4 mm sous l'intrados par-dessus le flanc du carénage E (photos N755JG, T7-LCNH, F-WWRR) ; elle couvre les deux vis en double de mecavolet (à supprimer chez lui).
- Bout interne : suit PLANS["volet_i"]. À -32 : 7,3 mm d'écart moyen au bord DGA ; à -62 (essai privé t62, construire_t62.py) : 2,3 mm, 0 intersection avec mecavolet et peau. DEMANDE : volet_i -62, fixe_i -68 (peau supprime alors son talon).
- Contacts : croise.py (triangle contre triangle, 10 positions) = 0 couple ; collisions.py = 9 couples, tous avec les nappes ouvertes AILE_EXTRADOS et AILE_FOND_SPOILER (faux positifs).
- Mesures : trait noir externe +3,6 mm en moyenne (5,8 maxi), vis 8 px (N755JG) ; course du bord de fuite -155/-276 mm (interne), -98/-194 (externe).
- NON FAIT : échancrure E oblique (18 mm au nez), même recouvrement au bout interne (lèvre de 3 mm du carénage I), nez commun 7 mm trop maigre.
