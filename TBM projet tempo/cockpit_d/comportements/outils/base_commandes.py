# -*- coding: utf-8 -*-
"""Briques de ecrit_commandes.py : une fonction par famille de commande, qui rend une ligne de commandes.json.

Les codes sont écrits sans échappement XML (genere.py s'en charge). Deux raccourcis dans les codes :
  {NOEUD:POSITION}  pour cent de l'animation NOEUD à la position nommée par la zone (remplacé par genere.py d'après les mouvements livrés)
  L("X") = (L:1:TBM960_X, number)      M("X") = (>L:1:TBM960_X, number)"""
import json, re, sys, html
from collections import OrderedDict as O
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements/"
sys.path.insert(0, D + "outils")
from langage import traduit, alimente

CAT = O((e["code"].replace("-", "_"), e) for e in json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_commandes.json", encoding="utf-8"))["elements"])
CAT["GAU_038"] = dict(code="GAU-038", gravure="ANCILL.", fonction="Inconnue : la touche existe sur les avions de 2024 et 2025, le manuel n’en parle pas", ajout=True)      # vu sur les photos (faits_photos.md, disposition C)
CAT["GAU_039"] = dict(code="GAU-039", gravure="(cache de ANCILL.)", fonction="Cache transparent de la touche ANCILL.", ajout=True)
ELEC = json.load(open(D + "electricite.json", encoding="utf-8"))
REF = O((c.get("ID"), c) for c in ET.parse(D + "reference/TBM960_POSTE.xml").getroot().find("CompileBehaviors").findall("Component"))
AGIT, BOUGE, DECOR = "agit sur l'avion", "bouge et garde sa position, sans effet simulé", "décor"
C, V, A, AUTO, HORS = [], [], [], [], []           # commandes, voyants, animations et visibilités, automatismes, pièces hors du poste
PAN = "CircuitPanneau"


def L(n, u="number"): return "(L:1:TBM960_%s, %s)" % (n, u)
def M(n): return "(>L:1:TBM960_%s, number)" % n
def bascule(n): return "%s ! %s" % (L(n), M(n))
CIR = alimente
def si(c, code): return "%s if{ %s }" % (c if c.startswith("(") else CIR(c), code)
def R(source): return re.sub(r"\s+", " ", html.unescape(traduit(source)[0])).strip()


# ------------------------------------------------------------------ positions : nom du gabarit, texte de la bulle
JEUX = O([
    ("Marche", [("OFF", "Arrêt"), ("ON", "Marche")]),
    ("Barre", [("ISOLE", "Baissée : tout est coupé"), ("NORMAL", "Levée : normal")]),
    ("Source", [("OFF", "Arrêt (OFF)"), ("BATT", "Batterie (BATT)"), ("GPU", "Groupe de parc (GPU)")]),
    ("Generatrice", [("OFF", "Arrêt (OFF)"), ("MAIN", "Principale (MAIN)"), ("STBY", "Secours (ST-BY)")]),
    ("Mode_Moteur", [("OFF", "Arrêt (OFF)"), ("RUN", "Marche (RUN)")]),
    ("Pompe", [("OFF", "Arrêt (OFF)"), ("ON", "Marche (ON)"), ("AUTO", "Automatique (AUTO)")]),
    ("AP_Trims", [("OFF", "Tout coupé (OFF)"), ("AP_OFF", "Pilote automatique coupé (AP OFF)"), ("ON", "Marche (ON)")]),
    ("Demarreur", [("OFF", "Arrêt"), ("ON", "Marche ou abandon (ON/ABORT)")]),
    ("Phares", [("OFF", "Arrêt (OFF)"), ("TAXI", "Roulage (TAXI)"), ("LDG", "Atterrissage (LDG)")]),
    ("Selecteur", [("LEFT", "Gauche (L)"), ("RIGHT", "Droite (R)"), ("OFF", "Fermé (OFF)")]),
    ("Frein_Parc", [("RELEASED", "Desserré (OFF)"), ("ON", "Serré (ON)")]),
    ("Train", [("DOWN", "Sorti (DN)"), ("UP", "Rentré (UP)")]),
    ("Volets", [("UP", "Rentrés (UP)"), ("TO", "Décollage (TO)"), ("LDG", "Atterrissage (LDG)")]),
    ("Comp_Ailerons", [("LEFT", "À gauche (L)"), ("NEUTRAL", "Repos"), ("RIGHT", "À droite (R)")]),
    ("Balise", [("ARM", "Armée (ARM/OFF)"), ("ON", "Émission (ON)")]),
    ("Masques_Passagers", [("DEPLOY", "Sortir les masques (DEPLOY)"), ("STBY", "Attente (STBY)")]),
    ("Oxygene", [("ON", "Ouvert (ON)"), ("OFF", "Fermé (OFF)")]),
    ("Barre_Liaison", [("NORM", "Normal (NORM)"), ("EMER", "Secours (EMER)")]),
    ("Disjoncteur", [("OFF", "Enfoncé"), ("ON", "Tiré : circuit coupé")]),
    ("Affichage", [("NORMAL", "Normal"), ("SECOURS", "Secours (BACKUP)")]),
    ("Air_Moteur", [("OFF", "Fermé (OFF/RST)"), ("AUTO", "Automatique (AUTO)")]),
    ("Ventilation", [("OFF", "Arrêt (OFF)"), ("AUTO", "Automatique (AUTO)"), ("V1", "Vitesse 1"), ("V2", "Vitesse 2"), ("V3", "Vitesse 3"), ("V4", "Vitesse 4")]),
    ("Vitesse_Voulue", [("FMS", "Donnée par le FMS"), ("MAN", "À la main (MAN)")]),
    ("Tirette", [("CLOSED", "Poussée : normal"), ("OPEN", "Tirée : ouvert")]),
    ("Chauffage_Siege", [("LOW", "Faible (I)"), ("OFF", "Arrêt (O)"), ("HI", "Fort (II)")]),
    ("Melange", [("N", "Air et oxygène (N)"), ("PUR", "Oxygène pur (100 %)")]),
    ("Surpression", [("NORMAL", "Normal"), ("EMERGENCY", "Surpression (EMERGENCY)")]),
    ("Ferme_Ouvert", [("CLOSED", "Fermé"), ("OPEN", "Ouvert")]),
    ("Trois_Sens", [("P0", "Vers l’avant"), ("P1", "Au milieu"), ("P2", "Vers l’arrière")]),
    ("Trois_Hauteurs", [("P0", "Vers le haut"), ("P1", "Au milieu"), ("P2", "Vers le bas")]),
    ("Bouche_Ronde", [("P0", "Vers le bas"), ("P1", "Vers la gauche"), ("P2", "Tout droit"), ("P3", "Vers la droite"), ("P4", "Vers le haut")]),
    ("Selecteur_Secours", [("NORMAL", "Enfoncé : normal"), ("SECOURS", "Tiré : pompe à main vers le train")]),
])


# ------------------------------------------------------------------ reprise du poste essayé dans le jeu
def ancien(ident, k=0, *rempl):
    """Gabarit et paramètres d'un composant du poste essayé dans le jeu (textes sans échappement). rempl : couples (cherché, remplacé) qui doivent exister une fois."""
    u = REF[ident].findall("UseTemplate")[k]; P = O(); bulle = None
    for x in u:
        if x.tag == "SaveParameters": bulle = x.find("TOOLTIPS_TITLE").text.strip().strip("'"); continue
        P[x.tag] = "\n".join(z.strip() for z in (x.text or "").strip().splitlines())
    for a, b in rempl:
        n = sum(t.count(a) for t in P.values()); assert n == 1, "%s : « %s » trouvé %d fois" % (ident, a[:70], n)
        for t in P: P[t] = P[t].replace(a, b)
    return u.get("Name"), P, bulle


# ------------------------------------------------------------------ lignes
def ligne(code, composant, gabarit, ie=None, bulle=None, mention=AGIT, effet="", noeud=None, jeu=None, zone=None, variable=None, reglage=None, codes=None, circuit=(), son=None, bulle_valeur=None, parametres=None, xml=None, nom=None, anim=None, repos=None):
    """Une ligne de commandes.json. `code` : code du catalogue. `zone` : {ma position: nom de la position chez la zone} quand l'ordre ne suffit pas."""
    assert code in CAT, code
    c = CAT[code]; circuit = [circuit] if isinstance(circuit, str) else list(circuit)
    e = O(code=code, noeud=noeud or code, composant=composant, nom=nom or bulle or c.get("gravure") or "", gravure=c.get("gravure") or "", zone=code[:3], mention=mention, effet=effet or c.get("fonction") or "")
    e["gabarit"] = gabarit
    if ie: e["ie"] = list(ie)
    if anim: e["animation"] = anim
    if jeu: e["jeu"] = jeu; e["positions"] = O(JEUX[jeu])
    if zone: e["positions_zone"] = zone
    if repos: e["repos"] = repos
    if variable: e["variable"] = variable
    if reglage: e["reglage"] = reglage
    if codes: e["codes"] = O(codes)
    if gabarit == "ASOBO_CT_Knob_Finite_Template": parametres = O(parametres or {}); parametres.setdefault("NB_INCREMENT_FOR_FULL_RANGE", "100")          # en glissant : toute la course en un quart d'écran, comme les rhéostats du kit
    if parametres: e["parametres"] = O(parametres)
    if xml: e["xml"] = xml
    ev = sorted(set(re.findall(r"\(>([KH]:(?:2:)?[A-Za-z0-9_]+)", " ".join(list((codes or {}).values()) + [xml or ""] + [str(v) for v in (parametres or {}).values()]))))
    e["evenements"] = ev + REGLAGES_EVT.get(reglage, [])
    e["circuit"] = circuit
    if bulle: e["bulle"] = bulle
    if bulle_valeur: e["bulle_valeur"] = bulle_valeur
    if son: e["son"] = list(son)
    C.append(e); return e


REGLAGES_EVT = {"ASOBO_Line_Breaker_Settings_Config": ["K:ELECTRICAL_LINE_BREAKER_TOGGLE"], "ASOBO_Elevator_Trim_Settings_Config": ["K:ELEVATOR_TRIM_SET"], "ASOBO_Throttle_With_Reverser_Settings_Config_Parameters": ["K:THROTTLE1_SET"],
                "ASOBO_Flaps_States_Settings_Config": ["A:FLAPS HANDLE INDEX"], "ASOBO_Gears_Settings_Config": ["K:GEAR_SET"], "ASOBO_Parking_Brake_Settings_Config": ["K:PARKING_BRAKE_SET"]}
# classes de bruit [E] : 1 levier métallique, 2 bascule plate, 3 poussoir lumineux, 4 touche de cadre, 5 molette fine, 6 molette crantée, 7 rotacteur, 8 disjoncteur, 9 cache, 10 manette, 11 train, 12 poignée, 13 roue de compensateur


def inter(code, comp, ie, bulle, jeu, var=None, codes=None, gabarit="ASOBO_CT_Switch_Template", son=("OVERHEAD", 2), **k):
    return ligne(code, comp, gabarit, ie, bulle, jeu=jeu, variable=("L:1:TBM960_" + var) if var else None, codes=codes, son=son, **k)


def pous(code, comp, ie, bulle, appui, relache=None, valeur=None, son=("PANEL", 3), codes=None, **k):
    K = O(ON_EVENT=appui)
    if relache is not None: K["ON_RELEASE"] = relache
    K.update(codes or {})
    return ligne(code, comp, "ASOBO_CT_Button_Template", ie, bulle, codes=K, bulle_valeur=valeur, son=son, **k)


def une_fois(code):
    """le kit relance le code d'un appui long tant que le bouton est tenu : on ne l'exécute qu'une fois par appui (à remettre à zéro au relâché par RELACHE_LONG)"""
    return "(O:TBM960_Appui_Long) ! if{ 1 (>O:TBM960_Appui_Long) %s }" % code
RELACHE_LONG = "0 (>O:TBM960_Appui_Long)"
def format_(valeur, motif): return "%s '%s' (F:Format)" % (valeur, motif)          # valeur chiffrée d'une bulle


def texte(cond, vrai, faux): return "%s if{ '%s' } els{ '%s' }" % (cond, vrai, faux)


def garde(code, comp, ie, bulle, var, vitesse=2, son=("PANEL", 9), mention=BOUGE, effet="Se lève et se rabat d'un clic", **k):
    return ligne(code, comp, "ASOBO_CT_Toggle_Interaction_Template", ie, bulle, mention=mention, effet=effet, variable="L:1:TBM960_" + var, son=son,
                 parametres=O(ANIM_NAME=k.get("anim") or k.get("noeud") or code, VAR_NAME="TBM960_" + var, VAR_SCOPE="L:1", LERP_MANUALLY="True", PROGRESS_VAR_NAME="TBM960_%s_POSITION" % var, PROGRESS_PER_SECOND=str(vitesse)), **k)


def fois(ordre, n=5):
    """molette tournée vite : l0 crans d'un coup ; l'ordre part une fois par cran, cinq au plus par image"""
    return ordre + "".join(" l0 abs %d >= if{ %s }" % (k, ordre) for k in range(2, n + 1))


def rheostat(code, comp, ie, bulle, var, pas=5, son=("PANEL", 5), **k):
    return ligne(code, comp, "ASOBO_CT_Knob_Finite_Template", ie, bulle, variable="L:1:TBM960_" + var, son=son, parametres=O(IE_INCREMENT=str(pas)), **k)


def molette(code, comp, ie, bulle, plus, moins, appui=None, bulle_appui=None, relache=None, long_=None, son=("PANEL", 6), son_appui=3, noeud=None, **k):
    """Molette sans fin, avec un poussoir au centre si `appui` ou `long_` est donné (clic au milieu, ou clic droit). Le poussoir anime <nœud>_TRANSLATION."""
    x = None; n = noeud or code; plus, moins = (re.sub(r"\(>H:\w+\)|0 100 \(>K:2:AP_ALT_VAR_\w+\)", lambda m: fois(m.group(0)), t) for t in (plus, moins))
    if appui is not None or long_:
        S = O(IE_NAME=ie[1] + "_PUSH", ANIM_NAME=n + "_TRANSLATION", SOUND_EVENT_GROUP=son[0], SOUND_EVENT_TYPE_ID=str(son_appui))
        if long_: S["ON_LONG_PRESS_EVENT"] = une_fois(long_); S["LONG_PRESS_DURATION"] = "2"; S["ON_SHORT_PRESS_EVENT"] = appui or ""; relache = (relache or "") + " " + RELACHE_LONG
        else: S["ON_EVENT"] = appui
        if relache: S["ON_RELEASE"] = relache.strip()
        x = O(fonction="ASOBO_Add_Button_Helper", sauve="Append_With_Button", parametres=S)
    e = ligne(code, comp, "ASOBO_CT_Knob_Infinite_Template", ie, bulle, noeud=noeud, codes=O(ON_EVENT_INC=plus, ON_EVENT_DEC=moins), son=son, **k)
    if x:
        e["poussoir"] = x; e["evenements"] = sorted(set(e["evenements"]) | set(re.findall(r"\(>([KH]:(?:2:)?[A-Za-z0-9_]+)", " ".join(x["parametres"].values()))))
        if bulle_appui: e["bulle_poussoir"] = bulle_appui
    return e


def reprise(code, ident, noeud=None, effet="", mention=AGIT, bulle=None, son=None, rempl=(), change=None, retire=(), jeu=None, circuit=(), zone=None, comp=None, anim=None, repos=None, nom=None):
    """Commande reprise telle quelle du poste essayé dans le jeu : seuls le nœud, l'animation, la bulle et le son changent."""
    g, P, b = ancien(ident, 0, *rempl); ie = (P.pop("IE_TYPE"), P.pop("IE_NAME")); P.pop("IN_BASE_NAME"); s = (P.pop("SOUND_EVENT_GROUP", None), P.pop("SOUND_EVENT_TYPE_ID", None))
    for x in retire: P.pop(x)
    codes = O((t, P.pop(t)) for t in list(P) if t.endswith("_CODE") or t in ("ON_EVENT", "ON_RELEASE", "ON_INCREASE", "ON_DECREASE")); val = P.pop("IE_TOOLTIP_VALUE", None); P.pop("IE_TOOLTIP_VALUE_ID", None); P.pop("NO_TOOLTIP_VALUE", None); P.pop("GET_SETTINGS", None)
    reg = P.pop("GET_SETTINGS_CONFIG", None); var = None
    if g in ("ASOBO_CT_Switch_Template", "ASOBO_CT_Knob_Template", "ASOBO_CT_Lever_Template", "ASOBO_CT_Knob_Finite_Template") and P.get("VAR_NAME"): var = P.pop("VAR_TYPE") + ":" + P.pop("VAR_NAME")
    if g == "ASOBO_CT_Toggle_Interaction_Template": P["ANIM_NAME"] = anim or noeud or code; var = "L:1:" + P["VAR_NAME"]
    P.pop("BUTTON_TYPE", None); P.update(change or {})
    return ligne(code, comp or ident, g, ie, bulle or b, mention, effet, noeud, jeu=jeu, zone=zone, variable=var, reglage=reg, codes=codes, circuit=circuit, son=son or ((s[0], s[1]) if s[0] else None), bulle_valeur=val, parametres=P, anim=anim, repos=repos, nom=nom)


def decor(code, effet="", noeud=None, nom=None):
    c = CAT[code]; C.append(O(code=code, noeud=noeud, composant=None, nom=nom or c.get("gravure") or "", gravure=c.get("gravure") or "", zone=code[:3], mention=DECOR, effet=effet or c.get("fonction") or "", gabarit=None, evenements=[], circuit=[]))


def hors(code, raison): HORS.append(O(code=code, nom=CAT[code].get("gravure") or "", raison=raison))


def voyant(noeud, cond, circuit=PAN, couleur="", essai=True, cache=True, force=None, quand="", code=None, comp=None):
    """Voyant : (condition ou essai) x courant x luminosité. `cache` : la pièce disparaît quand elle est éteinte (anneaux superposés, inscriptions)."""
    if code is None:
        code = "%s%s" % (cond, " %s or" % L("TEST_VOYANTS") if essai else "")
        code += (" %s" % CIR(circuit) if circuit else "") + " %s *" % L("LUM_VOYANTS") + (" *" if circuit else "") + (" %s *" % force if force else "")
    V.append(O(noeud=noeud, composant=comp or "LUEUR_" + noeud, couleur=couleur, quand=quand, circuit=[circuit] if circuit else [], essai=bool(essai and "TEST_VOYANTS" in code), gabarit="ASOBO_GT_Component_Visibility_And_Emissive_Template" if cache else "ASOBO_GT_Component_Emissive_Template", code=code))


def anime(comp, anim, code, lag, effet=""): A.append(O(composant=comp, genre="animation", animation=anim, gabarit="ASOBO_GT_Anim_Template", code=code, lag=lag, effet=effet))
def visible(comp, noeud, code, effet=""): A.append(O(composant=comp, genre="visibilité", noeud=noeud, gabarit="ASOBO_GT_Component_Visibility_Template", code=code, effet=effet))


def auto_ancien(ident, effet, *rempl):
    g, P, b = ancien(ident, 0, *rempl); assert g == "ASOBO_Update_Template"
    AUTO.append(O(id=ident, hz=float(P["UPDATE_FREQUENCY"]), effet=effet, origine="poste essayé dans le jeu" + (", %d changement(s)" % len(rempl) if rempl else ", inchangé"), code=P["UPDATE_CODE"]))
