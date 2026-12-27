# Controle de cameras.cfg, cockpit.cfg et panel.cfg : sections et cles de l'index officiel, cles obligatoires,
# cles obsoletes, bornes, identifiants, coherence des positions. Outil de verification, a ne pas mettre dans le paquet.
#
#   python verifier_cfg.py <dossier common>
import math
import os
import re
import sys

NOMBRE = r"[-+]?\d+(?:\.\d+)?"
MOT = r'"[^"]*"|\S+'
VERSION = {"major": 1, "minor": 1}  # 1 = obligatoire, 0 = facultatif

CAMERA = {k: 0 for k in """BoundingBoxRadius ChaseAltitude ChaseDistance ChaseDistanceAdjustRate ChaseHeading ChaseTime CycleHidden
CycleHideRadius HotKeySelect Initialzoom InstancedBased NoSortTitle Origin PanAcceleratorTime ShowPanel SmoothZoomTime TargetCategory
Transition UITitle VarToggle VarToggle_EX1 XYZAcceleratorTime XYZRate""".split()}
CAMERA.update({k: 1 for k in "Title GUID Description Category SubCategory SubCategoryItem InitialXyz InitialPbh".split()})
OBSOLETES = """MomentumEffect SnapPbhAdjust SnapPbhReturn PanPbhAdjust PanPbhReturn Track ClipMode ShowAxis AllowZoom ZoomPanScalar
ShowWeather XyzAdjust ShowLensFlare PitchPanRate HeadingPanRate""".split()

SIMPLE = "min lowLimit green_start green_end highLimit max"
MOYEN = "min lowLimit green_start green_end yellow_start yellow_end red_start red_end highLimit max"
COMPLET = "min lowLimit low_red_start low_red_end low_yellow_start low_yellow_end green_start green_end yellow_start yellow_end red_start red_end highLimit max"
VITESSE = "min lowLimit white_start white_end green_start green_end yellow_start yellow_end red_start red_end highLimit max"
PLAGES = {"FUEL_FLOW": SIMPLE, "VACUUM": SIMPLE, "CABIN_ALTITUDE": SIMPLE, "CABIN_PRESSURE_DIFF": SIMPLE,
          "FUEL_QUANTITY": MOYEN, "TORQUE": MOYEN, "RPM": MOYEN, "TURBINE_N1": MOYEN, "TURBINE_N2": MOYEN, "TURBINE_NG": MOYEN,
          "OIL_TEMPERATURE": COMPLET, "OIL_PRESSURE": COMPLET, "ITTEngineOff": COMPLET, "ITTEngineOn": COMPLET,
          "MAIN_BUS_VOLTAGE": COMPLET, "HOT_BATTERY_BUS_VOLTAGE": COMPLET, "AIRSPEED": VITESSE}
MISC = """equivalent_airspeed_hud g_meter gps_altimeter_hud high_altitude_hud hud_show_aoa hud_show_battery hud_show_fuel hud_show_ground_alt
hud_show_gs hud_show_ias hud_show_radar_alt hud_show_tachometer hud_show_trim hud_speed_in_mach vcockpit_hud""".split()

FICHIERS = {
    "config/cameras.cfg": {"Version": VERSION, "VIEWS": {"eyepoint": 1, "external_camera_distance": 0}, "CAMERADEFINITION.N": CAMERA},
    "config/cockpit.cfg": {"Version": VERSION, "General": {"cockpit_type": 1}, "MISC": {k: 0 for k in MISC},
                           "FLAPS_LEVELS": {"flaps_level_1": 0, "flaps_level_full": 0},
                           "ATTITUDE_INDICATORS": {"attitude_indicator.N": 0}, "TURN_INDICATORS": {"turn_indicator.N": 0},
                           "DIRECTION_INDICATORS": {"direction_indicator.N": 0}, "AIRSPEED_INDICATORS": {"airspeed_indicator.N": 1},
                           "ALTIMETERS": {"altimeter.N": 1, "altimeter_position.N": 1}, "ANEMOMETERS": {"anemometer.N": 1},
                           **{s: {k: 0 for k in v.split()} for s, v in PLAGES.items()}},
    "panel/panel.cfg": {"Version": VERSION, "Color": {"Day": 0, "Night": 0, "Luminous": 0}},
}
erreurs = []


def err(f, msg):
    erreurs.append(f"{f} : {msg}")


