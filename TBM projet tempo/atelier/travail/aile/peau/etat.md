# etat du module peau (23/12, 14 h 15) : TERMINE, conforme, 32 926 triangles sur 34 000, 42 objets
- fait : peaux, boudins et vis, plaques, cloison, marche, talon et sa levre, logement du volet, nervures, longeron, joues / encoche / poche du spoiler, baies des rails, joints. Corrections corr2 a corr11 (sauvegardes avant_corrN.bak).
- outils : croise.py (croisements reels ; tour3.sh), karman.py, facettes2.py, superpose.py (hegm2, dga, n694, a980, eb554), cam_riat.npz + sup_riat.py / ortho_zoom.py (dessous, photo XO125), rayon_vue.py (que voit-on a tel pixel), tour4 a tour7.sh (vues).
- mesures : karman extrados .067 au pire (.011 moyen), intrados .026 ; F-HEGM <= .08 in sur boudin et vis hautes ; XO125 calee a .9 px sur 12 plaques, levre basse -.07 in, fente d'aileron -.12 in, precision absolue +-.8 in.
- croisements qui restent, tous chez les voisins ou caches : MVOLET_FERRURES (x 148,8 et 173 sous la peau), MVOLET_VERIN_E et BIELLE_4 (x 195 a 197,5), longeron contre PUITS_*, JAMBE_TOURILLONS, COMMANDE_TAMBOUR_EXT.
- non tranche : ligne en corde x 171 a 172 (N101NX seulement, non modelisee) ; collier du radar 1,3 in trop a l'exterieur (cote commune) ; si fixe_i passe sous -52 mm, le talon disparait tout seul.
- reste possible : bord arriere de la marche a -143,95 ; trou du longeron pour le tambour d'aileron.
