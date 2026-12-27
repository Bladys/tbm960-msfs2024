# -*- coding: utf-8 -*-
"""lampes.py : eclairage du poste livre par la zone comportements (lampes.json, eclairage.cfg, effects). Memes principes que les feux exterieurs deja vus dans le jeu : un noeud vide par lampe, son axe Z dans le sens de la lumiere, un effet, un circuit de common/config/systems.cfg.
  noeuds(dossier)  ajoute les noeuds vides aux cinq niveaux du modele (le .bin ne change pas)
  regles(...)      systems.cfg et effets de la piece du poste ; dans le module qui porte les plafonniers (TBM960_Fuselage en 0.7.0, TBM960_Cabine depuis la refonte ; reconnu a ses lignes, sans variable) : les deux feux du poste s'en vont, ceux de l'acces passent sur le circuit ACCESS ; aile droite : phare sur son propre circuit (PULSE alterne)
  effets(...)      tous les .fx de l'avion : completes a six sections, ranges dans common/effects et dans effects/ a la racine du paquet, retires des modules (rien n'eclairait en jeu le 25/12)
  verifie(racine)  controle de tous les lightdef de l'avion : noeud a tous les niveaux, effet, circuit"""
import glob, json, os, re, unicodedata
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); C = ICI + "/../../comportements/"; NOM = "TBM960_COCKPIT"
TYPES = {1: "BEACON", 2: "STROBE", 3: "NAV", 4: "PANEL", 5: "LANDING", 6: "TAXI", 7: "RECOGNITION", 8: "WING", 9: "LOGO", 10: "CABIN", 11: "PEDESTAL", 12: "GLARESHIELD", 13: "AMBIENT"}
DU_JEU = "LIGHT_ASOBO_"                                        # effets fournis par le simulateur


def livre(): return all(os.path.exists(C + f) for f in ("lampes.json", "eclairage.cfg")) and bool(glob.glob(C + "effects/*.fx"))


def noeuds(dossier):
    L = json.load(open(C + "lampes.json", encoding="utf-8"))["noeuds"]; k = 0
    for f in sorted(glob.glob(dossier + "/%s_LOD*.gltf" % NOM)):
        t = open(f, encoding="utf-8").read(); j = json.loads(t); N = j["nodes"]; I = {n["name"]: i for i, n in enumerate(N)}; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}

        def place(i):
            p = np.zeros(3)
            while i is not None: assert "matrix" not in N[i] and "scale" not in N[i] and N[i].get("rotation", [0, 0, 0, 1])[3] > .999999, "noeud tourne au repos : " + N[i]["name"]; p += N[i].get("translation", [0, 0, 0]); i = par.get(i)
            return p
        for l in L:
            p = I.get(l["parent"], I.get("COCKPIT_VIB_Y", j["scenes"][0]["nodes"][0])); n = {"name": l["nom"], "extensions": {"ASOBO_unique_id": {"id": l["nom"]}}, "rotation": l["quaternion"], "translation": [round(float(v), 6) for v in np.array(l["position_m"]) - place(p)]}
            if l["nom"] in I:
                i = I[l["nom"]]; assert "mesh" not in N[i]; ancien = par.get(i); N[i] = n
                if ancien != p: N[ancien]["children"].remove(i); N[p].setdefault("children", []).append(i); par[i] = p
            else: i = len(N); N.append(n); I[l["nom"]] = i; N[p].setdefault("children", []).append(i); par[i] = p
        s = json.dumps(j, ensure_ascii=False, separators=(",", ":"))
        if s != t: open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(s); os.replace(f + ".neuf", f)
        k += 1
    return len(L), k


