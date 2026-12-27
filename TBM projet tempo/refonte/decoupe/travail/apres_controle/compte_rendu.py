# -*- coding: utf-8 -*-
"""Ecrit COMPTE_RENDU.md : le texte de compte_rendu_texte.md, ou chaque {{bloc}} est rempli d'apres tableau.json et les journaux. Aucun chiffre de mesure n'est recopie a la main.
    python compte_rendu.py"""
import json, os, re, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "journaux"); sys.path.insert(0, os.path.join(ICI, "..", "avion", "src")); sys.dont_write_bytecode = True
import math, decoupe as DC
TAB = json.load(open(os.path.join(ICI, "tableau.json"), encoding="utf-8")); fr = lambda x, n=1: ("%.*f" % (n, x)).replace(".", ","); mil = lambda x: "{:,}".format(x).replace(",", " ")


def journal(n):
    f = os.path.join(G, n + ".log"); return open(f, encoding="utf-8", errors="replace").read() if os.path.exists(f) else ""


def ligne(n, motif):
    m = [l.strip() for l in journal(n).splitlines() if re.search(motif, l)]; assert m, ("journal muet", n, motif); return m[-1]


def tableau():
    R = ["| | module | niv. | triangles | sommets | lots | matières | seuil écrit (%) | affiché jusqu'à, en m (Ultra / High / Medium) |", "|---|---|---|---|---|---|---|---|---|"]
    for x in TAB: R.append("| %s | %s | %d | %s | %s | %d | %d | %s | %s |" % ("avant" if x["quand"] == "avant" else "après", x["module"][7:], x["niveau"], mil(x["triangles"]), mil(x["sommets"]), x["lots"], x["matieres"], fr(x["seuil"]), " / ".join("au-delà" if v is None else fr(v) for v in x["jusqua"].values())))
    return "\n".join(R)


def niveau_a(quand, m, d, r):
    for x in [y for y in TAB if y["quand"] == quand and y["module"] == m]:
        if x["jusqua"][r] is None or d <= x["jusqua"][r]: return x["niveau"]


def treize():
    M = [("avant", "TBM960_FUSELAGE")] + [("apres", m) for m in DC.MODELES]; R = ["| | " + " | ".join("%s%s" % (m[7:], " (d'un bloc)" if q == "avant" else "") for q, m in M) + " |", "|---" * (len(M) + 1) + "|"]
    for d in (8, 10, 13, 20):
        for r, n in (("ultra", "Ultra"), ("haut", "High"), ("moyen", "Medium")): R.append("| %d m, %s | " % (d, n) + " | ".join("niveau %d" % niveau_a(q, m, d, r) for q, m in M) + " |")
    return "\n".join(R)


def calcul():
    R = ["| module | sommets du niveau 0 | plancher Ultra / High / Medium (%) | taille à 13 m (%) | niveau 0 jusqu'à (m) | avec sa seule boîte (m) |", "|---|---|---|---|---|---|"]
    for x in TAB:
        if x["quand"] == "apres" and x["niveau"] == 0: r = x["rayon_seul"]; R.append("| %s | %s | %s | %s | %s | %s |" % (x["module"][7:], mil(x["sommets"]), " / ".join(fr(v) for v in x["plancher"].values()), fr(254.7 * math.tan(math.asin(x["rayon"] / 13))), " / ".join(fr(v) for v in x["jusqua"].values()), " / ".join(fr(r / math.sin(math.atan(max(x["seuil"], v) / 254.7))) for v in x["plancher"].values())))
    return "\n".join(R)


def trous():
    R = ["| niveau, portes | avant : au milieu d'une surface / contours compris | après | tolérance |", "|---|---|---|---|"]
    for q, e in ((0, "ouvert"), (0, "ferme"), (1, "ouvert"), (1, "ferme"), (2, "ouvert"), (2, "ferme"), (3, "ouvert"), (4, "ferme")):
        v = []
        for s in ("_ancien", ""):
            t = [l for l in journal("trous_%d_%s%s" % (q, e, s)).splitlines() if l.startswith("TOTAL")]
            if not t: v.append("non mesuré"); continue
            a = re.search(r": ([\d.]+) % de pixels faux au milieu d'une surface, ([\d.]+) % contours compris.*tolerance ([\d.]+) mm", t[-1]); v.append("%s %% / %s %%" % (fr(float(a[1]), 4), fr(float(a[2]), 3))); tol = fr(float(a[3]), 1)
        R.append("| %d, %s | %s | %s | %s mm |" % (q, "ouvertes" if e == "ouvert" else "fermées", *v, tol))
    return "\n".join(R)


MELANGES = [("0010", "ouvert", "0, 0, 1, 0", 15, 20), ("0010", "ferme", "0, 0, 1, 0", 15, 20), ("1010", "ouvert", "1, 0, 1, 0", 20, 27), ("1020", "ouvert", "1, 0, 2, 0", 27, 33), ("2020", "ferme", "2, 0, 2, 0", 33, 38), ("2131", "ouvert", "2, 1, 3, 1", 64, 68)]


