# -*- coding: utf-8 -*-
"""Langage des automatismes du poste : celui de systemes/rpnc.py (Python simple traduit en RPN), avec les noms électriques en plus.

En plus de rpnc : ET(a, b) = et bit à bit ; K2("EVENEMENT", premier, dernier) envoie `premier dernier (>K:2:EVENEMENT)` ; H("EVENEMENT") ; CIR("Circuit") = circuit alimenté ;
INTER("Circuit") = interrupteur du circuit ; TIRE("Ligne") = disjoncteur tiré ; N("Nom") = numéro d'un composant électrique.
Tous les noms électriques cités sont gardés dans `noms`, pour le contrôle contre electricite.json."""
import ast, json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/systemes")
import rpnc

SIM = {
    "TEMPS": "(E:SIMULATION TIME, second)", "JOUR": "(E:TIME OF DAY, enum)",
    "SOL": "(A:SIM ON GROUND, Bool)", "COMB": "(A:GENERAL ENG COMBUSTION:1, Bool)", "DEMAR": "(A:GENERAL ENG STARTER ACTIVE:1, Bool)", "NG": "(A:TURB ENG N1:1, percent)", "VANNE": "(A:FUELSYSTEM VALVE SWITCH:1, Bool)",
    "HEURES_MOTEUR": "(A:GENERAL ENG ELAPSED TIME:1, hours)",
    "BUS": "(A:ELECTRICAL BUS VOLTAGE:'BusPrincipal'_n, volts)", "BAT2": "(A:ELECTRICAL MASTER BATTERY:2, Bool)",
    "GEN1": "(A:ELECTRICAL GENERATOR SWITCH:1, Bool)", "GEN2": "(A:ELECTRICAL GENERATOR SWITCH:2, Bool)", "VGEN1": "(A:ELECTRICAL GENERATOR VOLTAGE:1, volts)", "VGEN2": "(A:ELECTRICAL GENERATOR VOLTAGE:2, volts)",
    "GPU": "(A:EXTERNAL POWER ON:1, Bool)", "TIE": "(A:LINE CONNECTION ON:'Ligne_TIE'_n, Bool)",
    "ALTP": "(A:PRESSURE ALTITUDE, feet)", "HAUTEUR": "(A:PLANE ALT ABOVE GROUND MINUS CG, feet)", "VZ": "(A:VERTICAL SPEED, feet per minute)", "IAS": "(A:AIRSPEED INDICATED, knots)",
    "OAT": "(A:AMBIENT TEMPERATURE, celsius)", "NUAGE": "(A:AMBIENT IN CLOUD, Bool)", "GLACE": "(A:STRUCTURAL ICE PCT, percent)",
    "PORTE_CAB": "(A:INTERACTIVE POINT OPEN:'PorteCabine'_n, Percent)", "PORTE_PIL": "(A:INTERACTIVE POINT OPEN:'PortePilote'_n, Percent)", "ISSUE": "(A:INTERACTIVE POINT OPEN:'IssueSecours'_n, Percent)",
    "PHARE_G": "(A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool)", "PHARE_D": "(A:LIGHT LANDING:'CircuitAtterrissageDroit'_n, Bool)", "RECO": "(A:LIGHT RECOGNITION:'CircuitReconnaissance'_n, Bool)",
    "F_AILE": "(A:LIGHT WING:'CircuitGivre'_n, Bool)", "F_PANNEAU": "(A:LIGHT PANEL:'Circuit_PANEL_LIGHT'_n, Bool)", "F_PUPITRE": "(A:LIGHT PEDESTRAL:'Circuit_PEDESTAL'_n, Bool)",
    "F_DISJ": "(A:LIGHT PANEL:'Circuit_CB_LIGHT'_n, Bool)", "F_CABINE": "(A:LIGHT CABIN:'Circuit_CABIN'_n, Bool)", "F_ACCES": "(A:LIGHT CABIN:'Circuit_ACCESS'_n, Bool)",
    "F_PLAF_G": "(A:LIGHT CABIN:'Circuit_PLAFONNIER_G'_n, Bool)", "F_PLAF_D": "(A:LIGHT CABIN:'Circuit_PLAFONNIER_D'_n, Bool)", "F_SECOURS": "(A:LIGHT GLARESHIELD:'Circuit_EMER_LIGHT'_n, Bool)",
    "POT3": "(A:LIGHT POTENTIOMETER:3, percent)", "POT4": "(A:LIGHT POTENTIOMETER:4, percent)", "POT5": "(A:LIGHT POTENTIOMETER:5, percent)", "POT6": "(A:LIGHT POTENTIOMETER:6, percent)",
    "POT7": "(A:LIGHT POTENTIOMETER:7, percent)", "POT8": "(A:LIGHT POTENTIOMETER:8, percent)", "POT9": "(A:LIGHT POTENTIOMETER:9, percent)", "POT10": "(A:LIGHT POTENTIOMETER:10, percent)", "POT11": "(A:LIGHT POTENTIOMETER:11, percent)",
    "D_CELLULE": "(A:STRUCTURAL DEICE SWITCH, Bool)", "D_HELICE": "(A:PROP DEICE SWITCH:1, Bool)", "D_VITRE": "(A:WINDSHIELD DEICE SWITCH, Bool)", "D_MOTEUR": "(A:ENG ANTI ICE:1, Bool)",
    "PITOT_G": "(A:PITOT HEAT SWITCH:1, Bool)", "PITOT_D": "(A:PITOT HEAT SWITCH:2, Bool)",
    "PA": "(A:AUTOPILOT MASTER, Bool)", "YD": "(A:AUTOPILOT YAW DAMPER, Bool)", "ELT": "(A:ELT ACTIVATED, Bool)", "STATIQUE": "(A:ALTERNATE STATIC SOURCE OPEN:1, Bool)",
    "VOLETS": "(A:FLAPS HANDLE INDEX, number)", "DECRO": "(A:STALL WARNING, Bool)",
    "TRAIN_BAS": "(A:GEAR HANDLE POSITION, Bool)", "ROULAGE": "(A:LIGHT TAXI:'CircuitPhareTrain'_n, Bool)", "COFFRE": "(A:LIGHT LOGO:'CircuitCoffre'_n, Bool)",
    "SOLALT": "(A:GROUND ALTITUDE, feet)", "CAPTEUR": "(A:AMBIENT LIGHT SENSOR, Number)", "VSOL": "(A:GROUND VELOCITY, knots)",
    "MW": "(L:Generic_Master_Warning_Active, Bool)", "MC": "(L:Generic_Master_Caution_Active, Bool)",
}


