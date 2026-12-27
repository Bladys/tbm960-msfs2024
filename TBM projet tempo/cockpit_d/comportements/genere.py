# -*- coding: utf-8 -*-
"""Écrit TBM960_COCKPIT.xml (comportements du poste) à partir de commandes.json. Ne corrigez jamais le XML à la main : changez outils/ecrit_commandes.py, relancez-le, puis relancez ce programme.

    python genere.py [--jeu DOSSIER] [--sortie FICHIER.xml] [--tout]

--jeu    : dossier de l'export du socle (noeuds.json, animations.json, TBM960_COCKPIT_NIVEAUX.xml). Par défaut le plus récent de cockpit_d/socle/jeu et de cockpit_d/integration/travail/jeu.
--sortie : fichier à écrire. Par défaut TBM960_COCKPIT.xml, à côté de ce programme.
--tout   : écrit aussi les composants dont le nœud n'existe pas encore dans l'export (par défaut ils sont laissés de côté et listés : un nœud absent fait une erreur dans le jeu).

Écrit aussi sons_de_clic.xml (lignes à mettre dans sound.xml), noeuds_a_part.json (nœuds que le socle ne doit pas fondre) et rapport.json (ce qui a été écrit, laissé de côté, et le pour cent de chaque position)."""
import argparse, glob, json, os, re, sys
from collections import OrderedDict as O
from xml.sax.saxutils import escape
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/") + "/"; COCKPIT = os.path.dirname(ICI[:-1]).replace("\\", "/") + "/"
GUID = "{8b1c6d52-3a7e-4f0b-9c55-2e960c0c9601}"
SANS_LUMIERE = ("DIS_", "SIE_", "SOL_", "COCKPIT_SIEGES")          # gravures peintes, que PANEL n'éclaire pas
NIVEAUX = [(60, 0), (16, 1), (5, 2), (1.8, 3), (0, 4)]


# ------------------------------------------------------------------ mouvements : la règle de socle/jeu.py (pistes)
def pistes(M):
    T, vus = O(), {}
    for m in M:
        n = m["noeud"]; v = {k: float(x) for k, x in m["positions"].items()}; lo, hi = min(v.values()), max(v.values())
        if hi - lo < 1e-6: lo, hi = (0.0, 360.0) if m["genre"] == "rotation" else (0.0, max(hi, 1.0))
        if m["genre"] == "rotation" and set(v) == {"REPOS", "CRAN"}: lo, hi = 0.0, 360.0
        if abs(hi) < 1e-9 and lo < 0: lo, hi = hi, lo
        k = vus.setdefault(n, []); nom = n if not k else n + {"rotation": "_ROTATION", "translation": "_TRANSLATION"}[m["genre"]] + ("" if m["genre"] not in k else str(k.count(m["genre"]) + 1)); k.append(m["genre"])
        T[nom] = dict(noeud=n, genre=m["genre"], bas=lo, haut=hi, repos=round(100 * (0 - lo) / (hi - lo), 3) + 0.0, rappel=bool(m.get("rappel")), pour_cent={a: round(100 * (x - lo) / (hi - lo), 3) + 0.0 for a, x in v.items()})
    return T


def lit(f): return json.load(open(f, encoding="utf-8"))


