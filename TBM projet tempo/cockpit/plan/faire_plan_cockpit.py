"""Plan du cockpit : une page HTML autonome, dessinee a l'echelle depuis les releves.
python -X utf8 -B faire_plan_cockpit.py <sortie.html>"""
import json, math, os, re, sys, collections
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from page_plan import page, tableau, etapes, e
F = os.path.join(ICI, "..", "faits"); lit = lambda n: json.load(open(os.path.join(F, n), encoding="utf-8"))
COTES = lit("faits_cotes.json"); INV = lit("faits_commandes.json")["elements"]; TEC = lit("faits_msfs_technique.json"); PHO = lit("faits_photos.json")

AVANT = "avant MOD70-0800-00"
C = {x["code"]: x for x in INV if x["planche"] != AVANT}
NIV = {x["code"]: x["niveau"] for x in TEC["commandes"]}
DIS = {x["code"]: x for x in TEC["disjoncteurs"] + TEC["disjoncteurs_en_option"]}
zone = lambda x: int(x["zone"].split(".")[0])
POSTE = (1, 2, 3, 4, 5, 6, 7, 8, 12)


def famille(code):
    """g : G3000 ; s : fonction du simulateur ; m : notre programme ; d : piece de confort ; '' : pas une commande."""
    x = C.get(code)
    if not x or x["classe"] != "commande": return ""
    if code in ("CEN-032", "CEN-036"): return "g"
    n = NIV.get(code)
    if n is None: return "s" if x["genre"] == "disjoncteur" else ""
    return {"kit": "s", "kit+maison": "s", "G3000": "g", "maison": "m", "decor": "d", "fait": "s"}[n]


# ---------------------------------------------------------------- comptes, verifies
P = [x for x in C.values() if zone(x) in POSTE]
nb = lambda L: sum(x["nombre"] for x in L)
CMD = [x for x in P if x["classe"] == "commande"]
N = collections.Counter()
for x in CMD: N["disj" if x["genre"] == "disjoncteur" else famille(x["code"])] += x["nombre"]
assert (nb(C.values()), nb(P), nb(CMD)) == (466, 300, 234), (nb(C.values()), nb(P), nb(CMD))
assert dict(N) == {"g": 72, "s": 47, "disj": 71, "m": 39, "d": 5}, N
par = lambda *z: (nb([x for x in C.values() if zone(x) in z]), nb([x for x in C.values() if zone(x) in z and x["classe"] == "commande"]))
Z_PLANCHE, Z_BAS, Z_HAUT, Z_CABINE = par(2, 3, 4), par(5, 7, 8, 12), par(1, 6), par(9, 10, 11, 13, 14)
assert Z_PLANCHE[0] + Z_BAS[0] + Z_HAUT[0] == 300

# ---------------------------------------------------------------- dessin
MM = 25.4
K = {"ecran": math.cos(math.radians(6.2)), "bandeau": math.cos(math.radians(6.2)), "colonne": math.cos(math.radians(6.2)), "bas": math.cos(math.radians(24.4))}
f1 = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
CADRES = ("cadre", "trapèze", "plaque", "étiquette", "bande", "plaquette vissée", "rectangle à cadre gravé", "trapèze à sommet arrondi")
RONDS = ("bouton", "poussoir rond", "rond", "poussoir de disjoncteur", "rotacteur", "embase ronde", "rotule", "disque", "trou rond", "voyant rond", "inverseur", "sept trous", "arc")


def forme(x, cx, cy, w, h):
    fo = x["forme"] or ""; code = x["code"] or ""; fam = famille(code)
    if fo in ("filet",): return f'<path class="fil" d="M{f1(cx)} {f1(cy - h / 2)}V{f1(cy + h / 2)}"/>'
    if fo == "vis": return f'<circle class="vis" cx="{f1(cx)}" cy="{f1(cy)}" r="2"/>'
    R = f'x="{f1(cx - w / 2)}" y="{f1(cy - h / 2)}" width="{f1(w)}" height="{f1(h)}"'
    if fo.startswith(CADRES) and not fo.startswith("rectangle, "): return f'<rect class="cad" {R} rx="2.5"/>'
    if "image allumée" in x["nom"] or "dalle" in x["nom"] or "fenêtre" in x["nom"]: return f'<rect class="img" {R} rx="1.5"/>'
    if fo.startswith("rectangle") or fo == "languette": return f'<rect class="cor" {R} rx="4"/>'
    if fo == "trou rond": return f'<ellipse class="fen" cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(w / 2)}" ry="{f1(h / 2)}"/>'
    if fo.startswith("rotule"): return f'<ellipse class="air" cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(w / 2)}" ry="{f1(h / 2)}"/><ellipse class="air" cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(w / 4)}" ry="{f1(h / 4)}"/>'
    if fo.startswith("fente"): return f'<rect class="fen" {R} rx="{f1(min(w, h) / 2.2)}"/>'
    k = (fam or "n") + (" gd" if w > 60 else "")
    if fo.startswith(RONDS): return f'<ellipse class="p {k}" cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(w / 2)}" ry="{f1(h / 2)}"/>'
    if fo.startswith("garde"): return f'<rect class="gar" {R} rx="3"/>'
    return f'<rect class="p {k}" {R} rx="{f1(min(3, h / 4, w / 4))}"/>'


