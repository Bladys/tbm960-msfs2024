# -*- coding: utf-8 -*-
"""Assemble faits_systemes.md et faits_systemes.json à partir des données et des fragments.
Usage : python -X utf8 assembler.py
S'arrête en erreur si une balise reste vide, si une donnée n'est placée nulle part ou l'est deux fois."""
import json
import os
import re
import sys
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import accents as A          # données 1, avec les accents remis
import donnees_2 as B
import donnees_3 as C

RACINE = os.path.dirname(ICI)
FRAGMENTS = os.path.join(RACINE, "fragments")
FAITS = os.path.normpath(os.path.join(RACINE, "..", "..", "faits"))
COMMANDES = json.load(open(os.path.join(RACINE, "txt", "commandes.json"), encoding="utf-8"))
PAR_ORGANE = {x["organe"]: x for x in COMMANDES}


def cel(x):
    x = "—" if x is None or x == "" else str(x)
    return x.replace("|", "/").replace("\n", " ").strip()


def table(titres, lignes):
    out = ["| " + " | ".join(titres) + " |", "|" + "---|" * len(titres)]
    for li in lignes:
        assert len(li) == len(titres), (titres, li)
        out.append("| " + " | ".join(cel(x) for x in li) + " |")
    return "\n".join(out)


def pages(p):
    return cel(str(p).replace(",", ", ").replace("  ", " "))


vus = {k: Counter() for k in ("CAS", "PANNES", "TEMPS", "CLASSE")}

# ---------------------------------------------------------------- messages
GROUPE_CAS = {"train": ("train", "freins"), "avionique": ("avionique", "PA")}


def t_cas(nom):
    sy = GROUPE_CAS.get(nom, (nom,))
    li = [x for x in A.CAS if x[2] in sy]
    assert li, "aucun message pour " + nom
    for x in li:
        vus["CAS"][x[0]] += 1
    ordre = {"rouge": 0, "ambre": 1, "blanc": 2}
    li.sort(key=lambda x: ordre.get(x[1].split()[0].strip(",;"), 3))
    return table(["Message", "Couleur", "Condition", "Page"], [(x[0], x[1], x[3], pages(x[4])) for x in li])


# ---------------------------------------------------------------- pannes
def t_pannes(nom):
    li = [x for x in B.PANNES if x[0] == nom]
    assert li, "aucune panne pour " + nom
    for x in li:
        vus["PANNES"][x[1]] += 1
    return table(["Panne", "Signe", "Premiers gestes", "Page", "Moyen MSFS [E]"],
                 [(x[1], x[2], x[3], pages(x[4]), x[5]) for x in li])


# ---------------------------------------------------------------- minuteries
GROUPE_TEMPS = {
    "moteur": [1, 2, 3, 4, 5, 6, 7, 8, 9, 35, 36], "électricité": [10, 11, 31],
    "carburant": [12, 13, 14, 15, 16], "givre": [17, 18, 19, 20, 21, 22], "air": [23],
    "homesafe": [24, 25, 26, 37], "hélice": [27], "automanette": [28], "éclairage": [29],
    "divers": [30], "données air": [32], "sièges": [33], "commandes": [34],
}


