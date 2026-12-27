# Retour de l'utilisateur sur la copie 5, vue EN JEU (26/12/2026, 00 h 18)
Ses mots : « il faut complètement refaire la cabine et la porte pilote je pense, le logo tbm 960 animé droit etre sur les deux pfd non sur le mfd, mais ça on le fera demain avec les nouvelle bande sonore a remplacer , et ça aussi ça sera demain ».
=> RIEN À LANCER AVANT QU'IL LE DISE. Compiler : redemander.

## Photos (ce dossier) : 16 à 21 = le nôtre ; 22 à 28 = le 930 (référence à comprendre, pas à copier)
- 16 : fente noire entre haut de porte et plafond, et le long du montant ; couture du bord déchirée / dentelée ; petit triangle parasite sur le montant du pare-brise ; grain du cuir trop gros et de taille différente d'une pièce à l'autre ; ouïe du plafond qui montre du bleu (ciel ou reflet, à vérifier) ; masque à facettes.
- 17 : fente sombre tout le long du haut et de l'arrière de la porte ; bourrelet cassé au coin avant ; pastilles vertes à halo sale.
- 18 : bord de porte et cadre ne se suivent pas (jour en amande), pli noir peint qui s'arrête net, contour en segments droits.
- 19 : porte entrouverte ou vue décalée : garniture de porte trop courte, logement de poignée et gâche qui sortent du cadre, vis à moitié dans le vide.
- 20 : vue pilote : bas du montant bosselé, reflets en vagues ; IMMATRICULATION COUPÉE (« N530V' » au lieu de N530VX) sur la planche.
- 21 : GRAND JOUR derrière le montant : on voit le sol dehors entre le panneau du hublot et le montant, du masque jusqu'au bas. Je l'avais annoncé « mince jour » : FAUX, il est large et long.
- 22, 23 : 930 : surface lisse et continue porte + montant, un seul joint fin et régulier, joint de vitre noir d'épaisseur constante, fente courbe propre, pastilles rayées vertes affleurantes.
- 24, 25 : 930 porte ouverte : tranche plate blanche avec découpes, vis laiton, crochets dans leurs logements, gros joint gonflable blanc continu.
- 26, 27, 28 : 930 gâches : platine à coins ronds dans un logement franc, 4 écrous laiton, bec central avec vis de réglage.

## À faire, dans l'ordre
1. COMPRENDRE POURQUOI MES CONTRÔLES ONT DIT « fermé » (vues de contrôle trop peu nombreuses, œil du pilote seulement ?). Refaire d'abord la mesure : jours vus depuis de nombreuses positions de tête, dont celles des photos 16 à 21, porte fermée ; elle doit RETROUVER ces défauts avant toute modélisation.
2. Porte pilote refaite entièrement, avec son cadre et le montant : une seule surface de départ coupée par une même courbe (bords communs), jeu constant, joint continu, tranche avec crochets, gâches, vis. Même taille de grain partout, grain plus fin.
3. Cabine refaite entièrement : parois, hublots, montant arrière, plafond, sièges (qualité de sa photo), jonctions avec la porte.
4. Vérification indépendante (Sonnet 5.6 high) sur les mêmes vues que ses photos, puis EN JEU avant de dire « fini ».
5. Logo TBM 960 animé sur les DEUX PFD, plus sur le MFD : `cockpit_d/g3000/greffons/src/45_demarrage.js` l. 9-10 (`tbm` et `fin` de `mfd` et `pfd`), placement l. 73 à revoir pour la page PFD ; essais `cockpit_d/g3000/essai/j_demarrage.js`.
6. Sons à remplacer : `sons_ftsim_2612/FTSiM-TBM-20-WAV-Bruts.zip` (20 WAV : 11 intérieurs, 9 extérieurs ; niveaux très inégaux ; ordre des boucles != régimes, à mesurer ; pistes 06 et 08 à 44,1 kHz). Tirés du pack FTSiM+ pour TBM 930/850 : usage sur SON PC ; ne pas diffuser sans l'accord du créateur (dit à l'utilisateur).
7. Immatriculation coupée sur la planche (photo 20).
Non signalé par lui, donc non acquis : feux de nuit, pilote auto, roulis, ralenti.

## 26/12, 9 h 52 : son « Go », puis : « A mon avis il faudrait complètement refaire la porte non ? » et « Et la cabine/fuselages est a refaire aussi »
=> porte + cabine + fuselage à refaire. Cause trouvée : quatre pièces d'origines différentes autour de la porte (PORTES 85 garniture de porte, 120/121 cadre, COCKPIT_COQUE 149 montant et plafond, CABINE/FUSELAGE 0/135 paroi), chacune avec son bord. Nouvelle méthode : UNE peau intérieure unique, pare-brise -> fond de cabine, coupée par des courbes communes. Travail dans refonte/porte6/. Extérieur du fuselage : défauts pas encore montrés, capture demandée.
FAIT 26/12 10 h 05 : logo animé sur PFD 1 et 2 (essais 44+89+9+36 bons, 0 faux ; greffons/pret à jour, pris par la prochaine intégration) ; MFD = GARMIN puis page à 17 s.
FAIT 26/12 10 h 08 : plaque : le numéro n'est pas coupé, son X s'efface à moitié ; rien ne le cache dans le modèle, cause probable = film à 0,08 mm de la plaque. `cockpit_d/integration/outils/exporte.py` le relève à 0,5 mm. À VÉRIFIER : à l'export (message « relevee »), puis en jeu.
EN COURS : sons (agent, dossier sons_ftsim_2612), peau unique (workflow wf_f76c2a1e-092).

## 26/12, vers 10 h 15 : « En vrai le fuselage est bon, mais c'est l'intérieur qui me gène, la cabine et le poste pilote »
=> NE PAS refaire l'extérieur du fuselage. Priorité : intérieur, cabine ET poste pilote (porte et parois déjà en cours ; ensuite reste du poste, sièges, meubles d'après refonte/porte6/EXAMEN_INTERIEUR.md).
- 26/12 11 h 30 : l'utilisateur redemande la prise de main du montant de la porte et l'étiquette HANDLE HERE : à vérifier sur chaque rendu avant de compiler.