POINTS = {}                                                  # dessin -> [code, cx, cy, w, h] pour la fiche


def pose(d, x, cx, cy, w, h):
    if x["code"] and x["code"] in C and not (x["forme"] or "").startswith(CADRES + ("vis",)): POINTS.setdefault(d, []).append([x["code"], round(cx, 1), round(cy, 1), round(w, 1), round(h, 1)])
    return forme(x, cx, cy, w, h)


def texte(x, y, t, taille=12, classe="", ancre="middle"): return f'<text class="{classe}" x="{f1(x)}" y="{f1(y)}" font-size="{taille}" text-anchor="{ancre}">{e(t)}</text>'


def echelle(x, y, n=100): return f'<path class="ech" d="M{x} {y - 4}v8M{x} {y}h{n}M{x + n} {y - 4}v8"/>' + texte(x + n / 2, y - 7, f"{n} mm", 0, "pt")


EL = [x for x in COTES["elements"] if not x["norme"].startswith("avant")]
par_id = {x["id"]: x for x in EL}
# disposition de l'avion de 2025 : ANCILL en bas a gauche, CB LIGHT dans la colonne
ANCILL = "COT-367"; CB_SANS = "COT-368"
assert "ANCILL" in par_id[ANCILL]["nom"] and "sans ANCILL" in par_id[CB_SANS]["nom"]
EL = [x for x in EL if x["id"] != CB_SANS]
C["ANCILL"] = {"code": "ANCILL", "gravure": "ANCILL", "genre": "bouton-poussoir sous capot", "positions": ["relâché", "pressé"], "mouvement": "enfoncement", "fonction": "Vu sur les avions de 2024 et 2025, absent du manuel : son rôle est inconnu. Il bougera, sans effet.", "classe": "autre", "panneau": "Bandeau sous le PFD 1", "zone": "2. Tableau gauche", "nombre": 1}
par_id[ANCILL]["code"] = "ANCILL"

# --- planche de bord, vue de face
levre = sorted(((x["x"], x["y"]) for x in EL if x["forme"] == "point de courbe"), reverse=True)
X, Y = lambda x: -x * MM, lambda y: -y * MM
pt = lambda L: "L".join(f"{f1(X(a))} {f1(Y(b))}" for a, b in L)
bord = [(22.13, 4.24), (22.13, 9.2), (21.95, 16.5)] + levre + [(-21.95, 16.5), (-22.13, 9.2), (-22.13, 4.24)]
haut = [(a * 1.03, b + .55) for a, b in levre]; mi = [p for p in haut if p[0] > 3.2] + [(3.0, 22.75), (2.3, 23.35), (-2.3, 23.35), (-3.0, 22.75)] + [p for p in haut if p[0] < -3.2]
S = [f'<path class="casq" d="M{pt(mi)}L{pt(levre[::-1])}Z"/>', f'<path class="tole" d="M{pt(bord)}Z"/>', '<path class="tole" d="M-338 -109v56q0 5 5 5h58q5 0 5 -5v-56zM304 -109v64q0 5 5 5h37q5 0 5 -5v-64z"/>']
ordre = lambda x: -((x["largeur_mm"] or 1) * (x["hauteur_mm"] or 1))
for x in sorted((x for x in EL if x["plan"] in K), key=ordre):
    if x["id"] == "COT-064" or "platine du volant" in x["nom"]: continue
    usb = x["forme"] == "prise USB double"; S.append(pose("planche", x, X(x["x"]), Y(x["y"]), x["largeur_mm"] or (26 if usb else 4), (x["hauteur_mm"] or (12 if usb else 4)) * K[x["plan"]]))
for x in EL:
    if x["zone"].startswith("5.") and x["largeur_mm"]:
        dy = 4.2 if x["code"] == "GAU-029" else 0
        S.append(pose("planche", x, X(x["x"]), Y(x["y"]) + dy, x["largeur_mm"], x["hauteur_mm"]))
    if x["code"] == "CEN-001" and x["largeur_mm"] == 26: S.append(pose("planche", x, X(x["x"]), Y(x["y"]), 26, 26))
for a, b, t in ((12.82, 13.4, "PFD 1"), (0, 13.4, "MFD"), (-12.81, 13.4, "PFD 2")): S.append(texte(X(a), Y(b), t, 0, "gt"))
for a, b, t in ((.93, 6.7, "GTC 1"), (-6.63, 6.7, "GTC 2")): S.append(texte(X(a), Y(b), t, 0, "gt"))
for a, b, t in ((10.54, 19.2, "MD302"), (-10.93, 19.35, "logement vide"), (18.32, 7.02, "DE ICE SYSTEM"), (9.0, 7.85, "LANDING"), (9.0, 7.35, "GEAR")): S.append(texte(X(a), Y(b), t, 0, "pt"))
S.append(texte(0, Y(23.35) - 6, "HOMESAFE", 0, "pt hors"))
S.append(texte(X(12.57), Y(7.5), "volant", 0, "pt")); S.append(texte(X(-12.57), Y(7.65), "volant", 0, "pt")); S.append(echelle(486, -48))
PLANCHE = f'<svg viewBox="-612 -618 1224 586" data-d="planche" role="img" aria-label="Planche de bord vue de face, à l\'échelle">{"".join(S)}<ellipse class="rep" rx="0" ry="0"/></svg>'