CIRCUITS = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements/electricite.json", encoding="utf-8"))["circuits"]


def alimente(nom):
    """« ce circuit a du courant ». Les feux, les pitots, l'hélice chauffante et le pilote automatique ont leur propre interrupteur dans le simulateur, et CIRCUIT ON peut rester à 0 tant qu'il est coupé :
    pour eux on regarde la barre et le disjoncteur, sinon la commande attendrait le courant et le courant la commande"""
    c = CIRCUITS[nom]
    if c["type"].startswith("CIRCUIT_LIGHT_") or c["type"] in ("CIRCUIT_PITOT_HEAT", "CIRCUIT_PROP_DEICE", "CIRCUIT_AUTOPILOT"):
        return "(A:ELECTRICAL BUS VOLTAGE:'%s'_n, volts) 10 > (A:LINE BREAKER PULLED:'%s'_n, Bool) ! and" % (c["barre"], c["ligne"])
    return "(A:CIRCUIT ON:'%s'_n, Bool)" % nom


class Poste(rpnc.Rpnc):
    def __init__(s, sim=None):
        super().__init__(sim or SIM); s.noms = set()

    def e(s, n):
        if isinstance(n, ast.Call) and n.func.id in ("CIR", "INTER", "TIRE", "N"):
            nom = n.args[0].value; s.noms.add(nom)
            if n.func.id == "CIR": return alimente(nom).replace(">", "&gt;")
            return {"INTER": "(A:CIRCUIT SWITCH ON:'%s'_n, Bool)", "TIRE": "(A:LINE BREAKER PULLED:'%s'_n, Bool)", "N": "'%s'_n"}[n.func.id] % nom
        if isinstance(n, ast.Call) and n.func.id == "ET": return "%s %s &amp;" % (s.e(n.args[0]), s.e(n.args[1]))
        return super().e(n)

    def b(s, n):
        if isinstance(n, ast.Call) and n.func.id in ("CIR", "INTER", "TIRE"): return s.e(n)                    # déjà 0 ou 1
        return super().b(n)

    def i(s, n, p=0):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and n.value.func.id in ("K2", "H"):
            c = n.value; nom = c.args[0].value
            if c.func.id == "H": return ["(&gt;H:%s)" % nom]
            s.evts.add(nom); return ["%s %s (&gt;K:2:%s)" % (s.e(c.args[1]), s.e(c.args[2]), nom)]
        return super().i(n, p)


