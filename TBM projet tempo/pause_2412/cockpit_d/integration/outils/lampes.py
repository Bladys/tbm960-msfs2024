# -*- coding: utf-8 -*-
"""lampes.py : eclairage du poste livre par la zone comportements (lampes.json, eclairage.cfg, effects). Memes principes que les feux exterieurs deja vus dans le jeu : un noeud vide par lampe, son axe Z dans le sens de la lumiere, un effet, un circuit de common/config/systems.cfg.
  noeuds(dossier)  ajoute les noeuds vides aux cinq niveaux du modele (le .bin ne change pas)
  regles(...)      systems.cfg et effets de la piece du poste ; dans le fuselage : les deux feux du poste s'en vont, ceux de l'acces passent sur le circuit ACCESS ; aile droite : phare sur son propre circuit (PULSE alterne)
  verifie(racine)  controle de tous les lightdef de l'avion : noeud a tous les niveaux, effet, circuit"""
import glob, json, os, re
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
    for f in sorted(glob.glob(C + "effects/*.fx")): copie(f.replace("\\", "/"), mod + "/effects/" + os.path.basename(f))
    r = objet + "/attachments/Rays/TBM960_Fuselage/config/systems.cfg"; t = lit(r); k = [0]; L = []
    for l in t.splitlines(True):
        m = re.match(r"lightdef\.\d+(\s*=\s*Name:(\S+).*)$", l, re.S)
        if m:
            if m.group(2) in ("CABINE_FEU_POSTE_D", "CABINE_FEU_POSTE_G"): continue
            if m.group(2) in ("CABINE_FEU_ACCES_D", "CABINE_FEU_ACCES_G"): l, n = re.subn(r"#Type:7 #Index:1 (.*?)#PotentiometerIndex:1 #EmMesh:\S+ #EmMeshMaterialName:\S+", r'#Type:10 #Index:2 \1#PotentiometerIndex:0 #EmMesh:"" #EmMeshMaterialName:LIGHTS', l); assert n == 1, l
            l = re.sub(r"^lightdef\.\d+", "lightdef.%d" % k[0], l); k[0] += 1
        L.append(l)
    assert k[0] == t.count("\nlightdef.") - 2, k; ecrit(r, "".join(L)); r = objet + "/attachments/Rays/TBM960_Aile_Droite/config/systems.cfg"; t, n = re.subn(r"(Name:PhareAtterrissageDroit #Type:5 )#Index:1", r"\1#Index:2", lit(r)); assert n == 1 or "Name:PhareAtterrissageDroit #Type:5 #Index:2" in t; ecrit(r, t); return k[0]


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
            if not a["EffectFile"].startswith(DU_JEU) and not os.path.exists(d + "/effects/%s.fx" % a["EffectFile"]): F.append("%s : effet absent : %s" % (q, a["EffectFile"]))
            ty, i = TYPES[int(a["Type"])], int(a["Index"])
            if ty != "AMBIENT" and len(K.get(ty, [])) < i: F.append("%s : %s demande le circuit %s numero %d, absent" % (q, nom, ty, i))
            em = a.get("EmMesh", "").strip('"')
            if em and "0" in G and em not in G["0"]: F.append("%s : maille d'emission absente : %s" % (q, em))
    return n, F


if __name__ == "__main__":
    import sys
    n, F = verifie(sys.argv[1]); print("%d lampes ; %s" % (n, F or "aucune faute"))