# --- panneau superieur, deroule
PS = COTES["panneau_superieur"]; arcs = PS["arc_cadres_mm"]; s0, s1 = PS["s_cadres_mm"]
S = [f'<rect class="tole" x="{-PS["arc_tole_mm"][0]}" y="{-PS["s_tole_mm"][1]}" width="{PS["arc_tole_mm"][0] - PS["arc_tole_mm"][1]}" height="{PS["s_tole_mm"][1] - PS["s_tole_mm"][0]}" rx="5"/>']
for a, b, t in zip(arcs, arcs[1:], PS["blocs"]):
    S.append(f'<rect class="cad" x="{f1(-a + 1)}" y="{f1(-s1)}" width="{f1(a - b - 2)}" height="{f1(s1 - s0)}" rx="2.5"/>')
    S.append(texte(-(a + b) / 2, -s1 - 7, t, 0, "pt"))
for x in sorted((x for x in EL if x["plan"] == "panneau superieur" and x["forme"] != "vis"), key=ordre):
    arc = x.get("arc_mm"); s = x.get("s_mm")
    if arc is None: arc, s = -244.5, 30.2
    S.append(pose("haut", x, -arc, -s, x["largeur_mm"], x["hauteur_mm"]))
for t, a, s in (("TEST", 266.5, 15), ("LDG / TAXI", 228.6, 15), ("PULSE", 198.9, 15), ("NAV", 184.6, 7), ("STROBE", 172.8, 15), ("PANEL", 137, 15), ("CABIN", 107.1, 15), ("ACCESS", 92.1, 7), ("MAIN", 70, 39.5), ("ST-BY", 54, 39.5), ("barre de coupure", -.8, 50), ("SOURCE", 18.5, 15), ("GENERATOR", -13.7, 15),
                ("ENGINE MODE", -71.6, 15), ("IGNITION", -86.8, 7), ("AUX BP", -111.9, 15), ("FUEL SEL", -129.1, 7), ("SHIFT", -144.7, 15), ("STARTER", -168.6, 15), ("AP/TRIMS", -204.4, 15)): S.append(texte(-a, -s, t, 0, "mi"))
S.append(echelle(180, 20))
HAUT = f'<svg viewBox="-290 -78 580 108" data-d="haut" role="img" aria-label="Panneau supérieur, à l\'échelle">{"".join(S)}<ellipse class="rep" rx="0" ry="0"/></svg>'

# --- console, deroulee : face avant, dessus, face arriere
c93 = math.cos(math.radians(9.3)); c52 = math.cos(math.radians(52.2)); L_DESSUS = (123.5 - 116.8) * MM / c93
vd = lambda a: -(a + 123.5) * MM / c93
va = lambda a: -L_DESSUS - (a + 116.8) * MM / c52
vr = lambda y: (1.7 - y) * MM
S = [f'<rect class="tole" x="-101.5" y="{f1(-L_DESSUS - 44)}" width="203" height="{f1(L_DESSUS + 44 + 215)}" rx="6"/>', f'<path class="pli" d="M-101.5 {f1(-L_DESSUS)}h203M-101.5 0h203"/>']
for x in sorted((x for x in EL if (x["plan"] or "").startswith("console") or x["code"] == "CON-010" or x["nom"].startswith("trappe sous")), key=ordre):
    if x["nom"].startswith("console,"): continue
    y = vd(x["a"]) if x["plan"] == "console, dessus" else va(x["a"]) if x["plan"] == "console, avant" else vr(x["y"])
    fo = x["forme"] or ""
    if fo.startswith("gravure"):
        m = re.search(r"repère (MAX|IDLE|REV|UP|TO|LDG|NOSE DOWN|NOSE UP)", x["nom"])
        if not m or "trait droit" in x["nom"]: continue
        g = x["code"] == "CON-005"
        if x["code"] == "CON-006": S += [texte(-79, y - .5, "NOSE", 0, "gm", "start"), texte(-79, y + 6, m[1][5:], 0, "gm", "start")]
        else: S.append(texte(X(x["x"]) + (9 if g else 0), y + 2.2, m[1], 0, "gm", "start" if g else "middle"))
        if g: S.append(f'<path class="fil" d="M{f1(X(x["x"]) - 6)} {f1(y)}h12"/>')
        continue
    if fo == "tige": continue
    S.append(pose("console", x, X(x["x"]), y, x["largeur_mm"], x["hauteur_mm"]))
