## 10. Contradictions relevées

Les deux versions sont données. La dernière colonne est un choix [E].

{{CONTRADICTIONS}}

Points à lire avec soin, sans contradiction réelle :
- Le levier de coupure est levé au début de la visite avant vol [D 313], baissé à la fin [D 317] et baissé à l'installation à bord [D 328].
- GENERATOR est sur OFF à l'arrêt [D 376] et sur MAIN avant démarrage [D 330].
- FUEL SEL est sur AUTO pour la visite [D 314], sur MAN pour le démarrage [D 331], sur AUTO après [D 341], sur MAN à l'arrêt [D 375].

## 11. Ce qui n'a pas été trouvé

{{INCONNUES}}

## 12. Ce que ça change pour nous

Tout ce chapitre est [E].

1. **Finir la cellule avant les systèmes.** Pas d'essai en vol sans ailes, volets ni train principal. Or chaque étape s'essaie en vol.
2. **Un module unique, dès l'étape 0.** Même vide. Il prouve la chaîne de compilation, qui n'a jamais été essayée ici.
3. **Un banc de mesure avant de régler.** Un petit programme lit les variables une fois par seconde et écrit un tableau. Sans lui, relever 46 points à la main serait bien trop long.
4. **Séparer calcul et image.** Le module écrit des variables L: ; le poste 3D et les écrans les lisent. Une liste commune de noms, fixée au départ, évite de tout refaire. Le fichier `faits_avionique_cas.json` donne déjà la donnée voulue par message.
5. **Prévoir les pièces qui bougent seules** : le sélecteur de réservoir tourne avec le séquenceur, la manette bouge avec l'automanette, la molette de trim avec le pilote automatique. Les leviers de volets et de train, eux, **ne bougent pas** quand HomeSafe agit [D 219].
6. **Voyants à quatre couleurs** : bleu = automatique, vert = marche choisie par le pilote, blanc = arrêt, rouge = panne. Le même anneau doit pouvoir les prendre toutes.
7. **Couper l'usure native du moteur**, ou mettre `max_safe_torque` à 118 au moins.
8. **Passer le SDK en 1.8.2** avant l'air.
9. **Une panne parfaite pour l'essai électrique** : ESS BUS TIE sur EMER, sur batterie. Reste [D 799-802] : PFD gauche, COM 1, NAV/GPS 1, ADC 1, AHRS 1, instruments moteur, jauges, FADEC voie A, transpondeur 1, audio, écran tactile gauche, MD302, masques passagers, signalisation du train, pressurisation 1. Ne marche plus [D 942] : pilote automatique, automanette, dégivrage, train, volets, séquenceur, AUX BP. **Les pitots ne sont plus chauffés** : ils sont sur BUS 1 et BUS 3.
10. **Les hublots** : à moitié sombres quand ils ne sont pas alimentés. C'est l'état normal à froid.
11. **Ne pas recopier un 850, 900, 910, 930 ou 940** : leur démarrage se fait à la main. Seul le 960 a l'interrupteur tenu 2 s, le démarrage automatique et la manette sans grille.
12. **Demander à l'utilisateur**, une seule fois : quel numéro de série prendre pour modèle, et quelles options. Cela fixe les disjoncteurs, les sièges et l'avionique.

## 13. Sources

### 13.1 Documents officiels

| Source | Contenu lu |
|---|---|
| Manuel PIM TBM 960, P/N DMMPIPYEE0EN, éd. 0 rév. 04 | sections 2, 3, 3A, 4, 5, 7 et TR30 |
| Certificat EASA IM.E.008, édition 06 | puissance, couple, régimes, ITT du PT6E-66XT |
| https://docs.flightsimulator.com/msfs2024/retail/ | systèmes électrique, carburant, hydraulique, air ; moteurs ; variables réglables ; événements ; usure ; modules ; notes de version |

### 13.2 Pages publiques lues

{{SOURCES}}

### 13.3 Vu seulement dans des résumés de recherche, page non ouverte

- pmdg.com, page du 737-800 pour MSFS 2024 : pannes et modes de panne.
- tbm.aero et prattwhitney.com : manette unique, démarrage automatique, 5 000 h entre révisions.
- Historique de la gamme : 850 en 2006, 900 en 2014, 930 en 2016.
- Aviation Week, Twin & Turbine, Plane & Pilot, sur le 900 : un seul levier à grille en H pour la puissance, l'hélice et la coupure ; hélice tenue à 2 000 tr/min ; levier de puissance de secours à part.

### 13.4 Refusé ou vide

a2asimulations.com et generalaviationnews.com refusent la lecture ; fenixsim.com rend une page vide. Pas insisté. Le manuel PDF du TBM 850 d'un autre éditeur n'a pas été téléchargé, exprès.

### 13.5 Fichiers de travail

Dans `H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/systemes/` : `txt/` (texte du manuel par section), `img/` (planches), `sdk/` (pages du SDK), `scripts/` (données et assemblage). `scripts/assembler.py` refait ce document et le fichier JSON.