def melanges():
    R = ["| niveaux FUSELAGE, EMPENNAGE, PORTES, CABINE | portes | en Medium | au milieu d'une surface | contours compris | tolérance |", "|---|---|---|---|---|---|"]
    for n, e, t, a, b in MELANGES:
        q = [int(x) for x in n]; milieu = (a + b) / 2; vrai = [niveau_a("apres", m, milieu, "moyen") for m in DC.MODELES]; assert vrai == q, ("melange annonce de %d a %d m en Medium : le tableau dit" % (a, b), vrai, q)
        l = ligne("melange_%s_%s" % (n, e), "^TOTAL"); r = re.search(r": ([\d.]+) % de pixels faux au milieu d'une surface, ([\d.]+) % contours compris.*tolerance ([\d.]+) mm", l); R.append("| %s | %s | de %d à %d m | %s %% | %s %% | %s mm |" % (t, "ouvertes" if e == "ouvert" else "fermées", a, b, fr(float(r[1]), 4), fr(float(r[2]), 3), fr(float(r[3]), 1)))
    return "\n".join(R)


def pres():
    R = ["| portes | endroit | pixels faux au milieu d'une surface | contours compris |", "|---|---|---|---|"]
    for e in ("ouvert", "ferme"):
        for l in journal("niveau1_8_10_13_" + e).splitlines():
            a = re.match(r"\s+(\w+)\s+\d+ vues, .*: ([\d.]+) % de pixels faux au milieu d'une surface ; contours compris ([\d.]+) %", l) or re.match(r"(TOTAL).*: ([\d.]+) % de pixels faux au milieu d'une surface, ([\d.]+) % contours", l)
            if a: R.append("| %s | %s | %s %% | %s %% |" % ("ouvertes" if e == "ouvert" else "fermées", {"TOTAL": "**toutes les vues**", "porte_cabine": "porte de cabine, escalier", "porte_pilote": "porte du pilote, marches", "queue": "queue", "nez": "nez, soute avant", "milieu": "milieu", "carenage": "pointe du carénage"}[a[1]], fr(float(a[2]), 4), fr(float(a[3]), 3)))
    return "\n".join(R)


def poses():
    a = re.findall(r"ecart au plus ([\d.]+) mm et ([\d.]+) degre", journal("compare")); return "%s mm et %s degré au plus, sur les cinq niveaux" % (fr(max(float(x[0]) for x in a), 3), fr(max(float(x[1]) for x in a), 3))


def retrouves():
    a = re.search(r"niveau 0 : (\d+) triangles sur (\d+) retrouves un a un", journal("compare")); b = re.search(r"faces de l'ancien modele laissees : (\d+) triangles, ([\d.]+) m2", journal("compare")); c = re.search(r"meme place dans l'image.*?, (\d+) triangles a plus", journal("compare")); r = int(a[2]) - int(a[1])
    return "%s triangles sur %s du niveau 0 retrouvés un à un dans l'ancien modèle, même place, même côté, même matière%s ; %s triangle déplacé dans l'image ; %s faces jamais vues laissées (%s m²)" % (mil(int(a[1])), mil(int(a[2])), " (les %d autres couvrent la même surface, coupée par d'autres diagonales)" % r if r else "", "aucun" if c[1] == "0" else c[1], mil(int(b[1])), fr(float(b[2])))


T0 = {(x["quand"], x["module"], x["niveau"]): x for x in TAB}; ANC = "TBM960_FUSELAGE"
def seule(r): x = T0["apres", "TBM960_PORTES", 0]; return fr(x["rayon_seul"] / math.sin(math.atan(max(x["seuil"], x["plancher"][r]) / 254.7)))


BLOCS = dict(seule_haut=lambda: seule("haut"), seule_moyen=lambda: seule("moyen"), fermees_apres=lambda: "%d" % T0["apres", "TBM960_PORTES", 3]["jusqua"]["moyen"], fermees_avant=lambda: "%d" % T0["avant", ANC, 3]["jusqua"]["moyen"],
             somme=lambda: mil(round(sum(T0["apres", m, 0]["sommets"] for m in DC.MODELES), -3)), avant_somme=lambda: mil(round(T0["avant", ANC, niveau_a("avant", ANC, 13, "moyen")]["sommets"], -3)),
             part1=lambda: fr(100 * sum(T0["apres", m, 1]["triangles"] for m in DC.MODELES) / sum(T0["apres", m, 0]["triangles"] for m in DC.MODELES), 0), part1_avant=lambda: fr(100 * T0["avant", ANC, 1]["triangles"] / T0["avant", ANC, 0]["triangles"], 0),
             tous_avant=lambda: mil(sum(x["sommets"] for x in TAB if x["quand"] == "avant")), tous_apres=lambda: mil(sum(x["sommets"] for x in TAB if x["quand"] == "apres")),
             poses=poses, retrouves=retrouves, tableau=tableau, treize=treize, calcul=calcul, trous=trous, melanges=melanges, pres=pres, date=lambda: time.strftime("%d/%m/%Y à %H:%M"), rayon=lambda: fr(next(x["rayon"] for x in TAB if x["quand"] == "apres"), 2))
mal = [(m, r, niveau_a("apres", m, 13, r)) for m in DC.MODELES for r in ("ultra", "haut", "moyen") if niveau_a("apres", m, 13, r) != 0]; assert not mal, ("le texte dit : niveau 0 a 13 m partout ; faux pour", mal)
t = open(os.path.join(ICI, "compte_rendu_texte.md"), encoding="utf-8").read()


def remplit(m):
    n = m[1]
    if n in BLOCS: return BLOCS[n]()
    j, motif = n.split(":", 1); return ligne(j, motif)


t = re.sub(r"\{\{(.+?)\}\}", remplit, t); open(os.path.join(ICI, "COMPTE_RENDU.md"), "w", encoding="utf-8", newline="\n").write(t); print("COMPTE_RENDU.md : %d lignes" % t.count("\n"))