yg = vd(-121.13); S.append(f'<rect class="p s" x="-24" y="{f1(yg - 13)}" width="48" height="26" rx="9"/>'); POINTS["console"].append(["CON-001", 0, round(yg, 1), 48, 26])
for k, a in (("CON-005", -120.25),): S.append(f'<rect class="p s" x="{f1(X(-2.28) - 7)}" y="{f1(vd(a) - 5)}" width="14" height="10" rx="3"/>'); POINTS["console"].append([k, round(X(-2.28), 1), round(vd(-120.95), 1), 16, 48])
S += [texte(0, vr(-2.77) + 3, "RÉSERVOIRS", 0, "gm"), texte(0, vr(-5.83) + 3, "train de secours", 0, "gm"), texte(X(1.48), va(-116.28) - 13.6, "GND FEATHER", 0, "gm"), echelle(-1, 229)]
CONSOLE = f'<svg viewBox="-112 {f1(-L_DESSUS - 54)} 224 {f1(L_DESSUS + 54 + 240)}" data-d="console" role="img" aria-label="Console centrale déroulée, à l\'échelle">{"".join(S)}<ellipse class="rep" rx="0" ry="0"/></svg>'

# --- disjoncteurs, vus depuis la place droite, nez a gauche
AMP = {(p["rangee"], p["place"]): p for p in PHO["disjoncteurs"]}
xd = lambda a: -(a + 119.4) * MM; yp = lambda y: -(y + 2.1) * MM / math.cos(math.radians(5.7)); yb = lambda y: -(y + 1.16) * MM / math.cos(math.radians(36.2)) - 21
S = ['<rect class="tole" x="-100" y="-38" width="200" height="34" rx="4"/>', '<rect class="tole" x="-98" y="0" width="196" height="213" rx="5"/>']; AMPERES = {}
for x in EL:
    if x["forme"] not in ("poussoir de disjoncteur", "garde rouge") or not (x["code"] or "").startswith("DIS"): continue
    m = re.match(r"rangée (\d), colonne (\d+)", x["nom"]); cx, cy = xd(x["a"]), (yp if m else yb)(x["y"])
    vide = C[x["code"]]["genre"] == "emplacement de disjoncteur vide"
    if x["forme"] == "garde rouge": S.append(pose("disj", x, cx, cy, 13, 13)); continue
    rg, pl = (m[1], int(m[2])) if m else ("Bandeau", {"DIS-003": 1, "DIS-004": 2, "DIS-005": 3, "DIS-006": 4, "DIS-007": 5}[x["code"]])
    p = AMP.get((rg, pl)) or next(q for (r, _), q in AMP.items() if r == rg and q["gravure"].upper()[:7] == C[x["code"]]["gravure"].upper()[:7])
    a = str(p["a_retenir"]); lu = bool(re.match(r"^[\d½¼ ,.]+$", a)); AMPERES[x["code"]] = a if lu else ""
    monte = lu or not vide
    S.append(f'<circle class="p {"s" if monte else "v"}" cx="{f1(cx)}" cy="{f1(cy)}" r="6.6"/>' + (texte(cx, cy + 1.9, a if lu else "?", 0, "amp") if monte else ""))
    POINTS.setdefault("disj", []).append([x["code"], round(cx, 1), round(cy, 1), 13, 13])
S.append(echelle(-1, 231))
DISJ = f'<svg viewBox="-112 -48 224 292" data-d="disj" role="img" aria-label="Panneau de disjoncteurs, à l\'échelle">{"".join(S)}<ellipse class="rep" rx="0" ry="0"/></svg>'
n_amp = sum(1 for v in AMPERES.values() if v)

# ---------------------------------------------------------------- fiches
QUI = {"g": "Commande les écrans Garmin G3000 du simulateur", "s": "Commande une fonction du simulateur", "m": "Bouge et s'éclaire tout de suite ; son effet demande notre programme", "d": "Pièce mobile, sans système derrière", "": ""}
PROPRE = [(r"\s*\((?:p\. ?)?\d{2,3}(?:, ?\d{2,3})*\)", ""), (r"\s*\([-+−]?\d+°\)", ""), (r"\s*\[[A-Z][^\]]{0,12}\]", ""), (r"le crash lever", "la barre de coupure"), (r"crash lever", "barre de coupure"), (r"Menus du MFD sur la figure\.", "Menus de l'écran central, radio et navigation."), (r"Radio et navigation sur la figure\.", "Radio, navigation et menus de l'écran central."), (r"^Radiophare arrière\.$", "Suit l'axe de piste par l'arrière (back course)."), (r"\s+", " ")]


def net(t):
    t = t or ""
    for a, b in PROPRE: t = re.sub(a, b, t)
    return t.replace("si la barre de coupure est baissé.", "si la barre de coupure est baissée.").strip()


for k, v in (("GAU-009", "PFD 1, écran principal gauche"), ("CEN-029", "MFD, écran central"), ("DRO-001", "PFD 2, écran principal droit"), ("GAU-007", "MD302, instrument de secours"), ("VOL-001", "Volant gauche"), ("VOL-012", "Volant droit")): C[k]["gravure"] = v
nom = lambda g: (lambda t: t[:1].upper() + t[1:])(re.sub(r"^\((.*)\)$", r"\1", net(g).replace(" — ", " : ")))
C["SUP-011"].update(gravure="(barre de coupure, orange et noire)", mouvement="pivot"); C["SUP-011"]["fonction"] = "Baissée, elle isole la batterie et met SOURCE et GENERATOR sur OFF."


