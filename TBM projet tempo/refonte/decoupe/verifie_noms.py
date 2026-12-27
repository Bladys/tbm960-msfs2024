# -*- coding: utf-8 -*-
"""Chaque nom de noeud cite par un module du fuselage (comportements, feux) existe-t-il dans CE module, a tous les niveaux ou il compte ? Et les dix pieces cliquables ou animees nommees par le cahier sont-elles la ou il faut ?
    python verifie_noms.py <dossier du projet : contient model/ et paquet/>
Un clic ou une animation ne traverse jamais la frontiere d'un module : un nom cite ailleurs que chez la piece serait muet."""
import sys, os, re, glob, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "avion", "src")); sys.dont_write_bytecode = True
import decoupe as DC
J = sys.argv[1]; mal = 0
VOULU = {**{n: "TBM960_PORTES" for n in ("PORTE_CABINE_MESH", "ESCALIER_MESH", "PORTE_PILOTE_MESH", "PORTE_SOUTE_MESH", "ISSUE_MESH", "ISSUE_BAIE_MESH", "GPU_TRAPPE_MESH", "PRISE_DE_PARC_MESH", "GPU_CABLE")}, "KARMAN_PORTE_OXY_MESH": "TBM960_FUSELAGE"}


def noms(f): return {n["name"] for n in json.load(open(f, encoding="utf-8"))["nodes"]}


def dit(ok, t):
    global mal
    mal += not ok; print(("ok     " if ok else "ECHEC  ") + t)


for base in [os.path.join(J, "model")] + sorted({os.path.dirname(os.path.dirname(d)) for d in glob.glob(os.path.join(J, "paquet", "PackageSources", "SimObjects", "Airplanes", "*", "attachments", "Rays", "TBM960_Portes", "model"))}):
    nu = os.path.basename(base) == "model"; ou = {m: base if nu else os.path.join(base, DC.DOSSIER[m], "model") for m in DC.MODELES}; N = {m: [noms(f) for f in sorted(glob.glob(os.path.join(ou[m], m + "_LOD?.gltf")))] for m in DC.MODELES}; tous = {n: m for m in DC.MODELES for n in N[m][0]}; lieu = "model" if nu else base.split("Airplanes")[1].split(os.sep)[1]
    double = sorted(n for n in tous if sum(n in N[m][0] for m in DC.MODELES) > 1); dit(not double, "%s : aucun noeud present dans deux modules %s" % (lieu, double[:5] or ""))
    faux = ["%s : %s" % (n, [m for m in DC.MODELES if n in N[m][0]]) for n, m in VOULU.items() if n not in N[m][0]]; dit(not faux, "%s : les %d pieces nommees par le cahier sont dans leur module %s" % (lieu, len(VOULU), faux or ""))
    for m in DC.MODELES:
        t = open(os.path.join(ou[m], m + ".xml"), encoding="utf-8").read(); t = re.sub(r"<!--.*?-->", "", t, flags=re.S); cites = {x for x in re.findall(r"[A-Za-z0-9_]+", t) if x in tous}; ailleurs = sorted(x for x in cites if x not in N[m][0]); champs = set(re.findall(r"<(?:NODE_ID|MESH_ID|PART_ID|ANIM_NODE|HIGHLIGHT_NODE_ID|IM_MESH)[^>]*>\s*([A-Za-z0-9_]+)\s*<", t)); perdus = sorted(x for x in champs if x not in N[m][0] and x.isupper() and re.search(r"_MESH$|^GPU_|^LUM_", x))
        dit(not ailleurs and not perdus, "%s : %-19s %2d noeuds cites dans ses comportements, tous chez lui %s" % (lieu, m, len(cites), (ailleurs + perdus) or "")); loin = sorted(x for x in cites for q, L in enumerate(N[m][:2]) if x not in L); dit(not loin, "%s : %-19s ces noeuds existent aux niveaux 0 et 1 %s" % (lieu, m, loin or ""))
        if not nu:
            f = os.path.join(base, DC.DOSSIER[m], "config", "systems.cfg"); s = open(f, encoding="utf-8").read() if os.path.exists(f) else ""; c = {x for x in re.findall(r"[A-Za-z0-9_]+", re.sub(r";.*", "", s)) if x in tous}; a = sorted(x for x in c if x not in N[m][0]); fx = sorted(set(re.findall(r"EffectFile:\s*([A-Za-z0-9_]+)", s))); sans = [x for x in fx if x.startswith("TBM") and not os.path.exists(os.path.join(base, DC.DOSSIER[m], "effects", x + ".fx"))]; dit(not a and not sans, "%s : %-19s %2d noeuds cites dans systems.cfg, tous chez lui ; %d effets a cote %s" % (lieu, m, len(c), len(fx), (a + sans) or ""))
print("NOMS : tout est conforme" if not mal else "NOMS : %d ECHEC(S)" % mal); sys.exit(bool(mal))