class Jeu:
    """Nœuds et animations : ceux de l'export quand il existe, sinon ceux que les zones annoncent."""
    def __init__(s, dossier):
        s.dossier = dossier.replace("\\", "/").rstrip("/") + "/"; s.noeuds = lit(s.dossier + "noeuds.json") if os.path.exists(s.dossier + "noeuds.json") else {}
        s.export = lit(s.dossier + "animations.json") if os.path.exists(s.dossier + "animations.json") else {}
        s.zones = O(); s.voyants = O()
        if os.path.exists(ICI + "porte_pilote.json"): s.zones.update(pistes(lit(ICI + "porte_pilote.json")))      # mouvements que la porte pilote refaite devra porter ; `coque` ne les livre plus
        for f in sorted(glob.glob(COCKPIT + "zones/*/sortie/mouvements.json")): s.zones.update(pistes(lit(f)))
        for f in sorted(glob.glob(COCKPIT + "zones/*/sortie/voyants.json")):
            for v in lit(f): s.voyants[v["noeud"]] = v
        s.anims = O(s.zones); s.anims.update(s.export)

    def existe(s, n): return n in s.noeuds
    def connu(s, n): return n in s.noeuds or n in s.voyants or any(a["noeud"] == n for a in s.anims.values())
    def matiere(s, m): return [n for n, v in s.noeuds.items() if m in v["matieres"]]

    def pct(s, anim, pos):
        a = s.anims.get(anim)
        if a is None: raise KeyError("animation absente : " + anim)
        if pos not in a["pour_cent"]: raise KeyError("position %s absente de %s : %s" % (pos, anim, list(a["pour_cent"])))
        return a["pour_cent"][pos]


def nombre(x): return ("%.3f" % x).rstrip("0").rstrip(".") or "0"


# ------------------------------------------------------------------ écriture
class Xml:
    def __init__(s): s.l = []; s.n = 0
    def ouvre(s, t, **a): s.l.append("\t" * s.n + "<%s%s>" % (t, "".join(' %s="%s"' % (k.rstrip("_"), escape(str(v), {'"': "&quot;"})) for k, v in a.items()))); s.n += 1
    def ferme(s, t): s.n -= 1; s.l.append("\t" * s.n + "</%s>" % t)
    def balise(s, t, v=None):
        if v is None or v == "": s.l.append("\t" * s.n + "<%s/>" % t)
        else: s.l.append("\t" * s.n + "<%s>%s</%s>" % (t, escape(str(v)), t))
    def note(s, t): s.l.append("\t" * s.n + "<!-- %s -->" % t.replace("--", "-"))