def fiche(k):
    x = C[k]; f = famille(k); L = [nom(x["gravure"]), x["genre"], " · ".join(net(p) for p in x["positions"]), net(x["fonction"]).replace(" — ", " : ")]
    if x["genre"] == "disjoncteur":
        b = DIS[k]["barre"]; a = AMPERES.get(k); L[2] = ((a + " ampères · ") if a else "ampérage illisible · ") + "barre " + b; L[3] = "Enfoncé, il alimente l'équipement ; tiré, il le coupe."
        return L + ["Coupe sa ligne électrique dans le simulateur", "s"]
    if "vide" in x["genre"]:
        a = AMPERES.get(k)
        return [L[0], "emplacement d'option" if a else "emplacement vide", (a + " ampères") if a else "", "Monté sur l'avion de 2025." if a else "", "", "s" if a else ""]
    return L + [QUI[f] if x["classe"] == "commande" else "Témoin ou pièce fixe", f]


codes = sorted({p[0] for L in POINTS.values() for p in L}); FICHES = {k: fiche(k) for k in codes}

# ---------------------------------------------------------------- inventaire
GROUPES = [("Panneau supérieur et plafond", 1), ("Tableau gauche", 2), ("Tableau central", 3), ("Tableau droit", 4), ("Console centrale", 5), ("Disjoncteurs", 6), ("Volants", 7), ("Palonniers", 8), ("Sièges, ceintures et masques", 9), ("Vitres à teinte réglable", 10), ("Portes et issue, côté cabine", 11), ("Secours au plancher", 12), ("Cabine : éclairage et air", 14), ("Dehors, déjà fait", 15)]
MARQUE = {"g": "Écrans Garmin", "s": "Simulateur", "m": "Notre programme", "d": "Confort", "": ""}
I = []; total = 0
for t, z in GROUPES:
    L = [x for x in C.values() if zone(x) == z and x["classe"] == "commande"]; n = nb(L); total += n; R = []
    for x in L:
        k = x["code"]
        if x["genre"] == "disjoncteur" and k in DIS: a = AMPERES.get(k, ""); R.append((e(nom(x["gravure"])), "disjoncteur", (a + " A") if a else "illisible", e("Barre " + DIS[k]["barre"]), "Simulateur")); continue
        q = f' <span class="x">× {x["nombre"]}</span>' if x["nombre"] > 1 else ""
        R.append((e(nom(x["gravure"])) + q, e(x["genre"]), e(" · ".join(net(p) for p in x["positions"])), e(net(x["fonction"]).replace(" — ", " : ")), MARQUE[famille(k)] if z in POSTE else ("Déjà animé" if z == 15 else "Cabine")))
    I.append(f'<details><summary><b>{t}</b><span>{n} commandes</span></summary>' + tableau(("Commande", "Genre", "Ampères" if z == 6 else "Positions", "Rôle", "Qui la fait marcher"), R) + "</details>")
assert total == 326, total

# ---------------------------------------------------------------- etapes
LIV = [
    ("Livraison 1 : assis au poste, écrans allumés", "Le vrai poste remplace le poste simple du vol libre.", [
        (1, "Coque du poste", (4, 5), "Plancher, flancs, plafond, montants du pare-brise, casquette et face intérieure des portes. Je corrige aussi la largeur intérieure, 2 % trop étroite aujourd'hui."),
        (2, "Planche de bord", (8, 10), f"Tableaux gauche, central et droit : {Z_PLANCHE[0]} pièces, dont {Z_PLANCHE[1]} commandes. Trois grands écrans, deux écrans tactiles, le panneau du pilote automatique et l'instrument de secours."),
        (3, "Électricité et écrans", (3, 5), "Les neuf barres électriques du vrai avion, un disjoncteur par ligne, et le G3000 du simulateur sur les cinq écrans : vol, carte, radios, plan de vol, pilote automatique."),
        (4, "Bande moteur", (2, 4), "Le grand cadran moteur du TBM, le carburant, l'huile et les compensateurs, au bord gauche de l'écran central. Le G3000 du simulateur ne les a pas.")]),
    ("Livraison 2 : ce que tu manipules en vol", "Commandes liées aux tiennes : manche, palonnier, manette, volets.", [
        (5, "Console, manette, volants, palonniers", (5, 6), f"{Z_BAS[0]} pièces, dont {Z_BAS[1]} commandes. La manette unique avec sa gâchette d'inversion, les volets, les compensateurs, le sélecteur de réservoir, la pompe de secours du train, les deux volants et leurs boutons.")]),
    ("Livraison 3 : plafond et disjoncteurs", "Le démarrage se fait avec les vrais boutons.", [
        (6, "Panneau supérieur, plafond, disjoncteurs", (5, 6), f"{Z_HAUT[0]} pièces, dont {Z_HAUT[1]} commandes. Feux, électricité, moteur, carburant, balise, oxygène, lampes, et les 83 places de disjoncteurs avec leur nom et leur ampérage.")]),
    ("Livraison 4 : la cabine refaite en entier", "La cabine actuelle n'est qu'une forme simple. Elle disparaît.", [
        (7, "Cabine détaillée", (8, 10), f"{Z_CABINE[0]} pièces : six sièges en cuir avec leurs coutures, leurs accoudoirs et leurs réglages, ceintures, masques à oxygène, garnitures, moquette, tablette, meubles, vitres à teinte réglable et leurs boutons, liseuses, bouches d'air, portes et escalier vus de l'intérieur.")]),
    ("Livraison 5 : nuit et finition", "Le cockpit est complet.", [
        (8, "Nuit, sons et contrôle final", (3, 4), "Gravures rétroéclairées en blanc comme sur l'avion, lampes, bruits de clic du simulateur, noms affichés en français et en anglais, niveaux de détail, compilation et mode d'emploi.")]),
]
ET, BAS, HAUTH = etapes(LIV)
assert (BAS, HAUTH) == (38, 50), (BAS, HAUTH)
B = json.load(open(os.path.join(ICI, "..", "..", "avion", "projet", "budget.json"), encoding="utf-8")); mille = lambda x: f"{round(x / 1000):d} 000" if x < 1e6 else f"{int(x // 1e6)} {round(x % 1e6 / 1000):03d} 000"