def regles(lit, ecrit, copie, objet, mod):
    """lit, ecrit, copie : ceux de integre.py"""
    ecrit(mod + "/config/systems.cfg", "; TBM 960 : lampes du poste. Fichier pose par integration/outils/lampes.py\n[Version]\nmajor = 1\nminor = 1\n\n" + open(C + "eclairage.cfg", encoding="utf-8").read())
    import lieux; B = "" if os.path.isabs(objet) else lieux.DST + "/"      # objet est ecrit depuis la racine de la copie
    R = [r[len(B):] for r in sorted(glob.glob(B + objet + "/attachments/Rays/*/config/systems.cfg")) if "Name:CABINE_FEU_ACCES_D" in open(r, encoding="utf-8").read()]; assert len(R) == 1, "plafonniers de la cabine : un seul module attendu, trouve %s" % R
    r = R[0].replace("\\", "/"); t = lit(r); k = [0]; L = []; reste = sum("Name:CABINE_FEU_POSTE_%s " % c in t for c in "DG"); assert reste in (0, 2), "feux du poste : %d ligne(s) sur 2" % reste
    for l in t.splitlines(True):
        m = re.match(r"lightdef\.\d+(\s*=\s*Name:(\S+).*)$", l, re.S)
        if m:
            if m.group(2) in ("CABINE_FEU_POSTE_D", "CABINE_FEU_POSTE_G"): continue
            if m.group(2) in ("CABINE_FEU_ACCES_D", "CABINE_FEU_ACCES_G"): l, n = re.subn(r"#Type:7 #Index:1 (.*?)#PotentiometerIndex:1 #EmMesh:\S+ #EmMeshMaterialName:\S+", r'#Type:10 #Index:2 \1#PotentiometerIndex:0 #EmMesh:"" #EmMeshMaterialName:LIGHTS', l); assert n == 1 or "#Type:10 #Index:2 " in l, l
            l = re.sub(r"^lightdef\.\d+", "lightdef.%d" % k[0], l); k[0] += 1
        L.append(l)
    assert k[0] == t.count("\nlightdef.") - reste, k; ecrit(r, "".join(L)); r = objet + "/attachments/Rays/TBM960_Aile_Droite/config/systems.cfg"; t, n = re.subn(r"(Name:PhareAtterrissageDroit #Type:5 )#Index:1", r"\1#Index:2", lit(r)); assert n == 1 or "Name:PhareAtterrissageDroit #Type:5 #Index:2" in t; ecrit(r, t); return k[0]


# Format herite des effets (documentation publique de Microsoft ESP, << Special Effects >>) : une source fixe, sans fin, qui porte une lumiere. Les trois sections de la documentation MSFS 2024 gardent NOS valeurs.
ZERO = lambda *noms: "".join("%s=0.00, 0.00\n" % n for n in noms)
TETE = "[Library Effect]\nLifetime=5\nVersion=2.00\nDisplay Name=%s\nRadius=-1\nPriority=0\n\n[Properties]\nCockpit=1\nVirtualCockpit=1\nSpot=1\nTower=1\nMap=0\n\n"
SOURCE = "[Emitter.0]\n" + ZERO("Lifetime", "Delay") + "Bounce=0.00\nNo Interpolate=1\nLight=1\n" + ZERO("Rate", "X Emitter Velocity", "Y Emitter Velocity", "Z Emitter Velocity", "Drag", "X Particle Velocity", "Y Particle Velocity", "Z Particle Velocity", "X Rotation", "Y Rotation", "Z Rotation", "X Offset", "Y Offset", "Z Offset", "Pitch", "Bank", "Heading") + "\n"
GRAIN = "[Particle.0]\nLifetime=0.00, 0.00\nType=19\n%s" + ZERO("X Scale Rate", "Y Scale Rate", "Z Scale Rate", "Drag", "Color Rate", "X Offset", "Y Offset", "Z Offset") + "Rotation=0.00, 0.00\nStatic=1\nFace=1, 1, 1\n\n"
SIX = ("Library Effect", "Properties", "Emitter.0", "Particle.0", "ParticleAttributes.0", "LightAttributes.0")
VOULU = {"ParticleAttributes.0": ("Blend Mode", "Color Start", "Color End"), "LightAttributes.0": ("Type", "Size", "Range", "Intensity", "Softness", "Volumetric", "ChannelInterior", "ChannelExterior")}


