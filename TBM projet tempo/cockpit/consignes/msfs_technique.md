# Domaine msfs_technique

Ton domaine : LE COCKPIT DANS MICROSOFT FLIGHT SIMULATOR 2024, côté technique.
L'avion actuel est « modulaire » (pièces attachées par attached_objects.cfg, modèle commun vide). Lis la documentation officielle (sur le disque, puis https://docs.flightsimulator.com/msfs2024/ ; forum officiel https://devsupport.flightsimulator.com) et réponds avec les pages :
1. Comment ajouter un modèle intérieur à un avion modulaire : modèle « interior », pièces attachées intérieures, caméras de pilote, visibilité extérieur/intérieur, masque de pluie et de givre, ombres, niveaux de détail, budgets (triangles, sommets, matériaux, textures, mémoire) du poste.
2. Les gabarits de comportements pour chaque genre de commande (interrupteur, poussoir, molette, rotacteur, levier, manette à crans, volant, palonnier, disjoncteur, volet de protection, voyant, afficheur) : nom exact, paramètres, exemple court, gabarit de 2024 et non de 2020 ; les événements d'entrée (InputEvent), les info-bulles, la réalité virtuelle, le mode à verrouillage et l'ancien, les sons de clic, les conditions électriques (alimentation d'un voyant, luminosité par rhéostat). Lis les fichiers de C:/MSFS 2024 SDK/ModelBehaviorDefs.
3. L'éclairage : gravures rétroéclairées, potentiomètres, lampes de plafond, textures émissives, unités.
4. Les écrans : textures dynamiques, panel.cfg, instruments en HTML/JavaScript, instruments en WASM, coût en images par seconde.
5. Le pilote et les passagers visibles, les sièges, la marche autour de l'avion et l'entrée dans la cabine.
6. Les sons (projet Wwise), les listes de vérification interactives, l'enregistrement de l'état du poste entre deux vols, la tablette du simulateur.
7. Pièges connus et questions ouvertes. Conclus par une architecture conseillée pour CET avion, fichier par fichier.