TETE = f"""<h1>Plan du cockpit du TBM 960</h1>
<p class="chapeau">Le poste complet, copié sur l'avion de 2025 de ta vidéo : 300 pièces, dont 234 commandes. Chacune aura sa vraie place, sa gravure, son mouvement, son clic, son éclairage de nuit et son nom affiché.</p>
<p class="chapeau">Je prévois {BAS} à {HAUTH} heures de travail, en cinq livraisons que tu essaies une par une. Repère mesuré : tout l'extérieur de l'avion m'en a pris environ 45.</p>"""

CORPS = f"""
<h2>Ce que fera chaque commande</h2>
<p>Les 234 commandes du poste seront toutes animées. 190 agiront sur l'avion dès le cockpit terminé. Pour 39 autres, le simulateur n'a pas de fonction toute faite : leur effet viendra avec le programme de l'avion « study level ».</p>
{tableau(("Commandes", "Nombre", "Une fois le cockpit terminé"), [
    ("Écrans et pilote automatique", "72", "Agissent sur le Garmin G3000 fourni par le simulateur"),
    ("Disjoncteurs", "71", "Chacun coupe sa ligne électrique. 34 éteignent aussitôt leur équipement ; pour les 37 autres, la suite vient avec l'avion « study level »"),
    ("Électricité, feux, train, volets, manette, volants", "47", "Agissent sur les fonctions du simulateur"),
    ("Systèmes propres au TBM", "39", "Bougent, cliquent et s'éclairent ; leur effet vient ensuite. Exemples : ENGINE MODE, OXYGEN, HOMESAFE, la barre de coupure, le choix automatique du réservoir"),
    ("Confort", "5", "Bougent, sans système derrière : réglage des palonniers, boutons de micro"),
], "pile", (1,))}

<h2>La planche à l'échelle</h2>
<p>Chaque pièce est à la place relevée sur les photos du vrai avion. Passe la souris dessus, ou touche-la, pour voir son nom, ses positions et son rôle. Les volants ne sont pas dessinés : ils cacheraient la planche.</p>
<div class="dessins">
<ul class="legende"><li><i class="g"></i>Écrans Garmin</li><li><i class="s"></i>Fonction du simulateur</li><li><i class="m"></i>Notre programme</li><li><i class="n"></i>Témoin ou pièce fixe</li><li><i class="c"></i>Capot de protection</li></ul>
<figure><div class="large">{PLANCHE}</div><figcaption>Planche de bord, vue de face. Les grands cercles des coins sont les bouches d'air</figcaption></figure>
<figure><div class="large">{HAUT}</div><figcaption>Panneau supérieur, au-dessus du pare-brise</figcaption></figure>
<div class="deux"><figure>{CONSOLE}<figcaption>Console centrale dépliée, nez vers le haut</figcaption></figure>
<figure>{DISJ}<figcaption>Disjoncteurs, à droite du copilote. Le chiffre est l'ampérage ; « ? » : illisible sur les photos ; rond vide : place non montée</figcaption></figure></div>
<div id="fiche" aria-live="polite"><p>Choisis une pièce sur un dessin.</p></div>
</div>

<h2>Les étapes</h2>
<p>Les durées sont mes heures de travail, calculs et contrôles compris. Elles ne comptent pas l'attente entre une livraison et ton essai.</p>
{ET}

<h2>Ce qui est déjà fait</h2>
<ul>
<li>Un poste simple pour le vol libre : les commandes de base sont cliquables et animées, avec deux écrans simplifiés. Il montre aussi que la méthode marche. Le vrai poste le remplacera.</li>
<li>L'extérieur est allégé. Au pire endroit, tout près du nez, le simulateur dessine {mille(B["ferme"]["plus"])} triangles capot fermé, au lieu de 1 609 000. La documentation conseille au plus 1 500 000 triangles et 600 Mo de textures pour un avion entier.</li>
</ul>
<p>Le cockpit et la cabine remplaceront 117 000 triangles et en demanderont environ 350 000. Il faudra donc alléger encore le fuselage vu de tout près : il pèse 596 000 triangles à lui seul. Je te montrerai des images avant et après, et rien de visible ne partira sans ton accord.</p>

<h2>Ce que j'ai choisi, et que tu peux changer</h2>
{tableau(("Sujet", "Mon choix", "Autre possibilité"), [
    ("Avion copié", "Celui de ta vidéo, construit en 2025, avec son bouton ANCILL", "La planche du manuel, sans ce bouton"),
    ("Point de départ", "De zéro, comme pour le reste de l'avion", "Partir de ton dossier TBM960_Cockpit, dans Documents. Je ne l'ai pas ouvert"),
    ("Couleurs", "Planche anthracite, cuir et garnitures beiges, moquette brune, relevés sur les photos", "Un intérieur noir assorti à ta livrée « Noir intégral », en plus"),
    ("Écrans", "Le G3000 du simulateur, complété par nos pages TBM", "Aucune qui soit aussi complète : le logiciel de Garmin est fermé"),
], "pile")}

<h2>Ce qu'il me faudra de toi</h2>
<ul>
<li>Un essai d'un quart d'heure dans le simulateur après chaque livraison.</li>
<li>La connexion à ton compte Xbox, si la fenêtre s'ouvre pendant une compilation.</li>
<li>Ton accord, à l'étape 4, pour télécharger les bibliothèques officielles des écrans. Elles sont gratuites.</li>
</ul>
<p>Il n'y a rien à acheter pour le cockpit.</p>

<h2>Ce qui restera imparfait</h2>
<ul>
<li>Les places sont mesurées sur photos : ±1,5 mm pour les écrans, ±2 à 5 mm pour les boutons, jusqu'à ±19 mm pour ceux des volants. Aucune cote officielle de la planche n'est publique.</li>
<li>Les pages du G3000 propres au TBM 960 seront redessinées d'après le manuel et les photos : le guide Garmin de cet avion n'est pas public.</li>
<li>Quelques ampérages restent illisibles. Ils porteront la valeur la plus probable, et je t'en donnerai la liste.</li>
<li>Le nombre d'images par seconde avec cinq écrans allumés n'est pas prévisible. Le poste simple en donne une première idée.</li>
</ul>

<h2>Comment je contrôle</h2>
<ul>
<li>Le poste est comparé aux photos du vrai avion, avec la même position de caméra.</li>
<li>Les commandes sont cochées une par une : place, gravure, sens, crans, retour de ressort, lumière et nom affiché.</li>
<li>Aucune pièce ne doit en traverser une autre, manette, volants et palonniers en butée.</li>
<li>Le paquet est compilé par l'outil officiel, puis relu fichier par fichier.</li>
</ul>

<h2>Toutes les commandes</h2>
<p>326 au total : 234 dans le poste, 71 en cabine et 21 dehors, déjà faites.</p>
<div class="inventaire">
{"".join(I)}
</div>

<h2>Sources</h2>
<ul class="sources">
<li>Manuel du TBM 960 (Daher) : <a href="https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf">tbm.aero</a></li>
<li>Avion modèle, vidéo de référence : <a href="https://www.youtube.com/watch?v=V0XP2xJzegQ&amp;t=1108s">youtube.com</a></li>
<li>Autres avions filmés : <a href="https://www.youtube.com/watch?v=rSfyakosm7A">vol</a>, <a href="https://www.youtube.com/watch?v=WNnnKuvnjEw">démarrage</a>, <a href="https://www.youtube.com/watch?v=RvUqWsNQA3Q">nuit</a></li>
<li>Photos de F-HAHF (Matti Blume, CC BY-SA 4.0) : <a href="https://commons.wikimedia.org/wiki/Category:F-HAHF_(aircraft)">Wikimedia Commons</a></li>
<li>Documentation du simulateur : <a href="https://docs.flightsimulator.com/msfs2024/">docs.flightsimulator.com</a></li>
</ul>
"""