def lit_effet(t): return {m.group(1): dict((k.strip(), v.strip()) for k, v in (l.split("=", 1) for l in m.group(2).splitlines() if "=" in l and not l.lstrip().startswith(";"))) for m in re.finditer(r"(?ms)^\[([^\]]+)\][^\n]*\n(.*?)(?=^\[|\Z)", t)}


def complet(nom, t):
    """notre effet a trois sections -> les six sections ; nos valeurs ne changent pas ; ASCII pur, remarque a la fin"""
    S = lit_effet(t); mots = lambda d: "".join("%s=%s\n" % (k, ", ".join(x.strip() for x in v.split(","))) for k, v in d.items()); p = dict(S["Particle.0"]); p.setdefault("Z Scale", "1.00,1.00"); note = " ".join(re.findall(r"(?m)^\s*;\s*(.*)$", t)); note = unicodedata.normalize("NFKD", note.replace("\u2019", "'").replace("\u00b2", "2")).encode("ascii", "ignore").decode()
    source, grain = SOURCE, GRAIN % mots(p)
    if "Eclat" in S:                                              # feu a eclats : Rate = eclats par seconde, Lifetime = duree d'un eclat en secondes (format herite)
        d = lambda k: ", ".join(x.strip() for x in S["Eclat"][k].split(",")); source = source.replace("\nRate=0.00, 0.00\n", "\nRate=%s\n" % d("Rate")); grain = grain.replace("[Particle.0]\nLifetime=0.00, 0.00\n", "[Particle.0]\nLifetime=%s\n" % d("Lifetime")); assert source != SOURCE and d("Lifetime") in grain, nom
    return TETE % nom + source + grain + "[ParticleAttributes.0]\n" + mots(S["ParticleAttributes.0"]) + "\n[LightAttributes.0]\n" + mots(S["LightAttributes.0"]) + ("\n; " + note + "\n" if note else "")


def effets(lit, ecrit, oublie, dst, objet, copys, definition, poste=True):
    """oublie(r) : ce fichier de la copie n'est plus voulu. Rend la liste des effets."""
    E = {}; F = sorted(glob.glob(dst + "/" + objet + "/attachments/Rays/*/effects/*.fx")) + (sorted(glob.glob(C + "effects/*.fx")) if poste else [])
    for f in F:
        n = os.path.basename(f)[:-3]; x = complet(n, open(f, encoding="utf-8").read())
        assert E.get(n, x) == x, "deux effets differents du meme nom : " + n
        E[n] = x
        if "/attachments/" in f.replace("\\", "/"): oublie(os.path.relpath(f, dst).replace("\\", "/"))
    for n, x in E.items(): ecrit(objet + "/common/effects/%s.fx" % n, x); ecrit(copys + "/Effets/%s.fx" % n, x)
    d = lit(definition); src = copys.split("paquet/", 1)[1].replace("/", "\\")
    if "TBM960_Effets" not in d: d = d.replace("\t</AssetGroups>", "\t\t<AssetGroup Name=\"TBM960_Effets\">\n\t\t\t<Type>Copy</Type>\n\t\t\t<Flags>\n\t\t\t\t<FSXCompatibility>false</FSXCompatibility>\n\t\t\t</Flags>\n\t\t\t<AssetDir>%s\\Effets\\</AssetDir>\n\t\t\t<OutputDir>effects\\</OutputDir>\n\t\t</AssetGroup>\n\t</AssetGroups>" % src, 1); assert "TBM960_Effets" in d; ecrit(definition, d)
    return sorted(E)