class Genere:
    def __init__(s, jeu, tout=False):
        s.j, s.tout = jeu, tout; s.D = lit(ICI + "commandes.json"); s.x = Xml(); s.absents, s.ecrits, s.table, s.fautes = [], O(), O(), []; s.anims_vues = O(); s.sons = O(); s.prises = O()

    # {NOEUD:POSITION} -> pour cent ; {ANIM_GD:n} et {ANIM_AVAR:n} -> nom des deux animations d'un chapeau de trim
    def trous(s, t, ou):
        def un(m):
            a, p = m.group(1), m.group(2)
            try:
                if a in ("ANIM_GD", "ANIM_AVAR"): return s.chapeau(p, a)
                return nombre(s.j.pct(a, p))
            except KeyError as e:
                s.fautes.append("%s : %s" % (ou, e.args[0])); return "0"
        return re.sub(r"\{([A-Z0-9_]+):([^{}]+)\}", un, str(t))

    def chapeau(s, n, quoi):
        L = [(k, a) for k, a in s.j.anims.items() if a["noeud"] == n and a["genre"] == "rotation"]; gd = ("gauche", "droite", "left", "right", "l", "r")
        lat = [k for k, a in L if any(m in gd for p in a["pour_cent"] for m in str(p).lower().replace("_", " ").split())]; autre = [k for k, a in L if k not in lat]
        r = lat if quoi == "ANIM_GD" else autre
        if not r: raise KeyError("chapeau %s : animation %s introuvable dans %s" % (n, "gauche-droite" if quoi == "ANIM_GD" else "avant-arrière", [k for k, a in L]))
        return r[0]

    def present(s, noeud, comp):
        if noeud is None or s.tout or s.j.existe(noeud): return True
        s.absents.append((comp, noeud)); return False

    def prise(s, noeud):
        """petite pièce invisible à cliquer à la place de la pièce visible, si l'export la contient"""
        if s.tout and not hasattr(s, "prevues"): s.prevues = {p["nom"] for p in lit(ICI + "prises.json")["prises"]} if os.path.exists(ICI + "prises.json") else set()      # version complète des bancs : prises prévues comprises
        return noeud + "_PRISE" if noeud + "_PRISE" in s.j.noeuds or s.tout and noeud + "_PRISE" in s.prevues else None

    def anim(s, nom, comp, ou=None):
        """note l'animation employée ; une animation absente est une faute"""
        if nom not in s.j.anims: s.fautes.append("%s : animation absente %s" % (comp, nom)); return False
        s.anims_vues.setdefault(nom, []).append(comp); return True

    def composant(s, ident, note=None):
        assert ident not in s.ecrits, "composant écrit deux fois : " + ident
        s.ecrits[ident] = 1
        if note: s.x.note(note)
        s.x.ouvre("Component", ID=ident)

    # ---------------- jeux de positions
    def jeux(s, noms):
        for n in noms:
            P = s.D["jeux_de_positions"][n]; x = s.x; x.ouvre("ParametersFn", Name="TBM960_Positions_" + n); x.ouvre("ReturnParameters"); x.ouvre("UseParametersFn", Name="ASOBO_Auto_Define_Positions_And_Tooltips_Helper")
            for k, p in enumerate(P): x.balise("POS_%d" % k, p)
            for p, t in P.items(): x.balise("POS_%s_TOOLTIP_CODE" % p, "'%s'" % t)
            x.ferme("UseParametersFn"); x.ferme("ReturnParameters"); x.ferme("ParametersFn")

    # ---------------- positions -> pour cent de l'animation
    def pour_cent(s, e, anim):
        P = list(e["positions"]); a = s.j.anims.get(anim)
        if a is None: return {}
        z = e.get("positions_zone"); ordre = sorted(a["pour_cent"], key=lambda k: a["pour_cent"][k])
        if z: noms = {p: z[p] for p in P}
        elif len(ordre) == len(P): noms = dict(zip(P, ordre))
        else: s.fautes.append("%s : %d positions, la zone en donne %d" % (e["composant"], len(P), len(ordre))); return {}
        manque = [n for n in noms.values() if n not in a["pour_cent"]]
        if manque: s.fautes.append("%s : positions %s absentes chez la zone (%s)" % (e["composant"], manque, list(a["pour_cent"]))); return {}
        v = {p: a["pour_cent"][noms[p]] for p in P}; s.table[e["composant"]] = O((p, [noms[p], v[p]]) for p in P)
        egal = {p: 100.0 * k / (len(P) - 1) for k, p in enumerate(P)}
        return {} if all(abs(v[p] - egal[p]) < 0.05 for p in P) else v

    # ---------------- une commande
    def commande(s, e):
        g, c = e["gabarit"], e["composant"]; ou = c; n = e["noeud"]
        if g is None or not c: return
        if g == "ASOBO_GT_Anim_Template": return                      # écrit avec les mouvements liés
        x = s.x; P = O(e.get("parametres", {}))
        if not s.present(n, c): return
        if g == "ASOBO_IT_HANDLING_Single_Yoke_Template":
            s.composant(c, e["nom"]); x.ouvre("UseTemplate", Name=g)
            for k, v in P.items(): x.balise(k, s.trous(v, ou))
            for k in ("ANIM_NAME_YOKE_X", "ANIM_NAME_YOKE_Y"): s.anim(P[k], c)
            x.ferme("UseTemplate"); x.ferme("Component"); return
        a = e.get("animation") or n; s.composant(c, "%s : %s. %s" % (e["code"], e["nom"], e["effet"])); x.ouvre("UseTemplate", Name=g)
        x.balise("IN_BASE_NAME", n); prise = s.prise(n)
        if prise:                                                     # la souris prend la boîte d'un nœud, pas ses faces : la zone de clic passe sur une petite pièce invisible, la pièce visible garde le mouvement et le surlignage (prises.json)
            P.pop("NODE_ID", None); x.balise("NODE_ID", prise); x.balise("MOUSERECT_HIGHLIGHT_NODE_ID", n); s.prises[n] = c
            if g != "ASOBO_CT_Joystick_Template":
                x.balise("PART_ID", P.pop("PART_ID", n))
                if "ANIM_NAME" not in P and a in s.j.anims: x.balise("ANIM_NAME", a)      # les masques n'ont pas de mouvement : rien à nommer
                if g in ("ASOBO_CT_Lever_Template", "ASOBO_CT_Wheel_Template"):      # le glissement suit la course de la pièce visible, comme avant
                    x.ouvre("SaveParameters", ID="Mouserect_Parameters", Append="Default"); x.balise("CALLBACK_DRAG_ANIM_NAME", P.get("ANIM_NAME", a)); x.balise("CALLBACK_DRAG_NODE_ID", n); x.ferme("SaveParameters")
        elif a != n and "ANIM_NAME" not in P: x.balise("ANIM_NAME", a)
        if g == "ASOBO_CT_Joystick_Template":
            for k in ("NODE_ID", "PART_ID"):
                if k in P: x.balise(k, P.pop(k))
            for k in ("ANIM_NAME_L_R", "ANIM_NAME_DN_UP"): v = s.trous(P.pop(k), ou); x.balise(k, v); s.anim(v, c)
        elif g != "ASOBO_CT_Simple_Interaction_Template": s.anim(a, c)
        x.balise("IE_TYPE", e["ie"][0]); x.balise("IE_NAME", e["ie"][1])
        if g == "ASOBO_CT_Button_Template": x.balise("BUTTON_TYPE", "Push")
        x.ouvre("SaveParameters", ID="Interaction_Parameters"); x.balise("TOOLTIPS_TITLE", "'%s'" % e["bulle"]); x.balise("TOOLTIPS_TITLE_IS_DYNAMIC", "True"); x.ferme("SaveParameters")
        if e.get("bulle_valeur"): x.balise("IE_TOOLTIP_VALUE", s.trous(e["bulle_valeur"], ou)); x.balise("IE_TOOLTIP_VALUE_ID")
        elif g in ("ASOBO_CT_Button_Template", "ASOBO_CT_Simple_Interaction_Template", "ASOBO_CT_Toggle_Interaction_Template", "ASOBO_CT_Joystick_Template", "ASOBO_CT_Knob_Infinite_Template"): x.balise("NO_TOOLTIP_VALUE")
        if e.get("jeu"): x.balise("GET_SETTINGS", "TBM960_Positions_" + e["jeu"])
        if e.get("reglage"): x.balise("GET_SETTINGS_CONFIG", e["reglage"])
        if e.get("variable") and not e.get("reglage") and g != "ASOBO_CT_Toggle_Interaction_Template" and not any(k.endswith("_CHECK") for k in e.get("codes", {})):
            t, v = e["variable"].rsplit(":", 1); x.balise("VAR_TYPE", t); x.balise("VAR_NAME", v)
        if e.get("jeu"):
            V = s.pour_cent(e, a)
            if len(V) == 2 and P.get("USE_SIMPLE_TOGGLE_INTERACTION") != "False" and "ANIM_CODE" not in P:      # deux positions : le kit en fait une bascule simple, qui va toujours de 0 à 100 % et ignore POS_<N>_ANIM_PERCENT
                p, q = V.values(); x.balise("ANIM_CODE", "(B:%s_%s) if{ %s } els{ %s }" % (e["ie"][0], e["ie"][1], nombre(q), nombre(p)))
            elif len(V) > 2 and list(V.values()) != sorted(set(V.values())) and "ANIM_CODE" not in P:      # animation livrée dans l'autre sens que la liste, ou deux positions au même endroit : le glissement du kit veut des pour cent croissants
                x.balise("ANIM_CODE", "(B:%s_%s) sp0 " % tuple(e["ie"]) + " els{ ".join("l0 %d == if{ %s }" % (k, nombre(v)) for k, v in enumerate(list(V.values())[:-1])) + " els{ %s" % nombre(list(V.values())[-1]) + " }" * (len(V) - 1))
            else:
                for p, v in V.items(): x.balise("POS_%s_ANIM_PERCENT" % p, nombre(v))
        for k, v in P.items(): x.balise(k, s.trous(v, ou))
        for k, v in e.get("codes", {}).items(): x.balise(k, s.trous(v, ou))
        if e.get("son"): x.balise("SOUND_EVENT_GROUP", e["son"][0]); x.balise("SOUND_EVENT_TYPE_ID", e["son"][1])
        b = e.get("poussoir")
        if b:
            x.ouvre("UseParametersFn", Name=b["fonction"]); x.ouvre("SaveParameters", ID=b["sauve"]); s.anim(b["parametres"]["ANIM_NAME"], c)
            for k, v in b["parametres"].items(): x.balise(k, s.trous(v, ou))
            x.ferme("SaveParameters"); x.ferme("UseParametersFn")
        x.ferme("UseTemplate"); x.ferme("Component")

    def voyant(s, v):
        m = re.match(r"\{MATIERE:(\w+)\}$", v["noeud"]); L = s.j.matiere(m.group(1)) if m else [v["noeud"]]
        if m and not L: s.absents.append((v["composant"], "matière " + m.group(1))); return
        for k, n in enumerate(L):
            c = v["composant"] + ("" if k == 0 else "_%d" % (k + 1))
            if not s.present(n, c): continue
            s.composant(c, (v.get("quand") or "") + (" (%s)" % v["couleur"] if v.get("couleur") else "")); s.x.ouvre("UseTemplate", Name=v["gabarit"]); s.x.balise("NODE_ID", n); s.x.balise("COMPONENT_ID", "LUEUR_" + n); s.x.balise("EMISSIVE_CODE", s.trous(v["code"], c))
            if "Visibility" in v["gabarit"]: s.x.balise("VISIBILITY_CODE", s.trous(v["code"], c) + " 0 >")      # vrai ou faux : la nuit, la force est très petite et ne doit pas faire disparaître la pièce
            s.x.ferme("UseTemplate"); s.x.ferme("Component")

    def lie(s, a):
        x = s.x
        if a["genre"] == "visibilité":
            if s.present(a["noeud"], a["composant"]):
                s.composant(a["composant"], a["effet"]); x.ouvre("UseTemplate", Name=a["gabarit"]); x.balise("NODE_ID", a["noeud"]); x.balise("COMPONENT_ID", "VISIBLE_" + a["noeud"]); x.balise("VISIBILITY_CODE", a["code"]); x.ferme("UseTemplate"); x.ferme("Component")
            return
        n = s.j.anims.get(a["animation"], {}).get("noeud") or re.sub(r"_(TRANSLATION|ROTATION)\d*$", "", a["animation"])
        if not s.present(n, a["composant"]) or not s.anim(a["animation"], a["composant"]): return
        s.composant(a["composant"], a["effet"]); x.ouvre("UseTemplate", Name=a["gabarit"]); x.balise("ANIM_NAME", a["animation"]); x.balise("ANIM_CODE", s.trous(a["code"], a["composant"])); x.balise("ANIM_LAG", a["lag"]); x.ferme("UseTemplate"); x.ferme("Component")

    # ---------------- tout
    def tout_ecrire(s):
        D, x = s.D, s.x; x.l.append('<?xml version="1.0" encoding="utf-8"?>'); x.ouvre("ModelInfo", guid=GUID, version="1.1"); x.ouvre("LODS"); f = s.j.dossier + "TBM960_COCKPIT_NIVEAUX.xml"
        L = re.findall(r'<LOD minSize="([^"]+)" ModelFile="([^"]+)"', open(f, encoding="utf-8").read()) if os.path.exists(f) else [(str(t), "TBM960_COCKPIT_LOD%d.gltf" % k) for t, k in NIVEAUX]
        for t, m in L: x.l.append('\t' * x.n + '<LOD minSize="%s" ModelFile="%s"/>' % (t, m))
        x.ferme("LODS"); x.ouvre("CompileBehaviors", version="2")
        for i in ("Asobo_EX1\\Index.xml", "Asobo_EX1\\DefaultConfig.xml", "ASOBO_EX1\\InteriorDefs.xml"): x.l.append("\t" * x.n + '<Include ModelBehaviorFile="%s"/>' % i)
        x.note("TBM 960 : comportements du poste détaillé. Écrit par cockpit_d/comportements/genere.py : ne pas corriger à la main"); x.note("Jeux de positions, de bas en haut ou de gauche à droite. Le texte entre apostrophes est celui de la bulle")
        s.jeux([n for n in D["jeux_de_positions"] if any(e.get("jeu") == n for e in D["commandes"])])
        x.note("Réglages communs des interactions, à charger avant les gabarits de clic"); x.ouvre("Component", ID="CONFIG"); x.ouvre("Parameters", Type="Override"); x.balise_vide = None; x.l.append("\t" * x.n + '<UseParametersFn Name="ASOBO_Configure_Global_Parameters"/>'); x.ferme("Parameters"); x.ferme("Component"); s.ecrits["CONFIG"] = 1
        x.note("================ Commandes, dans l'ordre du catalogue ================")
        for e in D["commandes"]: s.commande(e)
        x.note("================ Pièces qui suivent une commande ================")
        for a in D["animations"]: s.lie(a)
        x.note("================ Voyants, gravures éclairées et écrans ================")
        for v in D["voyants"]: s.voyant(v)
        G = sorted(s.j.matiere("CKP_GRAVURES"))
        for n in G:
            nuit = not n.startswith(SANS_LUMIERE); s.composant("GRAVURES_" + n); x.ouvre("UseTemplate", Name="ASOBO_GT_Component_Emissive_Template"); x.balise("NODE_ID", n); x.balise("COMPONENT_ID", "GRAVURES_" + n)
            x.balise("EMISSIVE_CODE", "(L:1:TBM960_LUM_GRAVURES, number)" if nuit else "0"); x.ferme("UseTemplate"); x.ferme("Component")
        s.gravures = G; x.note("================ Automatismes ================")
        for a in D["automatismes"]:
            s.composant(a["id"], a["effet"]); x.ouvre("UseTemplate", Name="ASOBO_Update_Template"); x.balise("UPDATE_FREQUENCY", nombre(a["hz"])); x.balise("UPDATE_CODE", s.trous(a["code"], a["id"])); x.ferme("UseTemplate"); x.ferme("Component")
        x.ferme("CompileBehaviors"); x.ferme("ModelInfo"); return "\n".join(x.l) + "\n"