def lire(chemin, nom):
    brut = open(chemin, "rb").read()
    if brut[:3] == b"\xef\xbb\xbf":
        err(nom, "marque BOM en tete")
    try:
        texte = brut.decode("utf-8")
    except UnicodeDecodeError as e:
        err(nom, f"texte qui n'est pas en UTF-8 a l'octet {e.start}")
        texte = brut.decode("latin-1")
    if "\t" in texte:
        err(nom, "tabulation")
    if texte.replace("\r\n", "").count("\r") or (b"\r\n" in brut and brut.count(b"\n") != brut.count(b"\r\n")):
        err(nom, "fins de ligne melangees")
    sections, sec = [], None
    for n, l in enumerate(texte.splitlines(), 1):
        l = l.strip()
        if not l or l.startswith(";"):
            continue
        m = re.fullmatch(r"\[([^\]]+)\]", l)
        if m:
            if m.group(1).lower() in [s[0].lower() for s in sections]:
                err(nom, f"section {m.group(1)} en double, ligne {n}")
            sec = (m.group(1), {})
            sections.append(sec)
            continue
        m = re.fullmatch(r"([A-Za-z][\w.]*) = (.+)", l)
        if not m or sec is None:
            err(nom, f"ligne {n} illisible : {l}")
            continue
        if m.group(1).lower() in [k.lower() for k in sec[1]]:
            err(nom, f"cle {m.group(1)} en double, ligne {n}")
        if ";" in m.group(2) or m.group(2).count('"') % 2:
            err(nom, f"point-virgule ou guillemet isole, ligne {n}")
        sec[1][m.group(1)] = m.group(2)
    return sections


def controler(nom, sections):
    attendu = FICHIERS[nom]
    vus = set()
    for s, cles in sections:
        modele = re.sub(r"\.\d+$", ".N", s)
        cible = next((a for a in attendu if a == modele), None)
        if cible is None:
            err(nom, f"section [{s}] absente de la documentation pour ce fichier")
            continue
        vus.add(cible)
        admises = {k.lower(): v for k, v in attendu[cible].items()}
        presentes = set()
        for k in cles:
            g = re.sub(r"\.\d+$", ".N", k).lower()
            presentes.add(g)
            if g in [o.lower() for o in OBSOLETES]:
                err(nom, f"[{s}] {k} est obsolete")
            if g not in admises:
                err(nom, f"[{s}] {k} n'existe pas")
        for k, oblig in admises.items():
            if oblig and k not in presentes:
                err(nom, f"[{s}] cle obligatoire {k} absente")
        for base in {re.sub(r"\.\d+$", "", k) for k in cles if re.search(r"\.\d+$", k)}:
            nums = sorted(int(k.rsplit(".", 1)[1]) for k in cles if re.fullmatch(re.escape(base) + r"\.\d+", k))
            if nums != list(range(len(nums))):
                err(nom, f"[{s}] {base} mal numerote : {nums}")
    for a in attendu:
        if a in ("Version", "VIEWS", "CAMERADEFINITION.N", "General", "Color") and a not in vus:
            err(nom, f"section [{a}] absente")
    print(f"{nom} : {len(sections)} sections, {sum(len(c) for _, c in sections)} cles")


def flottants(v, n, nom, quoi):
    m = re.fullmatch(r",\s+".join([f"({NOMBRE})"] * n), v)
    if not m:
        err(nom, f"{quoi} : {n} nombres separes par virgule et espace attendus, lu {v}")
        return [0.0] * n
    return [float(x) for x in m.groups()]