def verifie_effets(racine):
    """racine : dossier de l'objet. Fautes : effet hors de common/effects, section ou valeur absente, texte non ASCII"""
    F = ["%s : effet hors de common/effects" % os.path.relpath(p, racine).replace("\\", "/") for p in glob.glob(racine + "/**/*.fx", recursive=True) if os.path.normpath(os.path.dirname(p)) != os.path.normpath(racine + "/common/effects")]; L = sorted(glob.glob(racine + "/common/effects/*.fx"))
    for p in L:
        b = open(p, "rb").read(); n = os.path.basename(p); S = lit_effet(b.decode("utf-8", "replace")); manque = [s for s in SIX if s not in S] + ["%s/%s" % (s, k) for s, K in VOULU.items() for k in K if k not in S.get(s, {})]
        if S.get("LightAttributes.0", {}).get("Type") == "spot": manque += [k for k in ("SpotInner", "SpotOuter") if k not in S["LightAttributes.0"]]
        if manque: F.append("%s : manque %s" % (n, ", ".join(manque)))
        if tuple(S) != SIX: F.append("%s : sections dans un autre ordre" % n)
        if any(c > 126 for c in b): F.append(n + " : caractere accentue")
        if S.get("ParticleAttributes.0", {}).get("Blend Mode") != "2": F.append(n + " : Blend Mode doit valoir 2")
        if S.get("LightAttributes.0", {}).get("ChannelInterior") != "1" and n.startswith("TBM960_POSTE"): F.append(n + " : n'eclaire pas l'interieur")
    return len(L), F


def verifie(racine):
    """racine : dossier de l'objet (common, attachments). Rend (nombre de lampes, fautes)."""
    e = open(racine + "/common/config/systems.cfg", encoding="utf-8").read(); K = {}; F = []; n = 0; vus = set()
    for i, nom, ty in re.findall(r"(?m)^circuit\.(\d+)\s*=\s*Name:(\S+)\s+#Type:CIRCUIT_LIGHT_(\w+)", e): K.setdefault(ty, []).append((int(i), nom))
    for p in sorted(glob.glob(racine + "/attachments/Rays/*/config/systems.cfg")):
        d = os.path.dirname(os.path.dirname(p)).replace("\\", "/"); q = os.path.basename(d); L = re.findall(r"(?m)^lightdef\.(\d+)\s*=\s*(.*)$", open(p, encoding="utf-8").read()); n += len(L)
        if [int(i) for i, _ in L] != list(range(len(L))): F.append("%s : numeros de lightdef avec un trou ou un double" % q)
        G = {}
        for f in sorted(glob.glob(d + "/model/*_LOD*.gltf")): G[f[-6]] = {x["name"] for x in json.load(open(f, encoding="utf-8"))["nodes"]}
        for _, l in L:
            a = dict(x.split(":", 1) for x in re.split(r"\s+#", l.strip())); nom = a["Name"]
            if nom in vus: F.append("%s : nom de lampe en double : %s" % (q, nom))
            vus.add(nom); manque = [k for k, s in G.items() if a["Node"] not in s]
            if manque: F.append("%s : %s absent des niveaux %s" % (q, a["Node"], ",".join(manque)))
            if not a["EffectFile"].startswith(DU_JEU) and not os.path.exists(racine + "/common/effects/%s.fx" % a["EffectFile"]): F.append("%s : effet absent : %s" % (q, a["EffectFile"]))
            ty, i = TYPES[int(a["Type"])], int(a["Index"])
            if ty != "AMBIENT" and len(K.get(ty, [])) < i: F.append("%s : %s demande le circuit %s numero %d, absent" % (q, nom, ty, i))
            em = a.get("EmMesh", "").strip('"')
            if em and "0" in G and em not in G["0"]: F.append("%s : maille d'emission absente : %s" % (q, em))
    return n, F


if __name__ == "__main__":
    import sys
    n, F = verifie(sys.argv[1]); print("%d lampes ; %s" % (n, F or "aucune faute"))
