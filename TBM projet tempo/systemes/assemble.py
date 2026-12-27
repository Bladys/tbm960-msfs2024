# -*- coding: utf-8 -*-
"""Met les systemes dans l'avion : neuf morceaux dans TBM960_HELICE.xml, et les raccords dans TBM960_HELICE.xml et TBM960_POSTE.xml. Se relance sans risque : tout ce qui est entre les reperes est remplace, un raccord deja fait est reconnu."""
import os, sys, re, html
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/systemes")
import rpnc, source
rpnc.TABLES.update(source.TABLES)
M = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/"
DIT = {"SYS_MOTEUR": "Valeurs du moteur pour les écrans et la tablette : température de turbine calée sur les films, Ng, couple, huile, durées de dépassement",
       "SYS_SEQUENCE": "Séquences du FADEC : autotest, départ, interruptions automatiques et leur ventilation de 30 s, ventilation manuelle, attentes du démarreur",
       "SYS_LOI": "Loi de puissance du FADEC : il commande lui-même le régime du générateur de gaz (Ng), selon la manette, l'air et les limites",
       "SYS_MESSAGES": "Messages du moteur et mémoire des dépassements, aux seuils du manuel",
       "SYS_USURE": "Usure : huile, pneus, freins, batterie, démarreur, bougies, filtre, compresseur, partie chaude, hélice",
       "SYS_ENTRETIEN": "Entretien demandé par la tablette : au sol, arrêté, moteur coupé",
       "SYS_VIBRATIONS": "Vibrations : balourd, résonance du bâti moteur (régime estimé), passage des pales, approche du décrochage, roulage",
       "SYS_EFFORTS": "Efforts estimés aux commandes, en livres, pour la tablette",
       "SYS_DEBIT": "Débit de carburant du vrai avion : 147 lb/h au ralenti au sol comme sur le film, droites du manuel ailleurs ; la différence avec le jeu est prise dans les réservoirs",
       "SYS_TENUE": "Tenue à l'arrêt : freins serrés à fond sur piste dure et sèche, l'avion reste en place à pleine puissance, même léger"}
def lit(p): return open(p, encoding="utf-8", newline="").read()
def ecrit(p, s): open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
def bloc(nl):
    L = ["\t\t<!-- SYSTEMES : debut. Ecrit par systemes/assemble.py d'apres systemes/source.py, ne pas corriger ici -->"]; n = 0
    for nom, hz, src in source.COMPOSANTS:
        t = rpnc.Rpnc(source.SIM, source.ECRIT).traduit(src); n += len(html.unescape(t))
        L += ["\t\t<!-- %s -->" % DIT[nom], '\t\t<Component ID="%s">' % nom, '\t\t\t<UseTemplate Name="ASOBO_Update_Template">', "\t\t\t\t<UPDATE_FREQUENCY>%d</UPDATE_FREQUENCY>" % hz, "\t\t\t\t<UPDATE_CODE>"]
        L += ["\t\t\t\t\t" + x for x in t.split("\n")] + ["\t\t\t\t</UPDATE_CODE>", "\t\t\t</UseTemplate>", "\t\t</Component>"]
    L.append("\t\t<!-- SYSTEMES : fin -->"); return nl.join(L) + nl, n
def raccord(s, ancien, neuf, nom):
    if s.count(neuf) == 1 and (ancien not in neuf) and s.count(ancien) == 0: return s
    if s.count(neuf) == 1 and ancien in neuf: return s
    assert s.count(ancien) == 1, (nom, s.count(ancien)); print("   raccord :", nom); return s.replace(ancien, neuf)
# --- helice
p = M + "TBM960_HELICE.xml"; s = lit(p); nl = "\r\n" if "\r\n" in s else "\n"; b, n = bloc(nl)
if "SYSTEMES : debut" in s: s = re.sub(r"\t\t<!-- SYSTEMES : debut.*?<!-- SYSTEMES : fin -->\r?\n", lambda m: b, s, flags=re.S)
else: assert s.count("\t</CompileBehaviors>") == 1; s = s.replace("\t</CompileBehaviors>", b + "\t</CompileBehaviors>")
s = raccord(s, "(A:FUELSYSTEM VALVE SWITCH:1, Bool) ! and if{ 1 (&gt;K:FUELSYSTEM_VALVE_OPEN) }", "(A:FUELSYSTEM VALVE SWITCH:1, Bool) ! and (L:1:TBM960_VENTIL_T, number) 0 == and (L:1:TBM960_VENTIL_MANUELLE, number) ! and (L:1:TBM960_U_BOUGIES, number) 100 &lt; and if{ 1 (&gt;K:FUELSYSTEM_VALVE_OPEN) }", "vanne fermee pendant une ventilation")
ecrit(p, s); print("TBM960_HELICE.xml : %d caracteres de systemes, fichier %d" % (n, len(s)))
# --- depuis la relecture, les raccords du poste sont poses par relecture_070/applique_poste.py : il n'y a plus rien a y changer ici
if "TBM960_ALARME_TRAIN" in lit(M + "TBM960_POSTE.xml"):
    import xml.dom.minidom
    for f in ("TBM960_HELICE.xml", "TBM960_POSTE.xml"): xml.dom.minidom.parseString(lit(M + f).encode("utf-8")); print("XML valide :", f)
    sys.exit(0)