# nœuds fixes cliquables ou éclairés, que le socle fondrait dans la zone
def a_part(D, j):
    mob = {a["noeud"] for a in j.anims.values()}; r = []
    for e in D["commandes"]:
        if e.get("composant") and e.get("ie") and e["noeud"] not in mob and not e["noeud"].endswith(("_LUM", "_VERRE")): r.append(e["noeud"])
    return sorted(set(r))


def avertit(j):
    """réglages de l'export qui ne se voient pas dans les nœuds : matière des écrans (essais du 24/12 dans le jeu), nœuds des lampes"""
    r = []; f = j.dossier + "model/TBM960_COCKPIT_LOD0.gltf"
    for m in (lit(f)["materials"] if os.path.exists(f) else []):
        if m["name"].startswith("TBM960_ECRAN"):
            e, k = max(m.get("emissiveFactor", [0])), m.get("pbrMetallicRoughness", {}).get("metallicFactor", 1)
            if e < 19000 or k < .8: r.append("matière %s : %g cd/m² et métal %g ; il faut 20 000 et 0,85, sinon l'écran est sombre et voilé" % (m["name"], e, k))
    if os.path.exists(ICI + "lampes.json"):
        n = [x["nom"] for x in lit(ICI + "lampes.json")["noeuds"] if x["nom"] not in j.noeuds]
        if n and j.noeuds: r.append("lampes du poste : %d nœuds de lampes.json absents de l'export, ne pas poser eclairage.cfg" % len(n))
    return r


