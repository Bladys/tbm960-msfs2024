# Liste de controle (partie PAQUET)
1. flight_model.cfg : interactive_point (15 valeurs, ordre, unites, types, taux, repere par rapport au Z=-1.10 et reference), max_number, SaveFailure
2. flight_model.cfg : station_load / station_name (types, longueur des noms, max_number_of_stations) ; CG avec 187 lb pilote ; carburant ; limites 14-35.5 %
3. flight_model.cfg : contact points (nez -7.464, sol -54 in, racleur de queue, quilles), assiette et static_cg_height
4. systems.cfg common : circuits types (CIRCUIT_LIGHT_WING/LOGO/RECOGNITION/NAV/STROBE), consumer, supplier DC, lignes, externalpower
5. systems.cfg du module Fuselage : lightdef types, Index, EffectFile (existence, .fx), Node (existe dans chaque LOD), EmMesh, EmMeshMaterialName
6. fusion modulaire : lightdef.0 du train et du fuselage (indices en double entre deux attachments ?), bus, circuits
7. panel.cfg fuselage : VPainting01, size_mm, texture, location, painting00, parametres de Registration.html ; materiau Registration_Number, UV
8. comportements : RPN, modeles de gabarits et parametres, clics au sol, IE_NAME, compile (24 composants), StringID
9. gouvernes : signes et courses
10. noeud d'axe d'helice + attach_to_node
11. exterior.xml : COVER ON, MASTER_BATTERY_ON
12. cameras 20 a 25 : positions, GUID uniques, tangage
13. livrees : texture.cfg fallback, noms, vignettes
14. textes des menus
15. compile : comparaison sources / resultat, layout.json, manifest.json, dates, GUID d'animations, ContentInfo, vignettes
16. ce qui peut faire planter / cacher l'avion
17. hauteur au sol, assiette