# --- poste
p = M + "TBM960_POSTE.xml"; s = lit(p); nl = "\r\n" if "\r\n" in s else "\n"
s = raccord(s, "l3 (L:1:TBM960_POSTE_PRET, number) 50 &lt; or l1 and l2 or if{", "l3 (L:1:TBM960_POSTE_PRET, number) 50 &lt; or l1 and l2 (L:1:TBM960_VENTIL_T, number) 0 == and (L:1:TBM960_VENTIL_MANUELLE, number) ! and or if{", "une ventilation manuelle ne met pas ENGINE MODE sur RUN")
a = nl.join(["\t\t\t\t\t(L:1:TBM960_ENGINE_MODE, number) (L:1:TBM960_SELECTEUR, number) 2 != and (A:CIRCUIT ON:'CircuitPanneau'_n, Bool) and if{",
             "\t\t\t\t\t\t(A:GENERAL ENG STARTER ACTIVE:1, Bool) if{ 20 (&gt;L:1:TBM960_MOTEUR_CMD, number) 1 (&gt;L:1:TBM960_ARRET_POSTE, number) }",
             "\t\t\t\t\t\tels{ (A:GENERAL ENG COMBUSTION:1, Bool) ! if{ (A:TURB ENG IGNITION SWITCH EX1:1, Enum) ! if{ 1 (&gt;K:TURBINE_IGNITION_SWITCH_SET1) } 1 (&gt;K:STARTER1_SET) } }", "\t\t\t\t\t}"])
c = nl.join(["\t\t\t\t\t(A:CIRCUIT ON:'CircuitPanneau'_n, Bool) if{",
             "\t\t\t\t\t\t(A:GENERAL ENG STARTER ACTIVE:1, Bool) if{ (L:1:TBM960_FADEC_ETAT, number) 3 == if{ 1 (&gt;L:1:TBM960_ABANDON_DEMANDE, number) } els{ 20 (&gt;L:1:TBM960_MOTEUR_CMD, number) 1 (&gt;L:1:TBM960_ARRET_POSTE, number) } }",
             "\t\t\t\t\t\tels{ (A:GENERAL ENG COMBUSTION:1, Bool) ! (L:1:TBM960_U_DEMAR, number) 100 &lt; and (L:1:TBM960_U_BATT, number) 100 &lt; (A:EXTERNAL POWER ON:1, Bool) or and if{",
             "\t\t\t\t\t\t\t(L:1:TBM960_ENGINE_MODE, number) if{ (L:1:TBM960_SELECTEUR, number) 2 != if{ (A:TURB ENG IGNITION SWITCH EX1:1, Enum) ! if{ 1 (&gt;K:TURBINE_IGNITION_SWITCH_SET1) } 1 (&gt;K:STARTER1_SET) } }",
             "\t\t\t\t\t\t\tels{ 1 (&gt;L:1:TBM960_VENTIL_MANUELLE, number) 0 (&gt;L:1:TBM960_ARRET_POSTE, number) 1 (&gt;K:STARTER1_SET) } } }", "\t\t\t\t\t}"])
s = raccord(s, a, c, "STARTER : depart, abandon, ventilation manuelle")
s = raccord(s, "<TOOLTIPS_TITLE>'STARTER : démarrer, ou abandonner'</TOOLTIPS_TITLE>", "<TOOLTIPS_TITLE>'STARTER : démarrer, ou abandonner. ENGINE MODE sur OFF : ventilation 30 s'</TOOLTIPS_TITLE>", "infobulle du STARTER")
s = raccord(s, "<!-- STARTER, à rappel : lance le démarreur ; un second appui abandonne.", "<!-- STARTER, à rappel : lance le démarreur ; un second appui abandonne, le FADEC ventile alors 30 s ; ENGINE MODE sur OFF : ventilation manuelle de 30 s ; refusé si le démarreur ou la batterie est hors d'usage.", "commentaire du STARTER")
v = ["\t\t<!-- La planche tremble : TBM960_VIB_X et _Y, en millimetres, viennent des systemes (TBM960_HELICE.xml). Mouvements de 5 mm de part et d'autre, repos au milieu -->", '\t\t<Component ID="POSTE_VIBRATION">']
for axe in "XY": v += ['\t\t\t<UseTemplate Name="ASOBO_GT_Anim_Template">', "\t\t\t\t<ANIM_NAME>POSTE_VIB_%s</ANIM_NAME>" % axe, "\t\t\t\t<ANIM_CODE>(L:1:TBM960_VIB_%s, number) 10 * 50 +</ANIM_CODE>" % axe, "\t\t\t\t<ANIM_LAG>0</ANIM_LAG>", "\t\t\t</UseTemplate>"]
v += ["\t\t</Component>"]
if "POSTE_VIBRATION" not in s: assert s.count("\t</CompileBehaviors>") == 1; s = s.replace("\t</CompileBehaviors>", nl.join(v) + nl + "\t</CompileBehaviors>"); print("   raccord : vibration de la planche")
ecrit(p, s); print("TBM960_POSTE.xml : fichier %d" % len(s))
import xml.dom.minidom
for f in ("TBM960_HELICE.xml", "TBM960_POSTE.xml"): xml.dom.minidom.parseString(lit(M + f).encode("utf-8")); print("XML valide :", f)