def ecrit(f, t): open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f)


def export_du_jour():
    """dossier de l'export le plus récent : celui du socle, ou celui qu'integration refait pour la copie d'essai"""
    L = [d for d in (COCKPIT + "socle/jeu", COCKPIT + "integration/travail/jeu") if all(os.path.exists(d + "/" + f) for f in ("noeuds.json", "animations.json", "model/TBM960_COCKPIT_LOD0.gltf"))]
    return max(L, key=lambda d: os.path.getmtime(d + "/noeuds.json")) if L else COCKPIT + "socle/jeu"


def principal(jeu=None, sortie=None, tout=False, muet=False):
    j = Jeu(jeu or export_du_jour()); g = Genere(j, tout); t = g.tout_ecrire(); sortie = sortie or ICI + "TBM960_COCKPIT.xml"
    import xml.etree.ElementTree as ET
    ET.fromstring(t.encode("utf-8")); ecrit(sortie, t); ecrit(ICI + "noeuds_a_part.json", json.dumps(a_part(g.D, j), ensure_ascii=False, indent=1) + "\n")
    non = sorted(set(j.anims) - set(g.anims_vues)); lum = sorted(n for n in j.voyants if not any(v["noeud"] == n for v in g.D["voyants"]))
    R = O(sortie=sortie, export=j.dossier[len(COCKPIT):] if j.dossier.startswith(COCKPIT) else j.dossier, noeuds_de_l_export=len(j.noeuds), composants=len(g.ecrits), laisses_de_cote=[list(a) for a in g.absents], fautes=g.fautes, animations_sans_commande=non, voyants_sans_condition=lum, gravures=len(g.gravures), avertissements=avertit(j), positions=g.table)
    V = [p["nom"] for p in lit(ICI + "prises.json")["prises"]] if os.path.exists(ICI + "prises.json") else []; livrees = [n for n in j.noeuds if "_PRISE" in n]      # zones de clic à part
    R["prises"] = O(ecrites=list(g.prises), attendues_dans_l_export=[n for n in V if n not in j.noeuds], sans_commande=[n for n in livrees if n[:-6] not in g.prises])
    ecrit(ICI + "rapport.json", json.dumps(R, ensure_ascii=False, indent=1) + "\n"); g.rapport = json.loads(json.dumps(R))
    if not muet:
        print("%s : %d composants, %d lignes, %d octets" % (os.path.basename(sortie), len(g.ecrits), t.count("\n"), len(t.encode("utf-8"))))
        print("nœuds absents de l'export : %d composants laissés de côté%s" % (len(g.absents), " (" + ", ".join(sorted({a[1] for a in g.absents}))[:900] + ")" if g.absents else ""))
        print("fautes : %d%s" % (len(g.fautes), "".join("\n  " + f for f in g.fautes))); print("animations sans commande :", non); print("voyants livrés sans condition :", lum)
        print("prises : %d écrites ; attendues dans l'export : %s ; sans commande : %s" % (len(g.prises), R["prises"]["attendues_dans_l_export"] or "aucune", R["prises"]["sans_commande"] or "aucune"))
        for a in R["avertissements"]: print("à corriger dans l'export :", a)
    return g, t


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--jeu"); p.add_argument("--sortie"); p.add_argument("--tout", action="store_true"); a = p.parse_args(); g, t = principal(a.jeu, a.sortie, a.tout); sys.exit(1 if g.fautes else 0)
