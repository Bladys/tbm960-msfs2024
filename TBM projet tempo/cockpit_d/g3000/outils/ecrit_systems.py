"""Assemble config/systems_extrait.cfg : electricite (noms de la zone comportements), radios, pilote automatique.
   Relancer apres tout changement de comportements/electricite_proposee.cfg."""
import os, sys, time
sys.path.insert(0, 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils')
import electricite as E
B = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/'
src = open(B + 'comportements/electricite_proposee.cfg', encoding='utf8').read()
els = E.lire(B + 'comportements/electricite_proposee.cfg'); err, noms, _ = E.controle(els)
if err: sys.exit('section refusee : ' + '; '.join(err))
corps = src[src.index('\n[ELECTRICAL]') + 1:].rstrip()
avant_bus = '''; ---------- Barres [O p792-806] ----------
; BusPrincipal  barre principale : batterie, génératrice principale, génératrice de secours, groupe de parc
; BATT_BUS      toujours vivante : éclairage de secours, GND CLR, ACCESS, EPS [O p794, p802]
; ESS_BUS_1, 2  ce qui reste quand ESS BUS TIE est sur EMER [O p794, p806]
; BUS_1 à 4     reliées à la barre principale tant que ESS BUS TIE est sur NORM [O p798] ; BUS_5 existe et n'alimente rien [O p805]
; ESS BUS TIE sur EMER = ouvrir Ligne_TIE (ELECTRICAL_LINE_CONNECTION_SET) ; c'est la zone comportements qui l'envoie
'''
corps = corps.replace('bus.1 = Name:BusPrincipal', avant_bus + 'bus.1 = Name:BusPrincipal', 1)
corps = corps.replace('circuit.1 = ', '''; ---------- Circuits ----------
; Les quatorze circuits « Circuit... » de l'avion actuel gardent leur nom et leur rang dans leur type : les feux et le moteur les citent.
; Écrans et capteurs du G3000 : panel.xml les lit par leur nom, « CIRCUIT ON:'Circuit_PFD_1'_n ».
circuit.1 = ''', 1)
corps = corps.replace('line.1 = ', '''; ---------- Lignes ----------
; Un disjoncteur du panneau = une ligne du même nom, avec son calibre [O p800-803 ; calibres lus sur les photos du panneau].
; Tirer un disjoncteur : ELECTRICAL_LINE_BREAKER_TOGGLE sur sa ligne ; état : LINE BREAKER PULLED:'Ligne_PFD_1'_n.
line.1 = ''', 1)
tete = '''; TBM 960 : extraits de systems.cfg pour le poste détaillé et le G3000
; OÙ LES POSER : common\\config\\systems.cfg. Chaque section ci-dessous remplace la section de même nom ; ne rien changer d'autre.
;   [STALL_WARNING] : garder type = 2, mesuré bon dans le jeu.
; [O pNNN] manuel, page du PDF  [D] documentation  [E] notre choix
; Écrit par g3000/outils/ecrit_systems.py le %s, à partir de comportements/electricite_proposee.cfg (%d éléments, contrôle sans erreur :
;   noms uniques, numéros suivis, une ligne et une seule par circuit, batterie, génératrice et groupe).

; ====================================================================== ÉLECTRICITÉ
''' % (time.strftime('%d/%m/%Y %H:%M'), len(els))
fin = '''

; ====================================================================== RADIOS
[RADIOS]
; inchangé : une boîte audio, deux COM, deux NAV avec alignement de descente, pas d'ADF, un transpondeur, balises
; Le second transpondeur du vrai avion n'a pas d'équivalent : le jeu n'en gère qu'un [D]
Audio.1 = 1
Com.1 = 1, 1
Com.2 = 1, 1
Nav.1 = 1, 1, 1
Nav.2 = 1, 1, 1
Adf.1 = 0, 0
Transponder.1 = 1
Marker.1 = 1

; ====================================================================== PILOTE AUTOMATIQUE
[AUTOPILOT]
; Le G3000 v2 calcule lui-même les ordres ; le jeu tient l'assiette et l'inclinaison demandées [D page G3000 Autopilot]
autopilot_version = 2
autopilot_available = 1
flight_director_available = 1
; 0 obligatoire avec le G3000 v2 : l'automanette passe par un greffon [D]. La nôtre reste à écrire
autothrottle_available = 0
; 700 ft/min en ft/s [E], valeur déjà en place
default_vertical_speed = 11.667
; 2 et 2 : fortement conseillé avec le G3000 v2 [D]
pitch_pid_reset_mode = 2
roll_pid_reset_mode = 2
; Assiette : plus grande valeur que panel.xml peut demander (20 degrés). Attention : 0 par défaut [D], l'avion ne monterait pas
max_pitch = 20
max_pitch_acceleration = 1
max_pitch_velocity_lo_alt = 2
max_pitch_velocity_hi_alt = 1.5
max_pitch_velocity_lo_alt_breakpoint = 20000
max_pitch_velocity_hi_alt_breakpoint = 28000
; Inclinaison : 25 degrés ; la demi-inclinaison (15 degrés) est réglée dans panel.xml, pas ici [D]
max_bank = 25
; Avion lourd à rouler, comme demandé : 3 degrés par seconde, départ progressif [E, défauts de la documentation]
max_bank_velocity = 3
max_bank_acceleration = 1.8
; TO/GA : barres à 8 degrés [E, défaut]
pitch_takeoff_ga = 8
; Mode VS : de -4 000 à +4 000 ft/min, étendue du variomètre [E]. Sous 2 000 ft AGL, le manuel interdit plus de 2 000 ft/min en descente [O p51]
min_vertical_speed_ref = -4000
max_vertical_speed_ref = 4000
; Mode FLC : de 80 kt (plus basse vitesse d'approche [O 5.14]) à 266 kt, VMO [O p38]
min_IAS_ref = 80
max_IAS_ref = 266
min_Mach_ref = 0.2
max_Mach_ref = 0.74
; Amortisseur de lacet : 1 au départ, à régler en vol [E]. À 0, la touche YD n'aurait aucun effet
yaw_damper_gain = 1
; Un grand coup de manche pendant plus d'une seconde déconnecte [D, défaut]
auto_disengage_with_pilot_input = 1
'''
D = B + 'g3000/config/systems_extrait.cfg'
open(D + '.neuf', 'w', encoding='utf8', newline='\n').write(tete + corps + fin); os.replace(D + '.neuf', D)
print('ecrit', D, len(els), 'elements')
