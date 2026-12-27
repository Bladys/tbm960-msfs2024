"""Listes de controle affichees par le G3000 : ecrit greffons/pret/TBM960_Checklist.xml (balise <Checklist><File> de panel.xml).
   Redaction a nous, abregee : les faits (valeurs, ordre utile, noms des commandes) viennent du manuel, pages citees ; ce n'est pas la liste officielle.
   Format : page « G3000 Electronic Checklists » de la documentation Working Title. En anglais, comme tous les ecrans de l'avion.
   Une ligne : (sujet, action) ; ("*", texte) note ; ("!", texte) mise en garde en jaune ; ("#", texte) sous-titre ; ("+", sujet, action) ligne en retrait ; (">", liste, texte) renvoi."""
import os, sys, xml.etree.ElementTree as X
from xml.sax.saxutils import escape
NORMAL = [
 ("cockpit", "Cockpit Preparation", "p286, p287", [
  ("Doors", "LOCKED"), ("Emergency exit pin", "OUT"), ("Oxygen, crew masks", "ON, TESTED"), ("Crash lever", "DOWN"), ("Engine mode", "OFF"), ("Throttle", "IDLE"),
  ("Parking brake", "SET"), ("Gear lever", "DOWN"), ("Bleed, fan", "OFF"), ("Fuel tank selector", "LEFT OR RIGHT"), ("Static source, ram air", "PUSHED IN"), ("ESS bus tie", "NORM"), ("Circuit breakers", "IN")]),
 ("before-start", "Before Start", "p288", [
  ("Crash lever", "UP"), ("Source", "BATT OR GPU"), ("Generator", "MAIN"), ("Test button", "PRESS"), ("Voltage", "ABOVE 24.5 V"), ("*", "About 28 V is expected with ground power."),
  ("Pitot heat, separator, bleed", "OFF"), ("Ground feather", "OFF, GUARDED"), ("Fuel selection", "MAN"), ("Fuel on board", "CHECKED"), ("Flaps", "UP"), ("CAS messages", "REVIEWED")]),
 ("start", "Engine Start", "p289, p290", [
  ("Throttle", "IDLE"), ("Ignition", "AUTO"), ("Engine mode", "RUN"), ("Auxiliary pump", "AUTO, RUNNING"), ("Propeller area", "CLEAR"), ("Starter", "ON FOR 2 S"), ("ITT, Ng, oil pressure", "RISING"),
  ("!", "ITT above 850 \u00b0C: hold the starter switch on ABORT for 2 seconds."), ("Starter above 45 % Ng", "OFF BY ITSELF"), (">", "aborted-start", "Start stopped: Aborted Start")]),
 ("after-start", "After Start", "p292, p293", [
  ("#", "With ground power"), ("Source", "BATT"), ("Ground feather", "ON"), ("Ground unit below 400 rpm", "UNPLUGGED"), ("Ground feather", "OFF"),
  ("#", "All starts"), ("Idle warm-up", "2 MINUTES"), ("Fuel selection", "AUTO, SHIFT TESTED"), ("Autopilot, trims", "ON, TESTED"), ("Standby generator", "TESTED"), ("*", "Test it when the main load is below 80 A."),
  ("Generator", "MAIN"), ("Bleed", "AUTO"), ("Fan, cabin temperature", "SET")]),
 ("taxi", "Taxi", "p294", [
  ("Standby instrument", "AGREES"), ("De-ice systems", "TESTED, AUTO"), ("Inertial separator", "ON"), ("Flight controls", "FREE"), ("Flight plan, landing field", "SET"), ("Taxi lights", "ON")]),
 ("before-takeoff", "Before Takeoff", "p295, p296", [
  ("Landing, NAV, strobe lights", "ON"), ("Pitot and stall heat", "ON"), ("Trims", "TAKEOFF BAND"), ("Flaps", "TO"), ("Fuel balance", "WITHIN 15 GAL"), ("Battery charge", "BELOW 50 A"), ("Bleed", "AUTO"),
  ("Altimeters, selected altitude", "SET"), ("Takeoff distance, VR", "CHECKED"), ("*", "Both are worked out on the TOLD pages."), ("Inertial separator", "AS NEEDED"), ("*", "Separator on: less torque may be available."), ("CAS messages", "REVIEWED")]),
 ("takeoff", "Takeoff and Climb", "p297 a p300", [
  ("Throttle", "FULL FORWARD"), ("Torque", "CHECKED"), ("At VR", "10\u00b0 NOSE UP"), ("Positive climb, below 150 kt", "GEAR UP"), ("Above 115 kt", "FLAPS UP"), ("Autothrottle", "AS NEEDED"),
  ("!", "Not armed for takeoff: engage it only above 1,000 ft over the ground."), ("Separator, de-ice", "AS NEEDED"), ("Cabin pressure", "CHECKED"), ("Fuel, volts, amps", "CHECKED")]),
 ("cruise", "Cruise", "p301", [
  ("Torque, ITT, Ng", "IN THE GREEN"), ("Cabin pressure", "CHECKED"), ("Fuel balance, volts, amps", "CHECKED"), ("Separator, de-ice", "AS NEEDED"), ("Top of descent", "PLANNED")]),
 ("approach", "Descent and Approach", "p302, p303", [
  ("Landing field elevation", "CHECKED"), ("Altimeters, minimums", "SET"), ("Radios, approach", "SET"), ("Fuel balance, volts, amps", "CHECKED"), ("Separator", "ON"), ("De-ice", "AS NEEDED"), ("Landing lights below FL 100", "ON")]),
 ("landing", "Landing", "p304, p305", [
  ("Below 178 kt", "GEAR DOWN, 3 GREEN"), ("Below 178 kt", "FLAPS TO"), ("Below 122 kt", "FLAPS LDG"), ("Final speed", "85 KT"), ("Around 500 ft: AP, YD, AT", "OFF"), (">", "go-around", "Runway not free: Go-Around")]),
 ("go-around", "Go-Around", "p370, p371", [
  ("Go-around button", "PRESS"), ("Throttle", "FULL FORWARD"), ("Attitude", "10\u00b0 NOSE UP"), ("Flaps", "TO"), ("Climbing, 90 kt or more", "GEAR UP"), ("115 kt or more", "FLAPS UP")]),
 ("after-landing", "After Landing", "p306", [
  ("Strobe", "OFF"), ("Taxi lights", "ON"), ("De-ice", "AUTO"), ("Trims", "TAKEOFF BAND"), ("Flaps", "UP"), ("Weather radar", "STANDBY")]),
 ("shutdown", "Shutdown", "p307, p308", [
  ("Parking brake", "SET"), ("Outside lights", "OFF"), ("Oxygen", "OFF"), ("Fuel selection", "MAN"), ("Autopilot, trims", "OFF"), ("Bleed, fan", "OFF"), ("Throttle", "IDLE, 2 MINUTES"), ("Engine mode", "OFF"),
  ("*", "Let the automatic dry motoring finish, if it runs."), ("Fuel tank selector", "OFF"), ("Inertial separator", "OFF"), ("Auxiliary pump", "OFF"), ("Generator", "OFF"), ("*", "The separator needs about 40 seconds to close."), ("Source", "OFF"), ("Crash lever", "DOWN"), ("Standby instrument", "OFF")]),
]
ANORMAL = [
 ("aborted-start", "Aborted Start", "p289, p291", [
  ("Starter", "ABORT FOR 2 S"), ("Cause", "FOUND"), ("*", "Try again only after a weak battery, a closed fuel selector, or a cause outside the engine."), ("Wait before 2nd, 3rd, 4th try", "1, 5, 30 MIN"),
  ("#", "Clearing the engine"), ("Engine mode", "OFF"), ("Auxiliary pump", "NOT RUNNING"), ("Engine crank page", "ON"), ("Starter", "HOLD, 30 S AT MOST"), ("Engine crank page", "OFF")]),
 ("itt-high", "High ITT", "p190", [("Autothrottle", "OFF"), ("Throttle", "BACK TO GREEN"), ("*", "The limit is 850 \u00b0C for 20 seconds.")]),
 ("main-generator", "Main Generator Lost", "p230", [
  ("Generator", "MAIN"), ("Main generator reset", "PRESS"), ("#", "Still lost"), ("Equipment you can do without", "OFF"), ("Generator", "ST-BY"), ("Standby generator reset", "PRESS IF NEEDED"), ("Standby load", "BELOW 100 A")]),
 ("low-voltage", "Low Voltage", "p231", [
  ("Volts, battery amps", "CHECKED"), ("#", "Below 26 V"), ("Equipment you can do without", "OFF"), ("Generator", "ST-BY"), ("Standby generator reset", "PRESS IF NEEDED"), ("Standby load", "BELOW 100 A")]),
 ("gear", "Gear Not Safe", "p210 a p213", [
  ("Speed", "BELOW 150 KT"), ("Gear lever", "DOWN"), ("LDG GEAR breaker", "PULL"), ("Bypass selector under the floor", "PULL, LOCK"), ("Hand pump", "UNTIL IT HARDENS"), ("*", "Up to 110 strokes."), ("Three green lights", "CHECKED"), ("!", "Stay out of icing with the gear down.")]),
 ("separator", "Separator Fault", "p244", [("Icing conditions", "LEAVE NOW"), ("*", "The message comes when the door has not finished moving after 50 seconds.")]),
 ("fuel-pressure", "Fuel Pressure Low", "p144, p145", [
  ("Fuel remaining", "CHECKED"), ("Fuel tank selector", "OTHER TANK"), ("Auxiliary pump", "AUTO"), ("#", "Still low"), ("Auxiliary pump", "ON"), ("Fuel tank selector", "FULLEST TANK"), ("Throttle", "SMOOTH, LOW POWER"), ("Altitude", "BELOW 18,000 FT"), ("Landing", "AS SOON AS POSSIBLE")]),
]
URGENCE = [
 ("failure-low", "Engine Failure, Low", "p109, p110", [
  ("Speed", "100 KT OR MORE"), ("Landing area", "AHEAD"), ("Flaps", "TO"), ("Throttle", "IDLE"), ("Engine mode", "OFF"), ("Fuel tank selector", "OFF"), ("Gear", "DOWN IF TIME ALLOWS"), ("Flaps, before touchdown", "LDG"), ("Crash lever", "DOWN")]),
 ("failure-flight", "Engine Failure, In Flight", "p111, p138", [
  ("Oxygen above 10,000 ft", "ON"), ("Throttle", "IDLE"), ("Engine mode", "OFF"), ("Fuel tank selector", "OFF"), ("Flaps, gear", "UP"), ("Glide", "120 KT"), (">", "air-start", "No fire: Air Start"), (">", "forced-landing", "No restart: Forced Landing")]),
 ("air-start", "Air Start", "p126 a p128", [
  ("Altitude", "BELOW 20,000 FT"), ("Source", "BATT"), ("Generator", "MAIN"), ("*", "The starter cannot run on ST-BY."), ("ESS bus tie", "NORM"), ("Bleed, fan", "OFF"), ("Electrical load", "REDUCED"), ("Fuel tank selector", "LEFT OR RIGHT"), ("Throttle", "IDLE"), ("Engine mode", "OFF, THEN RUN"),
  ("Auxiliary pump", "AUTO, RUNNING"), ("Starter", "ON FOR 2 S"), ("ITT, Ng", "WATCH"), ("!", "ITT is not protected in an air start."), ("Starter above 45 % Ng", "OFF BY ITSELF"), ("Throttle, bleed", "AS NEEDED"), ("Landing", "AS SOON AS POSSIBLE")]),
 ("fire", "Engine Fire", "p130, p132", [
  ("Oxygen above 10,000 ft", "ON"), ("Throttle", "IDLE"), ("Engine mode", "OFF"), ("Fuel tank selector", "OFF"), ("Auxiliary pump", "OFF"), ("Bleed, fan", "OFF"), ("!", "No restart after a fire."), (">", "emergency-descent", "Emergency Descent"), (">", "forced-landing", "Forced Landing"),
  ("#", "On the ground"), ("Crash lever", "DOWN"), ("Everybody", "OUT")]),
 ("smoke", "Smoke in the Cabin", "p133 a p135", [
  ("Masks, goggles", "ON"), ("Faulty equipment", "BREAKER OUT"), ("Fan", "OFF"), ("Equipment you can do without", "OFF"), ("#", "Clearing the smoke"), ("Bleed", "OFF"), ("Dump", "PRESS"), ("Ram air, cabin pressure gone", "PULL"), ("*", "More smoke: push the ram air knob back in."), ("Landing", "AS SOON AS POSSIBLE")]),
 ("emergency-descent", "Emergency Descent", "p137", [
  ("Masks", "ON"), ("Throttle", "IDLE"), ("Attitude", "10 TO 20\u00b0 DOWN"), ("#", "Smooth air"), ("Flaps, gear", "UP"), ("Speed", "266 KT AT MOST"), ("#", "Rough air or damage"), ("Speed", "BELOW 178 KT"), ("Gear", "DOWN")]),
 ("cabin-altitude", "Cabin Altitude", "p152 a p154", [
  ("Masks", "ON"), ("Bleed", "AUTO"), ("Dump", "NORM"), ("Ram air", "PUSHED IN"), ("CPCS and CAB BLEED breakers", "IN"), ("Descend until the cabin is", "BELOW 10,000 FT"), (">", "emergency-descent", "Emergency Descent")]),
 ("forced-landing", "Forced Landing", "p140, p141", [
  ("Throttle", "IDLE"), ("Engine mode", "OFF"), ("Fuel tank selector", "OFF"), ("Auxiliary pump, bleed, fan", "OFF"), ("Dump", "PRESS"), ("Glide", "120 KT"), ("ESS bus tie", "NORM"), ("Gear on firm ground", "DOWN"), ("Gear on water or rough ground", "UP"), ("Flaps, field made", "LDG"), ("Final speed", "85 KT"), ("Crash lever", "DOWN")]),
 ("no-power", "All Electrical Power Lost", "p151", [("Standby instrument", "IN USE"), ("*", "Its own battery lasts one hour."), ("Landing", "AS SOON AS POSSIBLE")]),
]
GROUPES = [("Normal Procedures", "Normal", NORMAL), ("Abnormal Procedures", "Abnormal", ANORMAL), ("Emergency Procedures", "Emergency", URGENCE)]
def xml():
    e = lambda s: ''.join(c if ord(c) < 128 else '&#x%x;' % ord(c) for c in escape(s))
    L = ['<?xml version="1.0" encoding="utf-8"?>', '<!-- TBM 960 : listes de controle du G3000. Ecrit par outils/ecrit_listes.py, ne pas modifier ici.',
         '     Redaction abregee a nous, d\'apres les faits du manuel (pages citees). Pour le simulateur seulement : ce n\'est pas la liste officielle. -->',
         '<Checklist default-group-index="0" default-list-index="0">']
    for nom, onglet, listes in GROUPES:
        L.append('\t<Group name="%s" tab-label="%s">' % (nom, onglet))
        for uid, titre, pages, lignes in listes:
            L += ['\t\t<List uid="%s" name="%s">' % (uid, e(titre)), '\t\t\t<!-- manuel : %s -->' % pages]
            for l in lignes:
                if l[0] == '*': L.append('\t\t\t<Item type="note" indent="1" text-color="silver"><Text>%s</Text></Item>' % e(l[1]))
                elif l[0] == '!': L.append('\t\t\t<Item type="note" indent="1" text-color="yellow"><Text>%s</Text></Item>' % e(l[1]))
                elif l[0] == '#': L.append('\t\t\t<Item type="title"><Text>%s</Text></Item>' % e(l[1]))
                elif l[0] == '>': L.append('\t\t\t<Item type="link"><Target>%s</Target><Text>%s</Text></Item>' % (l[1], e(l[2])))
                else: L.append('\t\t\t<Item type="actionable"><LabelText>%s</LabelText><ActionText>%s</ActionText></Item>' % (e(l[0]), e(l[1])))
            L.append('\t\t</List>')
        L.append('\t</Group>')
    return '\n'.join(L + ['</Checklist>']) + '\n'