def traduit(source, sim=None):
    """rend (rpn protégé pour XML, traducteur) : le traducteur garde les noms lus, écrits et envoyés"""
    t = Poste(sim); return t.traduit(source), t


# ---- morceaux de source réemployés
def impose(natif, voulu, oui, non, nom, envois=(1, 30, 150)):
    """le simulateur suit le poste : l'ordre part à la première différence, puis deux fois au plus si rien ne bouge. Jamais d'envoi en boucle, même si le composant manque"""
    quand = " or ".join("L_%s_T == %d" % (nom, k) for k in envois)
    return ("if %s != (%s):\n    L_%s_T = min(L_%s_T + 1, 1000)\n    if %s:\n        if %s: %s\n        else: %s\nelse: L_%s_T = 0\n" % (natif, voulu, nom, nom, quand, voulu, oui, non, nom))


def accorde(natif, var, valeur_on, oui, non, nom, envois=(1, 30, 150)):
    """le poste commande, le clavier aussi : une commande déplacée est imposée au simulateur (trois envois au plus) ; un changement venu d'ailleurs déplace la commande.
    Allumé = plus de 0,4 : un bouton gradué ramené à zéro par crans peut s'arrêter à 0,00000000000002, et il doit alors éteindre (trouvé par le banc « eclairage »).
    Pour un ordre qui bascule (TOGGLE), donner un nombre pair d'envois : si la relecture est fausse, on revient à l'état de départ"""
    quand = " or ".join("L_%s_T == %d" % (nom, k) for k in envois)
    return ("if {a} != (L_{v} > 0.4):\n    if abs(L_{v} - L_{n}_AV) > 0.01 or L_{n}_T > 0:\n        L_{n}_T = min(L_{n}_T + 1, 1000)\n        if {q}:\n            if L_{v} > 0.4: {o}\n            else: {x}\n    else: L_{v} = {on} if {a} else 0\n"
            "else: L_{n}_T = 0\nL_{n}_AV = L_{v}\n").format(v=var, n=nom, a=natif, o=oui, x=non, on=valeur_on, q=quand)


def potentiometre(numero, voulu, nom):
    """suit le bouton sans retard : chaque nouvelle valeur repart de zéro, une valeur refusée n'est renvoyée que deux fois"""
    return ("if abs(L_{n}_V - ({w})) > 0.5:\n    L_{n}_V = {w}\n    L_{n}_T = 0\nif abs(A_POT{k} - ({w})) > 0.5:\n    L_{n}_T = min(L_{n}_T + 1, 1000)\n    if L_{n}_T == 1 or L_{n}_T == 30 or L_{n}_T == 150: K2(\"LIGHT_POTENTIOMETER_SET\", {w}, {k})\nelse: L_{n}_T = 0\n"
            .format(k=numero, w=voulu, n=nom))
