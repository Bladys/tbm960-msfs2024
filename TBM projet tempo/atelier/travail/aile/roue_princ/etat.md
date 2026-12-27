# roue_princ : état (mis à jour 14:27) : module écrit, construit, contrôlé (25 968 triangles sur 26 000, RESULTAT : conforme)
- Fait : pieces_aile_roue_princ.py (30 objets, 2 étiquettes), dessins_aile_roue_princ.py ; quatre tours de comparaison (photo Daher b, traits Parker) ; croisements roue 24 positions sur 120° = 0 ; train et amorti avec jambe, puits, peau ; lettres du pneu en deux jeux (cote g et d) pour rester lisibles après miroir.
- Reste (voisins) : G.RACCORD_FREIN trop bas : passer à P3(80.35, ESSIEU[1]+4.15, A_JAMBE+3.75), la jambe et le coude suivent seuls (essai_raccord.py) ; d'ici là le flexible de fourche entre dans le flanc du frein.
- Reste (ici, facultatif, budget plein) : embrèvements autour des fentes du disque, rivets cachés, congés fins de JANTE_EXT, dos des épaules du frein (0,1 à 0,2 in en dedans).
- Repère : ROUE = repere((76.70, y, a de G.ESSIEU), (1,0,0), (0,0,-1)) : X arrière, Y haut, Z extérieur ; JANTE = ROUE tournée de +52° ; FREIN = ROUE à Z +4.13.
- Empilement x : lèvre 73.77, bout du moyeu fuselage 74.29, milieu du pneu 76.435, plateau 78.81-78.94, disque 79.07-79.45, plateau de pression 79.57-79.70, bout de couronne 79.60, dos du frein 79.745, face du frein 80.83.
- Jeux mesurés (in) : pneu/plafond de poche 0,36 (train 1) ; pneu/bord d'ouverture 0,32 (train 0,7) ; jante/essieu 0,32 ; clés/fourche 0,35 ; pneu/fourche 0,64.
- Outils : croise.py (croisements), jeux.py (jeux), voirb.py + cote_a_cote.py (photo b), lignes.py + ecarts.py (traits Parker) ; collisions.py compte à tort AILE_EXTRADOS et PUITS_TRANCHEE (coques ouvertes).
- partie1 à 4.py, n1 à n4.py, maj.py et outils_repris.txt sont des brouillons dépassés : ne pas s'en servir. cache/ = maillage du frein déjà calculé, se refait seul.