def controle(t):
    """regles de la documentation : un seul niveau de listes par groupe, identifiants uniques, renvois existants, au moins une ligne a cocher, sept groupes au plus, couleurs et types connus"""
    r = X.fromstring(t.encode()); assert r.tag == 'Checklist' and 0 < len(r) <= 7; uid = [l.get('uid') for g in r for l in g]; assert len(set(uid)) == len(uid), 'identifiant en double'; n = 0
    for g in r:
        assert g.tag == 'Group' and g.get('name') and len(g)
        for l in g:
            assert l.tag == 'List' and l.get('name') and any(i.get('type') == 'actionable' for i in l), l.get('name')
            for i in l:
                assert i.tag == 'Item' and i.get('type') in ('actionable', 'note', 'title', 'link'); n += 1; assert i.get('text-color', 'white') in ('white', 'silver', 'yellow')
                if i.get('type') == 'link': assert i.find('Target').text in uid, i.find('Target').text
                for k in i: assert k.text and k.text.strip(), (l.get('name'), i.get('type'))
    return len(r), len(uid), n
def ecrit(dossier):
    t = xml(); c = controle(t); p = dossier + 'TBM960_Checklist.xml'; open(p + '.neuf', 'w', encoding='ascii', newline='\n').write(t); os.replace(p + '.neuf', p); print('%-16s %6d octets, %d groupes, %d listes, %d lignes' % (('TBM960_Checklist', len(t)) + c))
if __name__ == '__main__': ecrit('H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/greffons/pret/')