STYLE = """
.dessins{margin-top:20px;position:relative}
.legende{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:6px 22px;font-size:15px}
.legende li{margin:0;display:flex;align-items:center;gap:8px}
.legende i{width:13px;height:13px;border-radius:50%}
.legende .g{background:var(--g)}.legende .s{background:var(--s)}.legende .m{background:var(--m)}.legende .n{background:#77747c}.legende .c{background:#7d1622;border:1px solid #d8646c;border-radius:3px}
figure{margin-top:18px}
figcaption{font-size:15px;color:var(--second);margin-top:6px;max-width:60ch}
.large{overflow-x:auto;border-radius:4px}
.large svg{min-width:900px}
.deux{display:grid;grid-template-columns:1fr 1fr;gap:28px}
svg{display:block;width:100%;height:auto;touch-action:manipulation;font-family:inherit}
.casq{fill:#141317;stroke:#3a353d;stroke-width:.8}.tole{fill:var(--plaque);stroke:#47414b;stroke-width:.8}
.cad{fill:none;stroke:var(--grave);stroke-width:.8;opacity:.6}
.cor{fill:#2d2b32;stroke:#55525c;stroke-width:.8}
.img{fill:#0b0c0f;stroke:#3f3d45;stroke-width:.6}
.fen{fill:#0b0c0f;stroke:#6f6c76;stroke-width:.7}
.vis{fill:#6b6872}
.air{fill:#77747c;fill-opacity:.22;stroke:#8d8a94;stroke-width:1.6}
.p.gd{fill-opacity:.3;stroke-width:2}.p.m.gd{stroke:var(--m)}
.fil,.pli{stroke:var(--grave);stroke-width:.7;fill:none;opacity:.7}.pli{opacity:.35;stroke-dasharray:5 4}
.gar{fill:#7d1622;stroke:#d8646c;stroke-width:.8}
.p{stroke:var(--plaque);stroke-width:1}
.p.g{fill:var(--g)}.p.s{fill:var(--s)}.p.m{fill:var(--m)}.p.n{fill:#77747c}.p.d{fill:#9b97a1}.p.v{fill:none;stroke:#77747c}
.gt{fill:#8d8a94;font-size:22px;font-weight:600}
.pt{fill:var(--grave);font-size:12.5px}
[data-d=haut] .pt{font-size:7.4px;fill:var(--second)}
[data-d=console] .pt,[data-d=disj] .pt{font-size:6.4px;fill:var(--second)}
.gm{fill:var(--grave);font-size:6.2px}
.mi{fill:var(--grave);font-size:5.8px}
.pt.hors{fill:var(--second)}
.amp{fill:#fff;font-size:5.6px;font-weight:600}
.ech{stroke:var(--second);stroke-width:1;fill:none;vector-effect:non-scaling-stroke}
[data-d=planche] .pt:last-of-type{fill:var(--second)}
.rep{fill:none;stroke:#fff;stroke-width:2.4;vector-effect:non-scaling-stroke;pointer-events:none}
#fiche{position:sticky;bottom:12px;margin-top:20px;background:var(--encre);color:var(--fond);border-radius:6px;padding:14px 18px;box-shadow:0 8px 28px #0005;font-size:15.5px;line-height:1.4}
#fiche.plein{min-height:128px}
#fiche b{font-size:18px;font-weight:600}
#fiche p{max-width:92ch}
#fiche p+p{margin-top:3px}
#fiche .q{display:flex;align-items:center;gap:8px;margin-top:5px}
#fiche .q i{width:11px;height:11px;border-radius:50%;flex:none;background:#77747c}
#fiche .q i.g{background:var(--g)}#fiche .q i.s{background:var(--s)}#fiche .q i.m{background:var(--m)}
.inventaire{margin-top:18px;border-top:1px solid var(--trait)}
.x{color:var(--second);font-weight:400;white-space:nowrap}
@media (max-width:760px){.deux{grid-template-columns:1fr}}
"""
SCRIPT = "const F=" + json.dumps(FICHES, ensure_ascii=False, separators=(",", ":")) + ",P=" + json.dumps(POINTS, separators=(",", ":")) + """;
const fiche=document.getElementById("fiche"),svgs=[...document.querySelectorAll("svg[data-d]")];let actif="";
const el=(t,c,x)=>{const n=document.createElement(t);if(c)n.className=c;if(x)n.textContent=x;return n};
function montre(k){const f=F[k];if(!f||k===actif)return;actif=k;fiche.className="plein";fiche.textContent="";
 const t=el("p");t.append(el("b","",f[0])," "+f[1]);fiche.append(t);
 if(f[2])fiche.append(el("p","",f[2]));if(f[3])fiche.append(el("p","",f[3]));
 if(f[4]){const q=el("p","q");q.append(el("i",f[5]),f[4]);fiche.append(q)}}
function proche(s,ev){const m=s.getScreenCTM();if(!m)return null;const p=new DOMPoint(ev.clientX,ev.clientY).matrixTransform(m.inverse());let b=null,s0=1e9;
 for(const q of P[s.dataset.d]||[]){const dx=Math.max(Math.abs(p.x-q[1])-q[3]/2,0),dy=Math.max(Math.abs(p.y-q[2])-q[4]/2,0),d=Math.hypot(dx,dy);if(d>9)continue;const n=d*1e3+q[3]*q[4]*1e-2;if(n<s0){s0=n;b=q}}return b}
for(const s of svgs){const r=s.querySelector(".rep");const agit=ev=>{const q=proche(s,ev);s.style.cursor=q?"pointer":"";if(!q)return;
  for(const o of svgs)if(o!==s)o.querySelector(".rep").setAttribute("rx",0),o.querySelector(".rep").setAttribute("ry",0);
  r.setAttribute("cx",q[1]);r.setAttribute("cy",q[2]);const g=q[3]>120?0:4;r.setAttribute("rx",g?q[3]/2+g:0);r.setAttribute("ry",g?q[4]/2+g:0);montre(q[0])};
 s.addEventListener("pointermove",ev=>{if(ev.pointerType!=="touch")agit(ev)});s.addEventListener("click",agit)}
"""
t = page("Plan du cockpit du TBM 960", TETE, CORPS, STYLE, SCRIPT)
s = sys.argv[1]; open(s + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(s + ".neuf", s)
print("page", len(t) // 1024, "Ko ;", len(codes), "pieces cliquables ;", n_amp, "amperages ;", {k: len(v) for k, v in POINTS.items()})
print("illisibles :", [(k, C[k]["gravure"]) for k, v in AMPERES.items() if not v and C[k]["genre"] == "disjoncteur"])
print("places vides equipees :", [(C[k]["gravure"], AMPERES[k]) for k in AMPERES if AMPERES[k] and "vide" in C[k]["genre"]])