def cameras(sections, texte):
    nom = "config/cameras.cfg"
    d = dict(sections)
    e = flottants(d["VIEWS"]["eyepoint"], 3, nom, "eyepoint")
    oeil = (e[1] * 0.3048, e[2] * 0.3048, e[0] * 0.3048)
    cams = [(int(s.split(".")[1]), c) for s, c in sections if s.startswith("CAMERADEFINITION.")]
    if [n for n, _ in cams] != list(range(len(cams))):
        err(nom, "cameras mal numerotees")
    guids, titres, items = set(), set(), set()
    sous = {"Pilot": {"ClosePilot", "DefaultPilot", "LandingPilot", "CoPilot", "TrueCockpit", "PilotVR", "None"},
            "QuickView": {f"QuickView{i}" for i in range(1, 9)}, "FixedOnPlaneExtern": {"None"}}
    commentaires = [tuple(map(float, m)) for m in re.findall(rf"^; Avion : ({NOMBRE}), ({NOMBRE}), ({NOMBRE})\s*$", texte, re.M)]
    fixes = []
    for n, c in cams:
        g = c["GUID"]
        if not re.fullmatch(r"\{[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}\}", g) or g in guids:
            err(nom, f"camera {n} : GUID incorrect ou en double {g}")
        guids.add(g)
        t = c["Title"].strip('"')
        if t in titres:
            err(nom, f"camera {n} : titre en double {t}")
        titres.add(t)
        cat, sc, it = (c[k].strip('"') for k in ("Category", "SubCategory", "SubCategoryItem"))
        if cat not in ("Cockpit", "FixedOnPlane") or it not in sous.get(sc, ()):
            err(nom, f"camera {n} : {cat} / {sc} / {it}")
        if it != "None" and (cat, sc, it) in items:
            err(nom, f"camera {n} : {cat} / {sc} / {it} en double")
        items.add((cat, sc, it))
        org = c["Origin"].strip('"')
        if org != "Virtual Cockpit" and not (org == "Center" and cat == "FixedOnPlane"):
            err(nom, f"camera {n} : Origin {c['Origin']}")
        x = flottants(c["InitialXyz"], 3, nom, f"camera {n} InitialXyz")
        a = flottants(c["InitialPbh"], 3, nom, f"camera {n} InitialPbh")
        if max(map(abs, x)) > 500 or abs(a[0]) > 90 or abs(a[1]) > 180 or abs(a[2]) > 180 or not 0 <= float(c["InitialZoom"]) <= 512:
            err(nom, f"camera {n} : valeur hors bornes")
        if cat == "FixedOnPlane":
            base = oeil if org == "Virtual Cockpit" else (0.0, 0.0, 0.0)  # Center : centre du modele = reference
            fixes.append((n, t, [x[i] + base[i] for i in range(3)]))
    c0 = cams[0][1]
    if (c0["Category"], c0["SubCategory"]) != ('"Cockpit"', '"Pilot"'):
        err(nom, "la camera 0 doit etre Cockpit / Pilot")
    if len(fixes) != len(commentaires):
        err(nom, f"{len(fixes)} vues fixes et {len(commentaires)} commentaires de position")
    for (n, t, p), q in zip(fixes, commentaires):
        ecart = math.dist(p, q)
        print(f"  camera {n} {t:<20} avion {[round(v, 3) for v in p]}  commentaire {q}  ecart {ecart * 1000:.0f} mm")
        if ecart > 0.012:
            err(nom, f"camera {n} : la position calculee ne correspond pas au commentaire")


def plages(sections):
    nom = "config/cockpit.cfg"
    for s, c in sections:
        if s not in PLAGES:
            continue
        v = {k: float(x) for k, x in c.items()}
        for k in ("min", "max", "lowLimit", "highLimit"):
            if k not in v:
                err(nom, f"[{s}] {k} absent")
        if not v["min"] <= v["lowLimit"] < v["highLimit"] <= v["max"]:
            err(nom, f"[{s}] limites en desordre")
        for coul in ("low_red", "low_yellow", "white", "green", "yellow", "red"):
            a, b = v.get(coul + "_start"), v.get(coul + "_end")
            if (a is None) != (b is None):
                err(nom, f"[{s}] {coul} incomplet")
            elif a is not None and not v["min"] <= a < b <= v["max"]:
                err(nom, f"[{s}] {coul} hors echelle : {a} {b}")


racine = sys.argv[1]
for nom in FICHIERS:
    chemin = os.path.join(racine, nom)
    sections = lire(chemin, nom)
    controler(nom, sections)
    if nom.endswith("cameras.cfg"):
        cameras(sections, open(chemin, encoding="latin-1").read())
    if nom.endswith("cockpit.cfg"):
        plages(sections)
        for s, c in sections:
            for k, v in c.items():
                if k.startswith(("altimeter_position", "anemometer")):
                    flottants(v, 3, nom, k)
                if k.startswith(("turn_indicator", "airspeed_indicator.")):
                    flottants(v, 2, nom, k)
# Copie du panel.cfg dans le preset : memes regles, et memes valeurs que celle de common
copie = os.path.join(racine, "..", "presets", "Rays", "TBM960_Nez", "panel", "panel.cfg")
if os.path.exists(copie):
    a, b = lire(os.path.join(racine, "panel/panel.cfg"), "panel/panel.cfg"), lire(copie, "preset panel.cfg")
    controler("panel/panel.cfg", b)
    if a != b:
        err("preset panel.cfg", "valeurs differentes de celles de common")
print("\n".join(erreurs) if erreurs else "aucune erreur")
sys.exit(bool(erreurs))