def duree(v, u):
    if u == "s" and isinstance(v, (int, float)) and v >= 60:
        m, s = divmod(int(v), 60)
        if m >= 60 and s == 0 and m % 60 == 0:
            return "%d h" % (m // 60)
        return "%d min" % m if s == 0 else "%d min %02d s" % (m, s)
    return "%s %s" % (v, u)


def t_temps(nom):
    li = [A.TEMPS[i - 1] for i in GROUPE_TEMPS[nom]]
    for i in GROUPE_TEMPS[nom]:
        vus["TEMPS"][i] += 1
    if len(li) == 1:
        x = li[0]
        return "**Minuterie** [D %s] : %s, %s, %s." % (pages(x[4]), x[0], duree(x[1], x[2]), x[3])
    return "**Minuteries**\n\n" + table(["Quoi", "Durée", "Règle", "Page"],
                                         [(x[0], duree(x[1], x[2]), x[3], pages(x[4])) for x in li])


# ---------------------------------------------------------------- divers
def t_limites(groupe):
    li = [x for x in A.LIMITES if x[0] == groupe]
    return table(["Limite", "Valeur", "Unité ou règle", "Page"], [(x[1], x[2], x[3], pages(x[4])) for x in li])


def t_sons():
    return table(["Condition", "Son", "Coupé par MASTER CAUTION", "Page"],
                 [(x[0], x[1], "oui" if x[2] else "non", pages(x[3])) for x in A.SONS])


def t_voyants():
    return table(["Voyant", "Emplacement", "États", "Page"], [(x[0], x[1], x[2], pages(x[3])) for x in A.VOYANTS])


def t_disj():
    li = []
    for barre, l in A.DISJ.items():
        court = barre.split(" (")[0]
        if not l:
            li.append((court, "aucun", "barre présente, pas employée [D 799]", "—"))
        for d in l:
            li.append((court, d[0] + (" †" if d[2] else ""), d[1], ("p. " + pages(d[3])) if d[3] else "—"))
    return table(["Barre", "Disjoncteur", "Protège", "Procédure"], li)


CL = {x[0]: x for x in B.CLASSEMENT}


def t_classe(cle):
    x = CL[cle]
    vus["CLASSE"][cle] += 1
    return ("**Dans MSFS** [E]. %s : effort **%s**, étape %s. À programmer : %s. Détail au chapitre 7."
            % (x[1].split(" : ")[0], x[5], x[7], cel(x[4])))


def t_classement():
    return table(["Système", "Déjà simulé", "À régler", "À programmer", "Effort", "Dépend de", "Étape"],
                 [(x[1], x[2], x[3], x[4], x[5], x[6], x[7]) for x in B.CLASSEMENT])


def compte_effort():
    c = Counter(x[5] for x in B.CLASSEMENT)
    return "%d petits, %d moyens, %d gros, sur %d" % (c["petit"], c["moyen"], c["gros"], len(B.CLASSEMENT))


def t_etapes():
    return table(["N°", "Étape", "Contenu", "Essai en vol qui la termine"], [(x[0], x[1], x[2], x[3]) for x in B.ETAPES])


def t_points():
    return table(["N°", "Étape", "Phase", "Conditions", "Attendu", "Tolérance [E]", "Page"],
                 [(x[0], x[1], x[2], x[3], x[4], x[5], pages(x[6])) for x in B.POINTS])


def t_vr():
    n = (len(C.VR) + 1) // 2
    out = []
    for bloc in (C.VR[:n], C.VR[n:]):
        out.append(table(["VR (KIAS)"] + [str(v) for v, _ in bloc],
                         [["Masse (lb)"] + ["{:,}".format(m).replace(",", " ") for _, m in bloc]]))
    return "\n\n".join(out)


def t_phases():
    return table(["Phase", "Gestes", "Contrôle", "Page"], [(x[0], x[1], x[2], pages(x[3])) for x in C.PHASES])


def t_memoire():
    return table(["Panne", "Gestes par cœur", "Page"], [(x[0], x[1], pages(x[2])) for x in C.MEMOIRE])


def organes():
    li = []
    for o in C.ORGANES:
        c = PAR_ORGANE[o[0]]
        li.append(dict(organe=o[1], positions=o[2], systeme=o[3], etape=o[4], citations=c["mentions"], pages=c["pages"]))
    return sorted(li, key=lambda x: -x["citations"])


def t_organes():
    return table(["Commande", "Positions et gestes", "Citations", "Système", "Étape"],
                 [(x["organe"], x["positions"], x["citations"], x["systeme"], x["etape"]) for x in organes()])


def t_attendus():
    return table(["Moment", "Messages normaux", "Marque et page"], C.ATTENDUS)


def t_contra():
    return table(["Sujet", "Version 1", "Version 2", "Choix [E]"], C.CONTRADICTIONS)


def t_inconnues():
    return table(["Sujet", "Ce qui manque", "Où chercher [E]"], C.INCONNUES)


def t_sources():
    return table(["Adresse", "Contenu"], C.SOURCES)


SIMPLES = {
    "SONS": t_sons, "VOYANTS": t_voyants, "DISJ": t_disj, "CLASSEMENT": t_classement, "COMPTE_EFFORT": compte_effort,
    "ETAPES": t_etapes, "POINTS": t_points, "VR": t_vr, "PHASES": t_phases, "MEMOIRE": t_memoire, "ORGANES": t_organes, "ATTENDUS": t_attendus,
    "CONTRADICTIONS": t_contra, "INCONNUES": t_inconnues, "SOURCES": t_sources,
    "N_CAS": lambda: str(len(A.CAS)), "N_SONS": lambda: str(len(A.SONS)),
    "N_DISJ": lambda: str(sum(len(l) for l in A.DISJ.values())),
    "N_DISJ_POSTE": lambda: str(sum(len(l) for b, l in A.DISJ.items() if "BUS 4" not in b)),
    "N_DISJ_BUS4": lambda: str(sum(len(l) for b, l in A.DISJ.items() if "BUS 4" in b)),
    "N_TEMPS": lambda: str(len(A.TEMPS)), "N_PANNES": lambda: str(len(B.PANNES)), "N_POINTS": lambda: str(len(B.POINTS)),
    "N_ORG": lambda: str(len(C.ORGANES)),
}
PARAM = {"CAS": t_cas, "PANNES": t_pannes, "TEMPS": t_temps, "LIMITES": t_limites, "CLASSE": t_classe}


def remplacer(m):
    cle = m.group(1)
    if ":" in cle:
        a, b = cle.split(":", 1)
        return PARAM[a](b)
    return SIMPLES[cle]()


def main():
    texte = "\n".join(open(os.path.join(FRAGMENTS, f), encoding="utf-8").read().rstrip() + "\n"
                      for f in sorted(os.listdir(FRAGMENTS)) if f.endswith(".md"))
    texte = re.sub(r"\{\{([^{}]+)\}\}", remplacer, texte)
    assert "{{" not in texte and "}}" not in texte, "balise restante"
    # chaque donnée est placée une fois et une seule
    erreurs = []
    for x in A.CAS:
        if vus["CAS"][x[0]] != 1:
            erreurs.append(("CAS", x[0], x[2], vus["CAS"][x[0]]))
    for x in B.PANNES:
        if vus["PANNES"][x[1]] != 1:
            erreurs.append(("PANNES", x[1], x[0], vus["PANNES"][x[1]]))
    dans_le_texte = {   # minuteries dites en clair dans le texte, sans tableau à part
        23: "coupure seule après 10 min", 27: "au sol depuis 5 s", 28: "annonce clignotante 5 s environ",
        29: "ACCESS se coupe après 3 min", 30: "garde le son 10 min", 32: "sa batterie d'une heure",
        33: "Chaleur sensible après 3 min en HI", 34: "Glissade 30 s au plus"}
    for i, phrase in dans_le_texte.items():
        if phrase not in texte:
            erreurs.append(("TEMPS", i, "phrase absente", phrase))
    for i, x in enumerate(A.TEMPS, 1):
        if vus["TEMPS"][i] != (0 if i in dans_le_texte else 1):
            erreurs.append(("TEMPS", i, x[0], vus["TEMPS"][i]))
    for k in CL:
        if vus["CLASSE"][k] != 1:
            erreurs.append(("CLASSE", k, vus["CLASSE"][k]))
    texte = re.sub(r"\n{3,}", "\n\n", texte)

    donnees = {
        "meta": {
            "sujet": "Systèmes, procédures, performances et moyens MSFS 2024 du TBM 960",
            "date": "2026-12-23",
            "document_de_base": "Pilot's Information Manual TBM 960, P/N DMMPIPYEE0EN, édition 0, révision 04",
            "pages": "numéro de page du fichier PDF, pas le numéro imprimé",
            "marques": {"D": "document officiel", "M": "mesuré", "E": "estimé", "W": "page publique non officielle"},
            "valeurs_estimees": ["pannes.moyen_msfs", "points_performance.tolerance", "points_performance.etape",
                                 "commandes.etape", "classement.a_regler", "classement.a_programmer", "classement.effort",
                                 "classement.depend_de", "classement.etape", "etapes", "contradictions.choix"],
            "genere_par": "recherche/systemes/scripts/assembler.py",
        },
        "classement": [dict(cle=x[0], systeme=x[1], deja_simule=x[2], a_regler=x[3], a_programmer=x[4], effort=x[5],
                            depend_de=x[6], etape=x[7]) for x in B.CLASSEMENT],
        "etapes": [dict(numero=x[0], titre=x[1], contenu=x[2], essai_en_vol=x[3]) for x in B.ETAPES],
        "cas": [dict(message=x[0], couleur=x[1], systeme=x[2], condition=x[3], pages=x[4]) for x in A.CAS],
        "prelevement_sur_cadran": [dict(indication=x[0], condition=x[1], pages=x[2]) for x in A.ETAT_PRELEVEMENT],
        "voyants": [dict(voyant=x[0], emplacement=x[1], etats=x[2], pages=x[3]) for x in A.VOYANTS],
        "alarmes_sonores": [dict(condition=x[0], son=x[1], coupe_par_master_caution=x[2], pages=x[3]) for x in A.SONS],
        "disjoncteurs": [dict(barre=b, disjoncteur=d[0], protege=d[1], option=d[2], pages_procedure=d[3])
                         for b, l in A.DISJ.items() for d in l],
        "commandes": organes(),
        "minuteries": [dict(nom=x[0], valeur=x[1], unite=x[2], regle=x[3], pages=x[4]) for x in A.TEMPS],
        "limites": [dict(groupe=x[0], limite=x[1], valeur=x[2], unite=x[3], pages=x[4]) for x in A.LIMITES],
        "pannes": [dict(systeme=x[0], panne=x[1], signe=x[2], premiers_gestes=x[3], pages=x[4], moyen_msfs=x[5]) for x in B.PANNES],
        "gestes_par_coeur": [dict(panne=x[0], gestes=x[1], pages=x[2]) for x in C.MEMOIRE],
        "phases_normales": [dict(phase=x[0], gestes=x[1], controle=x[2], pages=x[3]) for x in C.PHASES],
        "messages_attendus": [dict(moment=x[0], messages=x[1], origine=x[2]) for x in C.ATTENDUS],
        "points_performance": [dict(id=x[0], etape=x[1], phase=x[2], conditions=x[3], attendu=x[4], tolerance=x[5], pages=x[6]) for x in B.POINTS],
        "vr": [dict(vr_kias=v, masse_lb=m) for v, m in C.VR],
        "contradictions": [dict(sujet=x[0], version_1=x[1], version_2=x[2], choix=x[3]) for x in C.CONTRADICTIONS],
        "inconnues": [dict(sujet=x[0], manque=x[1], ou_chercher=x[2]) for x in C.INCONNUES],
        "sources_web": [dict(adresse=x[0], contenu=x[1]) for x in C.SOURCES],
    }
    if erreurs:
        for e in erreurs:
            print("ERREUR", e)
        sys.exit(1)
    os.makedirs(FAITS, exist_ok=True)
    md = os.path.join(FAITS, "faits_systemes.md")
    js = os.path.join(FAITS, "faits_systemes.json")
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    with open(js, "w", encoding="utf-8", newline="\n") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=1)
    print("écrit", md, len(texte.encode("utf-8")), "octets,", texte.count("\n"), "lignes")
    print("écrit", js, os.path.getsize(js), "octets")
    print({k: len(v) for k, v in donnees.items() if k != "meta"})


if __name__ == "__main__":
    main()
