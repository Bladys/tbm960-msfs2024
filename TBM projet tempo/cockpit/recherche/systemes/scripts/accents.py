# -*- coding: utf-8 -*-
# Remet les accents dans les textes de donnees_1.py (écrits sans accents) et les unités en degrés
import re, copy
import donnees_1 as d1

MOTS = {
 "abaisse":"abaissé","acces":"accès","alimente":"alimenté","alimentees":"alimentées","altimetre":"altimètre",
 "anemometrique":"anémométrique","appele":"appelé","apres":"après","arret":"arrêt","arrete":"arrêté","boite":"boîte",
 "borne":"borné","butee":"butée","Capacite":"Capacité","chauffee":"chauffée","colmate":"colmaté","contourne":"contourné",
 "controle":"contrôle","controleur":"contrôleur","coupees":"coupées","debit":"débit","debraye":"débrayé","debrayee":"débrayée",
 "Debrayage":"Débrayage","decollage":"décollage","Decollage":"Décollage","decoller":"décoller","decrochage":"décrochage",
 "Decrochage":"Décrochage","defaut":"défaut","Defaut":"Défaut","degrade":"dégradé","degrades":"dégradés","delai":"délai",
 "Demarrage":"Démarrage","demarrage":"démarrage","demarrages":"démarrages","Demarreur":"Démarreur","depassement":"dépassement",
 "Depression":"Dépression","derniere":"dernière","desaccord":"désaccord","Desequilibre":"Déséquilibre","detecteur":"détecteur",
 "Detecteur":"Détecteur","detecteurs":"détecteurs","detection":"détection","differentielle":"différentielle",
 "dissymetriques":"dissymétriques","donnees":"données","Ecart":"Écart","ecart":"écart","eclairage":"éclairage",
 "Eclairage":"Éclairage","eclats":"éclats","ecran":"écran","Ecran":"Écran","ecrit":"écrit","electricite":"électricité",
 "electrique":"électrique","embraye":"embrayé","emet":"émet","Emission":"Émission","enregistre":"enregistré","entree":"entrée",
 "eteint":"éteint","execute":"exécuté","exterieures":"extérieures","fige":"figé","freinees":"freinées","gardee":"gardée",
 "generale":"générale","Generatrice":"Génératrice","generatrice":"génératrice","helice":"hélice","Helice":"Hélice",
 "indiques":"indiqués","integrite":"intégrité","interieures":"intérieures","legende":"légende","limitee":"limitée",
 "mecanique":"mécanique","meteo":"météo","nomme":"nommé","prelevement":"prélèvement","Prelevement":"Prélèvement","pres":"près",
 "pret":"prêt","rearmement":"réarmement","Rechauffage":"Réchauffage","rechauffage":"réchauffage","reelle":"réelle",
 "reglage":"réglage","regulateur":"régulateur","relacher":"relâcher","reliee":"reliée","rentree":"rentrée","reparer":"réparer",
 "repete":"répété","repetee":"répétée","reservoir":"réservoir","Reveil":"Réveil","seche":"sèche","Selecteur":"Sélecteur",
 "separateur":"séparateur","separee":"séparée","sequenceur":"séquenceur","Sequenceur":"Séquenceur","sieges":"sièges",
 "Sieges":"Sièges","telephone":"téléphone","Temperature":"Température","verifier":"vérifier","verrouille":"verrouillé",
 "verrouillee":"verrouillée","manoeuvre":"manœuvre","etre":"être","deduit":"déduit","meme":"même","deduction":"déduction","oxygene":"oxygène","installe":"installé","debranchee":"débranchée",
}
# remplacements qui dépendent du contexte
PHRASES = [
 ("(affiche au sol)","(affiché au sol)"),("HomeSafe reste en","HomeSafe resté en"),("PA garde en marche","PA gardé en marche"),
 ("moteur de volets coupe","moteur de volets coupé"),("interrupteur coupe moteur","interrupteur coupé, moteur"),
 ("coupe au démarrage","coupé au démarrage"),("Robinet de la bouteille ferme","Robinet de la bouteille fermé"),
 ("prélèvement ferme par","prélèvement fermé par"),("couple limite à","couple limité à"),("ambre-orange, garde","ambre-orange ; interrupteur sous garde"),
 ("levier de coupure baisse","levier de coupure baissé"),("Train rentre","Train rentré"),("train rentre,","train rentré,"),
 ("jusqu'a","jusqu'à"),
]
def accents(s):
    if not isinstance(s, str): return s
    s = re.sub(r"[A-Za-zÀ-ÿ]+", lambda m: MOTS.get(m.group(0), m.group(0)), s)
    s = re.sub(r"(?<![A-Za-zÀ-ÿ'-])a(?= )", "à", s)            # préposition « a »
    for a, b in PHRASES: s = s.replace(a, b)
    s = re.sub(r"(-?\d[\d ]*) C\b", r"\1 °C", s)               # températures
    s = re.sub(r"^C(?= )", "°C", s)
    return s
def tout(o):
    if isinstance(o, str): return accents(o)
    if isinstance(o, tuple): return tuple(tout(x) for x in o)
    if isinstance(o, list): return [tout(x) for x in o]
    if isinstance(o, dict): return {accents(k): tout(v) for k, v in o.items()}
    return o
CAS = tout(d1.CAS); ETAT_PRELEVEMENT = tout(d1.ETAT_PRELEVEMENT); VOYANTS = tout(d1.VOYANTS)
SONS = tout(d1.SONS); DISJ = tout(d1.DISJ); TEMPS = tout(d1.TEMPS); LIMITES = tout(d1.LIMITES)
if __name__ == "__main__":
    for nom in ("CAS","VOYANTS","SONS","TEMPS","LIMITES"):
        print("##", nom)
        for x in globals()[nom]: print("  ", " | ".join(str(y) for y in x))
    print("## DISJ")
    for k, v in DISJ.items(): print("  ", k, ":", "; ".join(f"{a} = {b}{' ('+c+')' if c else ''}{' p'+e if e else ''}" for a,b,c,e in v))
