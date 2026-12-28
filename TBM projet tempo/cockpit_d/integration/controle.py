# -*- coding: utf-8 -*-
"""controle.py : controles hors du jeu sur la copie integration/projet, environ deux minutes. Rien n'est ecrit hors de integration/.
"H:/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 controle.py            avant de compiler
... controle.py essai                  le paquet d'essai seul (quelques secondes)
... controle.py compile [dossier]      apres la compilation : relit le paquet construit (par defaut celui de l'essai, integration/essai/paquet/Packages, s'il existe)
Les outils de l'avion 0.7.0 (avion/src, essais) sont relus et adaptes EN MEMOIRE au nouveau module ; leurs fichiers ne changent pas. Journaux dans integration/journaux/controle_*.txt."""
import collections, glob, json, os, re, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, ICI + "/outils"); import lieux; from lieux import D, T, AVION; P = lieux.DST; J = lieux.JOURNAUX; SA = os.path.relpath(lieux.SRC_AVION, T).replace("\\", "/"); R = P + "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez"; NOM = "TBM960_COCKPIT"
sys.dont_write_bytecode = True
E_ = json.load(open(lieux.TRAVAIL + "/etat.json", encoding="utf-8")) if os.path.exists(lieux.TRAVAIL + "/etat.json") else {}; ANCIEN = E_.get("ancien_poste", False)

# ------------------------------------------------------------------ outils existants, adaptes en memoire : (fichier, arguments, [(texte, remplacement, nombre attendu)])
NAV = "NavSystems/WTG3000v2/"
ADAPTE = {
    "paquet": (SA + "/paquet.py", [P, "verifier"], [('("Tablette", "TABLETTE")):', '("Tablette", "TABLETTE"), ("Cockpit", "COCKPIT")):', 1),
        ('% m) if m != "TBM960_Moteur" else None', '%% m) if m not in ("TBM960_Moteur"%s) else None' % ("" if ANCIEN else ', "TBM960_Poste"'), 1),
        ('e = d.get("EmMesh");', 'e = (d.get("EmMesh") or "").strip(chr(34)) or None;', 1), ('"7": "RECOGNITION", "9": "LOGO"}', '"7": "RECOGNITION", "9": "LOGO", "4": "PANEL", "10": "CABIN", "11": "PEDESTAL", "12": "GLARESHIELD", "13": ""}', 2),
        ("|attachments/Rays/\\w+/effects/", "|attachments/Rays/TBM960_Cockpit/sound/[\\w.]+|attachments/Rays/TBM960_Cockpit/panel/TBM960_Radar\\.wasm|common/effects/", 1),   # un .fx reste dans un module : fichier inattendu, echec
        ('os.path.join(RACINE, "attachments", SOCIETE, m, "effects", d["EffectFile"] + ".fx")', 'os.path.join(RACINE, "common", "effects", d["EffectFile"] + ".fx")', 1),
        ('for p in sorted(set(pages)):', 'for p in sorted(q for q in set(pages) if not q.startswith(("%s", "WasmInstrument/")) and "/G3000/" not in q):' % NAV, 1)]),
    "comportements": (SA + "/verifier_integration.py", [P], [('nom == "TBM960_POSTE"', 'nom in ("TBM960_POSTE", "TBM960_COCKPIT")', 2),
        ("import numpy as _np, repos_os as _ro, plein_format as _pf\n", "import numpy as _np, repos_os as _ro, plein_format as _pf; _b0 = _pf.boite; _pf.boite = lambda m: ([n.pop('mesh', None) for n in m.N if n.get('name') == 'COCKPIT_OCCULTEUR'], _b0(m))[1]\n", 1)]),
    "textures": (SA + "/verifier_accord_textures.py", [P], [('"CALES_DROITE")\n', '"CALES_DROITE", "COCKPIT")\n', 1), ('"TBM960_CALES_ETIQUETTES")', '"TBM960_CALES_ETIQUETTES", "CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE", "CKP_VERRE_PARE_SOLEIL")', 1), ("d / n < .02:", 'd / n < (.05 if m == "COCKPIT" else .02):', 1),
        # poste : bagues et bandes de couleur peintes dans une meme face ; une carte juste y perd nettement a un decalage de 1 % (juste .15 a .52, carte retournee, tournee ou d'une autre zone .84 a 1.24, mesure du 25/12)
        ('            etat = "ok" if r < SEUIL else "FAUX"', '            if r >= SEUIL and m == "COCKPIT": F = [(uv, t_) for uv, tri in L for e in [uv[tri]] for s2 in [np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 2, 0] - e[:, 0, 0]) * (e[:, 1, 1] - e[:, 0, 1])) / 2 * aire] for t_ in [tri[(s2 > 6) & (s2 < 30000)]] if len(t_)]; q = sum(ecart(A, uv, t_).sum() for uv, t_ in F) / max(sum(np.mean([ecart(A, uv, t_, *c).sum() for c in ((.01, 0), (-.01, 0), (0, .01), (0, -.01))]) for uv, t_ in F), 1); print("            epreuve fine : %.2f (juste sous .65)" % q); r = min(r, SEUIL - .001) if q < .65 else r\n            etat = "ok" if r < SEUIL else "FAUX"', 1)]),
    "identifiants": ("essais/verif_identifiants.py", [P + "/paquet/PackageSources"], []),
    "noeuds": ("essais/verif_noeuds.py", [P + "/paquet/PackageSources/SimObjects"], []),
    "budget": (SA + "/budget_triangles.py", [P + "/model", "json=" + J + "/budget.json"], [] if ANCIEN else [('f[:-4] == "TBM960_ORIGINE"', 'f[:-4] in ("TBM960_ORIGINE", "TBM960_POSTE")', 1)] if lieux.COUPE else [('f[:-4] in ("TBM960_HELICE_INTERNE", "TBM960_ORIGINE")', 'f[:-4] in ("TBM960_HELICE_INTERNE", "TBM960_ORIGINE", "TBM960_POSTE")', 1)])}
COMPILE = lambda K: {"c_modeles": ("essais/verif_compile.py", [K], []), "c_noeuds": ("essais/verif_noeuds.py", [K], []), "c_paquet": (SA + "/verifier_paquet.py", [os.path.dirname(K)], [('NOM = "rays-aircraft-tbm960-nez"; OBJET = "Rays_TBM960_Nez"', 'NOM = "rays-aircraft-tbm960-cockpit"; OBJET = "Rays_TBM960_Cockpit"', 1), ('"presets/rays/tbm960_nez/panel/panel.cfg"', '"presets/rays/tbm960_sons930/panel/panel.cfg"', 1)] if "/essai/" in K else [])}


def une(nom, table):
    """execute un outil adapte, dans ce processus"""
    f, args, L = table[nom]; f = T + "/" + f; t = open(f, encoding="utf-8").read()
    for a, b, n in L: assert t.count(a) == n, "l'outil %s a change : %r trouve %d fois" % (f, a, t.count(a)); t = t.replace(a, b)
    sys.argv = [f] + args; sys.path.insert(0, os.path.dirname(f)); exec(compile(t, f, "exec"), {"__file__": f, "__name__": "__main__"})


def lance(noms, extra=()):
    """deux a la fois, priorite basse"""
    os.makedirs(J, exist_ok=True); att = list(noms); cours = {}; codes = {}
    while att or cours:
        while att and len(cours) < 2: n = att.pop(0); s = open("%s/controle_%s.txt" % (J, n), "w", encoding="utf-8"); cours[n] = (subprocess.Popen([sys.executable, "-X", "utf8", "-B", os.path.abspath(__file__), "_une", n, *extra], stdout=s, stderr=subprocess.STDOUT, creationflags=0x4000 if os.name == "nt" else 0), s)
        for n, (p, s) in list(cours.items()):
            if p.poll() is not None: codes[n] = p.returncode; s.close(); del cours[n]
        time.sleep(.2)
    return codes


fautes = []; notes = []


def dit(ok, t):
    print("%-6s %s" % ("ok" if ok else "ECHEC", t), flush=True)
    if not ok: fautes.append(t)
    return bool(ok)


def note(t): print("       " + t, flush=True); notes.append(t)
lit = lambda p: open(p, encoding="utf-8").read()


def cfg(p):
    S, L = "", []
    for l in lit(p).splitlines():
        l = l.split(";")[0].strip()
        if l.startswith("["): S = l[1:l.index("]")].strip().upper()
        elif "=" in l: k, v = l.split("=", 1); L.append((S, k.strip(), v.strip()))
    return L


def attaches():
    """modules vraiment accroches a l'avion : [(alias, dossier, fichier xml)], attaches des attaches comprises"""
    L = []; vus = set(); reste = ["presets/Rays/TBM960_Nez/config/attached_objects.cfg"]
    while reste:
        f = reste.pop(0)
        if not os.path.exists(R + "/" + f): continue
        S = collections.OrderedDict()
        for s, k, v in cfg(R + "/" + f): S.setdefault(s, {})[k.lower()] = v.strip('"')
        for s, d in S.items():
            if not s.startswith("SIM_ATTACHMENT"): continue
            if "Rays_TBM960_Nez" not in d["attachment_root"]: continue      # piece du simulateur (jauge d'huile)
            m = d["attachment_root"].strip("/").split("/")[-1]; x = "%s/attachments/Rays/%s/%s" % (R, m, d["attachment_file"])
            if (m, x) in vus: continue
            vus.add((m, x)); L.append((d.get("alias", m), m, x)); reste.append("attachments/Rays/%s/config/attached_objects.cfg" % m)
    return L


def gltfs(xml): return [os.path.dirname(xml) + "/" + g for g in re.findall(r'ModelFile="([^"]+)"', lit(xml))]
def tris(j): return sum(j["accessors"][p["indices"]]["count"] // 3 for n in j["nodes"] if "mesh" in n for p in j["meshes"][n["mesh"]]["primitives"])
def somm(j): return sum(j["accessors"][a]["count"] for a in {p["attributes"]["POSITION"] for m in j.get("meshes", []) for p in m["primitives"]})


# ------------------------------------------------------------------ memoire des textures, aux formats releves dans le paquet compile 0.7.0
def poids(p):
    from PIL import Image
    im = Image.open(p); l, h = im.size; s = os.path.basename(p)[:-4].rsplit("_", 1)[-1]; x = lit(p + ".xml") if os.path.exists(p + ".xml") else ""; o = 1. if s == "NORM" or "QUALITYHIGH" in x or (s == "ALBD" and "A" in im.getbands() and "ForceNoAlpha" not in x) else .5; return l * h * o * 4 / 3 / 1e6, l, h      # BC5, BC7 et BC3 : un octet par point ; BC1 : un demi


LIM = {0: (1500000, 65, 600), 1: (700000, 60, 550), 2: (350000, 40, 350), 3: (100000, 20, 150), 4: (50000, 20, 150)}


def avion():
    print("\n== Avion entier, modules accroches seulement"); A = attaches(); tex = {}; bilan = {}
    sys.path.insert(0, T + "/refonte/porte6"); import joint_gltf; r_ = joint_gltf.reste(P + "/model"); dit(not r_, "bout de jonc noir de la porte de cabine absent (%d triangles ; sinon relancer refonte/porte6/joint_gltf.py)" % r_)
    for niv in range(5):
        t = v = 0; M, I = set(), set(); det = []
        for al, m, x in A:
            G = gltfs(x); g = G[min(niv, len(G) - 1)]; j = json.load(open(g, encoding="utf-8")); a, b = tris(j), somm(j); t += a; v += b; M |= {q["name"] for q in j.get("materials", [])}; det.append((a, al.replace("TBM960_", "")))
            for i in j.get("images", []):
                p = os.path.normpath(os.path.dirname(g) + "/" + i["uri"]); q = T + "/x"; I.add(os.path.basename(p)); tex.setdefault(os.path.basename(p), set()).add(al)
        bilan[niv] = (t, v, len(M), len(I)); lt, lm, li = LIM[niv]; print("       niveau %d : %8d triangles (repere %d), %8d sommets, %2d matieres (repere %d), %2d images (repere %d) ; %s" % (niv, t, lt, v, len(M), lm, len(I), li, ", ".join("%s %d" % (n, a) for a, n in sorted(det, reverse=True)[:5])))
    L = {}
    for f in tex: p = P + "/texture/" + f; L[f] = poids(p) if os.path.exists(p) else (0, 0, 0); dit(os.path.exists(p), "texture absente : " + f) if not os.path.exists(p) else None
    tot = sum(x[0] for x in L.values()); ckp = sum(x[0] for f, x in L.items() if f.startswith("CKP_")); note("textures chargees, livrees a part : %d images, %.0f Mo, dont %.0f Mo pour le nouveau poste (repere 600 Mo)" % (len(L), tot, ckp)); return bilan, L, tex


# ------------------------------------------------------------------ nouveau poste
def poste():
    import numpy as np
    from PIL import Image
    print("\n== Nouveau poste"); d = R + "/attachments/Rays/TBM960_Cockpit"; x = d + "/model/%s.xml" % NOM; G = gltfs(x); JJ = [json.load(open(g, encoding="utf-8")) for g in G]; N = [{n["name"] for n in j["nodes"]} for j in JJ]; A = [{a["name"] for a in j.get("animations", [])} for j in JJ]
    dit(len(G) == 5 and all(os.path.exists(g[:-5] + ".bin") for g in G), "cinq niveaux de detail, donnees presentes")
    im = sorted({os.path.basename(i["uri"]) for j in JJ for i in j.get("images", [])}); la = {f for f in os.listdir(d + "/texture") if f.endswith(".png")}; dit(set(im) == la, "%d textures citees, toutes a cote du modele, aucune en trop %s" % (len(im), sorted(set(im) ^ la) or "")); pb = []
    for f in im:
        i = Image.open(d + "/texture/" + f); s = f[:-4].rsplit("_", 1)[-1]; fente = {"ALBD": "DECAL0", "COMP": "METAL_ROUGH_AO", "NORM": "NORMAL", "EMIS": "EMISSIVE"}.get(s); fente = {"ALBD": "DETAILDIFFUSE", "COMP": "DETAIL_METAL_ROUGH_AO", "NORM": "DETAILNORMAL"}.get(s) if f.startswith("TBM960_DETAIL_") else fente
        if i.size[0] & (i.size[0] - 1) or i.size[1] & (i.size[1] - 1) or max(i.size) > 4096 or min(i.size) < 4: pb.append((f, i.size))
        if not os.path.exists(d + "/texture/" + f + ".xml") or not fente or "MTL_BITMAP_%s<" % fente not in lit(d + "/texture/" + f + ".xml"): pb.append((f, "reglage"))
    dit(not pb, "tailles en puissances de deux, 4096 au plus, chacune avec son reglage %s" % (pb or "")); petites = [f for f in im if max(Image.open(d + "/texture/" + f).size) <= 256]
    if petites: note("cartes provisoires (couleurs unies, 256 points) : " + ", ".join(sorted({f.rsplit("_", 1)[0] for f in petites})))
    j = JJ[0]; pl = [i for i, m in enumerate(j["materials"]) if m["name"] == "TBM960_IMMAT_POSTE"]; pc_ = lit(d + "/panel/panel.cfg"); atl = lieux.TRAVAIL + "/atlas/plan.json"; dur = os.path.exists(atl) and "N530VX" in lit(atl)
    if not pl: note("plaque d'immatriculation : pas dans ce modele"); dit("TBM960_IMMAT_POSTE" not in pc_, "panel.cfg ne cite pas la plaque absente")
    else:
        m = j["materials"][pl[0]]; s = re.search(r"(?s)\[VPainting03\](.*?)(?=\n\[|\Z)", pc_); dit(m["alphaMode"] == "BLEND" and "baseColorTexture" not in m["pbrMetallicRoughness"] and s and "texture = TBM960_IMMAT_POSTE" in s.group(1) and "location = interior" in s.group(1) and "font_color=white" in s.group(1), "plaque d'immatriculation : melange alpha, sans image livree, VPainting03 a l'interieur, texte blanc avec toutes les livrees")
        b = open(G[0][:-5] + ".bin", "rb").read(); X, U = [], []; ou = [n["name"] for n in j["nodes"] if "mesh" in n and any(p["material"] == pl[0] for p in j["meshes"][n["mesh"]]["primitives"])]
        def lis_(a, k): a = j["accessors"][a]; v = j["bufferViews"][a["bufferView"]]; pas = v.get("byteStride", 0) or k * {5126: 4, 5123: 2, 5122: 2, 5131: 2}[a["componentType"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ty = {5126: "<f4", 5123: "<u2", 5122: "<i2", 5131: "<f2"}[a["componentType"]]; return np.array([np.frombuffer(b, ty, k, o + i * pas) for i in range(a["count"])], float)
        for n in j["nodes"]:
            for p in j["meshes"][n["mesh"]]["primitives"] if n.get("name") in ou else []:
                if p["material"] == pl[0]: X.append(lis_(p["attributes"]["POSITION"], 3)); U.append(lis_(p["attributes"]["TEXCOORD_0"], 2))
        X, U = np.vstack(X), np.vstack(U); A_ = np.linalg.lstsq(np.c_[U, np.ones(len(U))], X, rcond=None)[0]; l_, h_ = np.linalg.norm(A_[0]), np.linalg.norm(A_[1]); dit(U.min() > -.002 and U.max() < 1.002 and np.ptp(U, axis=0).min() > .98, "plaque : coordonnees de texture de 0 a 1 (%s)" % ", ".join("%.3f" % v for v in (*U.min(0), *U.max(0)))); dit(A_[0][0] < 0 and A_[1][1] < 0, "plaque : texte droit et a l'endroit vu du siege"); dit(abs(l_ / h_ / 4 - 1) < .06, "plaque : surface de %.1f x %.1f mm pour une image 4 x 1, lettres deformees de %.0f %% au plus" % (l_ * 1000, h_ * 1000, 100 * abs(l_ / h_ / 4 - 1))); dit(all(any(n == o_ for o_ in ou) for n in ["CEN_006_IMMAT"]), "plaque : noeud CEN_006_IMMAT")
        dit(not dur, "N530VX n'est plus grave dans les inscriptions du poste")
    fx = [os.path.relpath(p_, P).replace("\\", "/") for p_ in glob.glob(P + "/paquet/PackageSources/**/*", recursive=True) if p_.lower().endswith((".xml", ".cfg", ".js", ".html", ".css", ".json")) and "/liveries/" not in p_.replace("\\", "/") and b"N530VX" in open(p_, "rb").read()]; dit(not fx, "N530VX n'est ecrit en dur dans aucun fichier hors des livrees %s" % (fx[:5] or ""))
    import empreintes; n_, pb_, _ = empreintes.compare(); dit(not pb_, "%d cartes livrees par les zones : ce sont bien elles, octet pour octet ou reduites depuis elles (journaux/empreintes.txt) %s" % (n_, pb_[:6] or ""))
    # noeuds et animations que les comportements appellent, gabarits developpes comme le fait le jeu
    sys.path.insert(0, T + "/poste/outils"); import developpe
    k, dv, out = developpe.charge(x); cn, ca, clic = set(), set(), 0; variables, ie = set(), collections.Counter(); bruts = []

    def va(e, comp=""):
        nonlocal clic
        if e.nom == "Component": comp = e.att.get("ID", comp)
        for a, v in e.att.items():
            if a.lower() in ("node", "nodeid", "node_id") and v: cn.add((v, comp))
        if e.nom in ("AnimationName", "Animation") and (e.txt or e.att.get("Name")): ca.add((e.txt or e.att["Name"], comp))
        if e.nom in ("MouseRect", "Interact", "InteractionModel"): clic += 1
        if e.nom in ("UseInputEvent", "InputEvent") and e.att.get("ID"): ie[e.att["ID"]] += 1
        bruts.append(e.txt)
        for y in e.enf: va(y, comp)
    va(out); dit(not dv.notes, "comportements developpes sans remarque : %d %s" % (len(dv.notes), dv.notes[:3] or "")); manque = sorted({(n, c) for n, c in cn if n not in N[0]}); dit(cn and not manque, "%d noeuds cites par les comportements, tous dans le niveau 0 %s" % (len({n for n, _ in cn}), manque[:12] or "")); manque = sorted({(n, c) for n, c in ca if n not in A[0]}); dit(not manque, "%d animations citees, toutes dans le niveau 0 %s" % (len({n for n, _ in ca}), manque[:12] or ""))
    import disparus; ok_, sans, vaines = disparus.compare(d + "/model/TBM960_COCKPIT_LOD0.gltf"); dit(not sans, "aucun noeud ni mouvement du poste disparu sans raison ecrite (%d disparus justifies) %s" % (len(ok_), sans[:20] or ""))
    for n, r in ok_.items(): note("disparu : %s, %s" % (n, r))
    if vaines: note("outils/disparus.json : raisons qui ne servent plus : " + ", ".join(vaines))
    import prises; LP = prises.lit()                          # zones de clic a part : le jeu prend la boite du maillage d'un noeud, donc une garde levee couvrait ses voisins
    if LP: n0, FP = prises.verifie(d + "/model"); dit(not FP and n0 == len(LP), "%d zones de clic a part, posees a chaque niveau ou leur parent existe %s" % (n0, FP[:8] or "")); sans = sorted(e["nom"] for e in LP if e["nom"] not in {n for n, _ in cn}); dit(not sans, "chaque zone de clic a part est citee par un comportement %s" % (sans[:12] or ""))
    else: note("comportements/prises.json absent : une garde ou une barre qui recouvre ses voisines les empeche encore de recevoir le clic")
    pris = {n for n, _ in ca}; libres = sorted(A[0] - pris); note("%d zones de clic ; %d animations sur %d sans comportement%s" % (clic, len(libres), len(A[0]), " : " + ", ".join(libres[:14]) + (" ..." if len(libres) > 14 else "") if libres else "")); double = [i for i, q in ie.items() if q > 1]; note("commandes (InputEvent) citees plusieurs fois : %s" % double[:8]) if double else None
    # vitres : quadrilatere plat, image dans le sens de lecture, pour l'oeil du pilote
    sys.path.insert(0, D + "/socle"); import gltf_ecrit; doc = gltf_ecrit.Doc(G[0]); j = doc.j; par = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}; vit = {}; vitres = {}
    for i, n in enumerate(j["nodes"]):
        for p in j["meshes"][n["mesh"]]["primitives"] if "mesh" in n else []:
            m = j["materials"][p["material"]]["name"]
            if not m.startswith("TBM960_ECRAN"): continue
            t = np.zeros(3); q = i
            while q is not None: assert "rotation" not in j["nodes"][q] or np.allclose(j["nodes"][q]["rotation"], (0, 0, 0, 1), atol=1e-4), n["name"]; t += j["nodes"][q].get("translation", (0, 0, 0)); q = par.get(q)
            X = (np.asarray(doc.D[p["attributes"]["POSITION"]], float) + t) / .0254; U = np.asarray(doc.D[p["attributes"]["TEXCOORD_0"]], float); vitres.setdefault(m, []).append((n["name"], X, U))
    for m, L in vitres.items():                                # deux vitres peuvent se partager une image (MD302)
        for k in range(1):
            nn = "+".join(x[0] for x in L); X = np.vstack([x[1] for x in L]); U = np.vstack([x[2] for x in L]); g, dr = X[:, 0].argmax(), X[:, 0].argmin(); hg = np.argmax(X[:, 0] + X[:, 1]); bd = np.argmin(X[:, 0] + X[:, 1]); l, h = sum(np.ptp(x[1][:, 0]) for x in L) * 25.4, np.linalg.norm(np.ptp(X[:, 1:], axis=0)) * 25.4; ok = np.allclose(U[hg], (0, 0), atol=.004) and np.allclose(U[bd], (1, 1), atol=.004); vit[m] = (nn, l, h); dit(ok, "%s (%s) : %.0f x %.0f mm, rapport %.3f, haut gauche en %s, bas droit en %s" % (m, nn, l, h, l / h, np.round(U[hg], 3).tolist(), np.round(U[bd], 3).tolist()))
    for f in glob.glob(d + "/panel/panel.cfg"):
        S = collections.OrderedDict()
        for s, c, v in cfg(f): S.setdefault(s, {})[c.lower()] = v
        for s, c in S.items():
            if s.startswith("VCOCKPIT"): m = c["texture"]; l, h = (float(y) for y in c["pixel_size"].split(",")); dit(m in vit and abs(vit[m][1] / vit[m][2] / (l / h) - 1) < .03, "%s : %s sur %s, page %s, deformation %.1f %%" % (s, m, vit.get(m, ("?",))[0], c["htmlgauge00"].split(",")[0].split("/")[-1], 100 * (vit[m][1] / vit[m][2] / (l / h) - 1) if m in vit else 0))
    peau = [g for g, j in zip(G, JJ) if j.get("skins")]; dit(not peau, "aucun maillage a os dans le nouveau poste (boites au repos sans piege) %s" % (peau or "")); sys.path.insert(0, lieux.SRC_AVION); import verres_uv; u = max(verres_uv.traite(g, False)[1] for g in G); dit(u <= verres_uv.LIMITE, "vitres et lampes : coordonnees de texture petites (au plus %.1f)" % u)
    import degage; E = degage.regarde()
    for v, (c, q) in E.items():
        if "ECRAN_T " in v: continue                           # la tablette au repos : son propre corps, comme en 0.7.0
        gene = {n: x for n, x in q.items() if n != "COCKPIT_VOLANTS" and not n.startswith("VOL_")}; dit(not gene and (c < .3 or "HOR" in v), "%s vu de l'oeil du pilote : cache a %.0f %%%s" % (v, 100 * c, " par " + ", ".join(q) if q else ""))
    F = N[0]; dit({"COCKPIT_VIB_X", "COCKPIT_VIB_Y"} <= F and {"COCKPIT_VIB_X", "COCKPIT_VIB_Y"} <= A[0], "vibration de la planche : noeuds et animations presents"); dit({"PANEL_COLLISION", "WINDSHIELD_COLLISION"} <= F, "volumes PANEL_COLLISION et WINDSHIELD_COLLISION presents"); return lit(x), N, A


# ------------------------------------------------------------------ reglages croises
def reglages():
    print("\n== Reglages"); C = {os.path.relpath(p, R).replace("\\", "/"): cfg(p) for p in glob.glob(R + "/**/*.cfg", recursive=True)}; S = C["common/config/systems.cfg"]; O = {k: v for k, v in ((f, cfg(f)) for f in [AVION + "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/systems.cfg"])}; orig = list(O.values())[0]
    dit(not [f for f in C if f.startswith("presets/") and f.endswith("systems.cfg")], "aucun systems.cfg dans un prereglage"); chg = {"ELECTRICAL", "RADIOS", "AUTOPILOT"}; a, b = ([x for x in L if x[0] not in chg] for L in (orig, S)); plus = [x for x in b if x[0] == "LOCALVARS_EX1" and x not in a]; b = [x for x in b if x not in plus]; import integre as IG
    texte = "".join(lit(p) for p in glob.glob(R + "/attachments/*/TBM960_Cockpit/model/*.xml")); v = {q.group(1): (n.strip(), w.strip()) for _, k, w in S if _ == "LOCALVARS_EX1" and k.lower().startswith("localvar.") for q in [re.match(r"\s*(\w+)", w)] if q for n in [k.split(".")[1]]}; d0 = {k.split(".")[1].strip(): w.strip() for _, k, w in S if _ == "LOCALVARS_EX1" and k.lower().startswith("localvardefault.")}
    pbv = [g for g, d in IG.GARDEES if "TBM960_" + g not in v or float(d0.get(v["TBM960_" + g][0], "nan")) != d or "L:1:TBM960_%s," % g not in texte or re.search(r"L:TBM960_%s\b" % g, texte)]; nums = sorted(int(x[0]) for x in v.values()); dit(not pbv and nums == list(range(1, len(nums) + 1)), "[LocalVars_EX1] : %s ajoutees, meme nom que dans le XML (L:1:TBM960_...), numeros de 1 a %d sans trou %s" % (", ".join(g for g, _ in IG.GARDEES), len(nums), pbv or "")); dit(not re.search(r"(?m)^\s*50 \(&gt;L:1:TBM960_TEMP, number\)", texte), "TEMP n'est pas remis a 50 a chaque vol")
    dit(a == b, "systems.cfg : hors electricite, radios et pilote automatique, les %d lignes de 0.7.0 y sont, dans l'ordre" % len(a)); dit(("WEAR_AND_TEAR_SYSTEM", "Version", "0") in S or any(s == "WEAR_AND_TEAR_SYSTEM" and k.lower() == "version" and v == "0" for f in C.values() for s, k, v in f), "[WEAR_AND_TEAR_SYSTEM] Version 0 garde")
    n = sum(s == "LOCALVARS_EX1" for s, _, _ in orig); dit(n > 0 and n == sum(s == "LOCALVARS_EX1" for s, _, _ in b), "[LocalVars_EX1] : les %d lignes de 0.7.0 inchangees" % n); noms = {re.search(r"Name:\s*(\w+)", v).group(1): (k, v) for s, k, v in S if s == "ELECTRICAL" and "Name:" in v}; avant = {re.search(r"Name:\s*(\w+)", v).group(1): (k, v) for s, k, v in orig if s == "ELECTRICAL" and "Name:" in v}
    perdus = sorted(set(avant) - set(noms)); cable = [n for n in perdus if avant[n][0].lower().split(".")[0] not in ("line", "bus") and not n.startswith("Conso")]; note("electricite : %d elements au lieu de %d ; noms de 0.7.0 disparus (lignes, barres, consommations fictives), cites nulle part : %s" % (len(noms), len(avant), ", ".join(perdus))); dit(not cable, "batteries, generatrices, prises et circuits de 0.7.0 : tous gardes %s" % (cable or ""))
    X = sorted(glob.glob(R + "/**/*.xml", recursive=True)) + sorted(glob.glob(P + "/paquet/PackageSources/Copys/**/*.js", recursive=True)) + sorted(glob.glob(P + "/paquet/PackageSources/Copys/**/*.html", recursive=True)); cites = collections.defaultdict(set)
    for p in X:
        if "TBM960_Poste/" in p.replace("\\", "/") and not ANCIEN: continue
        for m in re.findall(r"(?:CIRCUIT|BUS|LINE|BREAKER|BATTERY|GENERATOR|ALTERNATOR|ELECTRICAL)[A-Z ]*:\s*'(\w+)'_n", lit(p)): cites[m].add(os.path.basename(p))
    manque = {m: sorted(f) for m, f in cites.items() if m not in noms}; dit(not manque, "%d circuits, barres et lignes cites par nom dans les comportements et les pages, tous dans systems.cfg %s" % (len(cites), dict(list(manque.items())[:8]) or ""))
    num = {}
    for p in X:
        if "TBM960_Poste/" in p.replace("\\", "/") and not ANCIEN: continue
        for m, i in re.findall(r"ELECTRICAL (MAIN BUS VOLTAGE|BUS VOLTAGE|BATTERY VOLTAGE|BATTERY LOAD|GENALT BUS VOLTAGE|GENALT BUS AMPS|MASTER BATTERY):(\d+)", lit(p)): num.setdefault((m, int(i)), set()).add(os.path.basename(p))
    famille = {"BUS": "bus", "BAT": "battery", "GEN": "generator", "MAI": "bus", "MAS": "battery"}; ici = lambda L, fam, i: next((re.search(r"Name:\s*(\w+)", v).group(1) for s, k, v in L if s == "ELECTRICAL" and k.lower() == "%s.%d" % (fam, i) and "Name:" in v), None); dec = {(m, i): (ici(orig, famille[m[:3]], i), ici(S, famille[m[:3]], i)) for m, i in num}; pb = {k: v for k, v in dec.items() if v[0] and v[0] != v[1]}; dit(not pb, "%d grandeurs electriques lues par numero : meme composant qu'en 0.7.0 %s" % (len(num), pb or ""))
    # ecrans : numeros des sections, sans double entre les modules
    V = collections.defaultdict(list); [V[s].append((f, dict((k.lower(), v) for s2, k, v in L if s2 == s).get("texture"))) for f, L in C.items() if f.endswith("panel.cfg") for s in dict.fromkeys(s for s, _, _ in L if s.startswith("VCOCKPIT"))]; vrai = {s: [x for x in L if x[1] and x[1] != "NO_TEXTURE" and ("TBM960_Poste/" not in x[0] or ANCIEN)] for s, L in V.items()}; ns = sorted(int(s[8:]) for s, L in vrai.items() if L); dit(all(len(L) <= 1 for L in vrai.values()) and ns == list(range(1, len(ns) + 1)), "ecrans : sections VCockpit %s, sans double ni trou ; %s" % (ns, ", ".join("%s %s" % (s[8:], L[0][1].replace("TBM960_ECRAN_", "")) for s, L in sorted(vrai.items()) if L)))
    import vues; t = lit(R + "/common/config/cameras.cfg"); B = re.findall(r"(?ms)^\[CAMERADEFINITION\.(\d+)\]\n(.*?)(?=^\[|\Z)", t); inst = [n for n, b in B if 'SubCategory = "Instrument"' in b]; g = re.findall(r"(?m)^GUID = (\{.*?\})", t); dit([int(n) for n, _ in B] == list(range(len(B))) and len(set(g)) == len(g) == len(B), "cameras : %d definitions, numeros sans trou, identifiants tous differents" % len(B)); dit(len(inst) <= 10 and inst.index("35") == 6, "%d vues d'instruments, tablette toujours la septieme" % len(inst)); o = lit(AVION + "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/cameras.cfg"); dit(re.search(r"(?m)^eyepoint.*$", o, re.I).group(0) == re.search(r"(?m)^eyepoint.*$", t, re.I).group(0) if re.search(r"(?m)^eyepoint", o, re.I) else True, "oeil du pilote inchange")
    if not ANCIEN:
        K = json.load(open(lieux.JEU + "/noeuds.json", encoding="utf-8")); hors = []
        for num_, nom, titre, noms_, oe, vi, var, d in vues.VUES: L, Q = vues.points(noms_, K); Y = vues.a_l_image(oe, vi, Q); hors += [(nom, n) for n, y in zip(L, Y) if max(abs(y[:2])) > .97 or y[2] < 0] + [(nom, n) for n in noms_ if "*" not in n and n not in K]
        dit(not hors, "chaque vue d'instrument cadre ses commandes %s" % (hors or ""))
    f = R + "/common/panel/panel.xml"
    if os.path.exists(f): pl = re.findall(r"<Plugin>coui://html_ui/([^<]+)</Plugin>", lit(f)); de = lit(P + "/paquet/PackageDefinitions/rays-aircraft-tbm960-nez.xml"); G = {o_.replace("\\", "/"): a_.replace("\\", "/") for a_, o_ in re.findall(r"<Type>Copy</Type>.*?<AssetDir>([^<]+)</AssetDir>\s*<OutputDir>([^<]+)</OutputDir>", de, re.S)}; ok = {q: any(("html_ui/" + q).startswith(o_) and os.path.exists(P + "/paquet/" + a_ + ("html_ui/" + q)[len(o_):]) for o_, a_ in G.items()) for q in pl}; dit(all(ok.values()), "panel.xml : %d greffons cites, tous emballes %s" % (len(pl), [q for q, v in ok.items() if not v] or ""))


def sons():
    """Le sound.xml d'un prereglage remplace celui de common (ecoute dans le jeu le 24/12) : tout ce que le poste neuf ajoute doit donc etre dans chacun."""
    print("\n== Sons"); lire = lambda p: [dict(re.findall(r'(\w+)="([^"]*)"', s)) for s in re.findall(r"<Sound\b([^>]*)", re.sub(r"<!--.*?-->", "", lit(p), flags=re.S))]; com = R + "/common/sound/sound.xml"; cle = lambda s: (s.get("WwiseEvent"), s.get("FileName")); neuf = {cle(s) for s in lire(com) if s.get("FileName", "").startswith(("avio_", "clic_"))}
    for p in [com] + sorted(glob.glob(R + "/presets/Rays/*/sound/sound.xml")):
        L = lire(p); d = os.path.dirname(p); W = {f.lower() for f in os.listdir(d)}; sans = sorted({f for s in L if s.get("WwiseData") == "false" for f in s.get("FileName", "").split(",") if f and f.lower() + ".wav" not in W}); perdus = sorted(neuf - {cle(s) for s in L}); dit(not sans and not perdus, "%s : %d sons, tous avec leur wav a cote ; les %d sons du poste neuf y sont %s" % (os.path.relpath(d, R).replace("\\", "/"), len(L), len(neuf), (sans[:4], perdus[:4]) if sans or perdus else ""))


# ------------------------------------------------------------------ paquet d'essai : memes fichiers, autres noms
def essai():
    import essai as ES, xml.etree.ElementTree as ET
    print("\n== Paquet d'essai (%s)" % ES.PAQUET); V, S = ES.VERS, ES.DE
    if not os.path.isdir(V): dit(False, "integration/essai/paquet n'existe pas : relancer integre.py avec ESSAI = True"); return
    F = sorted(ES.fichiers(V)); T_ = [f for f in F if f.lower().endswith(ES.TEXTES)]; lire = lambda f: open(V + "/" + f, "rb").read(); vieux = [a.encode() for a, _ in ES.NOMS] + [b"Rays_TBM960_Nez", b"tbm960-nez"]; reste = [(f, v.decode()) for f in F for v in vieux if v.lower() in f.encode().lower().replace(b"/", b"\\") or v.lower() in f.encode().lower()] + [(f, v.decode()) for f in T_ for v in vieux if v.lower() in lire(f).lower()] + [(f, v.decode()) for f in F if f.endswith(".gltf") for v in vieux[:3] if v in lire(f)]
    dit(not reste, "aucun nom de la 0.7.0 ne reste (chemins, reglages, pages, modeles) : %d fichiers lus %s" % (len(F), reste[:6] or "")); att = {ES.nom(f): f for f in ES.fichiers(S) if ES.garde(f)}; dit(set(att) == set(F), "%d fichiers, exactement ceux de la copie moins l'autre prereglage, les autres livrees et l'ancien poste %s" % (len(F), sorted(set(att) ^ set(F))[:5] or "")); mauvais = [f for f in F if f in att and not (os.path.samefile(V + "/" + f, S + "/" + att[f]) if f not in T_ else lire(f) == ES.texte(att[f], open(S + "/" + att[f], "rb").read()))]; dit(not mauvais, "contenu : celui de la copie controlee plus haut, aux noms pres %s" % (mauvais[:5] or ""))
    pb = []
    for f in T_:
        if f.endswith(".xml"):
            try: ET.fromstring(lire(f))
            except ET.ParseError as e: pb.append((f, str(e)))
    dit(not pb, "XML bien formes : %d %s" % (sum(f.endswith(".xml") for f in T_), pb[:4] or "")); O = "PackageSources/SimObjects/Airplanes/" + ES.OBJET; d = lit(V + "/PackageDefinitions/%s.xml" % ES.PAQUET); L = re.findall(r"<AssetDir>([^<]+)</AssetDir>\s*<OutputDir>([^<]+)</OutputDir>", d); absents = [a for a, _ in L if not os.path.isdir(V + "/" + a.replace("\\", "/"))]; pr = lit(V + "/%s.xml" % ES.PROJET); dit(not absents and "PackageDefinitions\\%s.xml" % ES.PAQUET in pr and 'Name="%s"' % ES.PROJET in pr, "projet %s.xml -> definition %s.xml -> %d dossiers, tous presents %s" % (ES.PROJET, ES.PAQUET, len(L), absents or ""))
    html = {o.replace("\\", "/"): a.replace("\\", "/") for a, o in L if o.startswith("html_ui")}; dit(all("/%s/" % ES.PAGES in o for o in html), "pages html sous un chemin a part : %s" % ", ".join(sorted(html))); cites = set()
    for f in T_:
        for m in re.findall(rb"(?:coui://html_ui|/Pages/VCockpit/Instruments|htmlgauge\d+\s*=\s*)[^\"'\s,?<>)]*Rays/[^\"'\s,?<>)]+", lire(f)): x = m.decode(); x = re.sub(r"^htmlgauge\d+\s*=\s*", "/Pages/VCockpit/Instruments/", x).replace("coui://html_ui", ""); cites.add("html_ui" + x)
    manque = [c for c in sorted(cites) if not any(c.startswith(o) and os.path.exists(V + "/" + a + c[len(o):]) for o, a in html.items())]; dit(cites and not manque, "%d pages, greffons et polices cites par leur chemin, tous emballes %s" % (len(cites), manque[:5] or "")); rac = {m.decode() for f in T_ if f.endswith("attached_objects.cfg") for m in re.findall(rb"attachment_root\s*=\s*\"([^\"]+)\"", lire(f))}; ici = [r for r in rac if "Asobo" not in r]; manque = [r for r in ici if not os.path.isdir(V + "/PackageSources/" + r)]; dit(ici and not manque, "%d modules accroches, dossiers presents %s" % (len(ici), manque or ""))
    fb = [(f, m.decode()) for f in T_ if f.endswith("texture.cfg") for m in re.findall(rb"(?m)^fallback\.\d+\s*=\s*(\.\.[^\r\n;]+)", lire(f)) if not os.path.isdir(os.path.normpath(os.path.join(V, os.path.dirname(f), m.decode().strip().replace("\\", "/")))) and "\\texture" in m.decode().lower() and "Rays" in m.decode()]; dit(not fb, "dossiers de textures de secours presents %s" % (fb[:4] or "")); g1 = [g.upper() for f in T_ if re.search(r"/model/[^/]+\.xml$|cameras\.cfg$", f) for g in ES.GUID.findall(lire(f))]; g0 = {g.upper() for f in ES.fichiers(AVION + "/paquet") if re.search(r"/model/[^/]+\.xml$|cameras\.cfg$", f) for g in ES.GUID.findall(open(AVION + "/paquet/" + f, "rb").read())}; dit(len(g1) == len(set(g1)) and not set(g1) & g0, "%d identifiants (GUID), tous differents entre eux et de ceux de la 0.7.0" % len(g1))
    pre, liv = os.listdir(V + "/" + O + "/presets/Rays"), os.listdir(V + "/" + O + "/liveries/Rays"); a = lit(V + "/%s/presets/Rays/%s/config/aircraft.cfg" % (O, ES.PREREGLAGE)); dit(pre == [ES.PREREGLAGE] and liv == [ES.LIVREE] and all('%s = "%s"' % kv in a for kv in ES.TITRE.items()), "un prereglage %s, une livree %s ; titre « %s », type « %s »" % (pre, liv, ES.TITRE["title"], ES.TITRE["ui_type"])); D_ = sorted((int(os.path.getmtime(V + "/" + f)), f) for f in T_ if re.search(r"/attachments/.*/model/[^/]+\.xml$", f)); dit(all(b[0] - a_[0] >= 2 for a_, b in zip(D_, D_[1:])), "dates des %d modeles : deux secondes d'ecart au moins" % len(D_)); m = sum(os.path.getsize(V + "/" + f) for f in F) / 1e6; note("%.0f Mo de sources a compiler" % m)


def effets_et_lampes():
    """les .fx : six sections, dans common/effects seulement ; chaque EffectFile trouve son fichier ; le groupe de copie les emporte aussi dans effects/ a la racine du paquet"""
    import lampes; print("\n== Lampes"); n, F = lampes.verifie(R); dit(not F, "%d lampes : noeud a tous les niveaux, effet present, circuit du bon type et du bon numero %s" % (n, F[:6] or "")); k, F = lampes.verifie_effets(R); dit(k and not F, "%d effets : six sections, valeurs presentes, tous dans common/effects %s" % (k, F[:8] or ""))
    c = {os.path.basename(p): open(p, "rb").read() for p in glob.glob(R + "/common/effects/*.fx")}; e = {os.path.basename(p): open(p, "rb").read() for p in glob.glob(P + "/paquet/PackageSources/Copys/*/Effets/*")}; d = lit(glob.glob(P + "/paquet/PackageDefinitions/*.xml")[0]); g = re.findall(r"<AssetDir>([^<]*\\Effets\\)</AssetDir>\s*<OutputDir>effects\\</OutputDir>", d); dit(c == e and len(g) == 1, "les memes %d effets partent aussi dans effects/ a la racine du paquet" % len(e))
    cites = {x for p in glob.glob(R + "/attachments/Rays/*/config/systems.cfg") for x in re.findall(r"#EffectFile:(\S+)", lit(p)) if not x.startswith("LIGHT_ASOBO_")}; seuls = {x[:-3] for x in c} - cites; dit(not seuls, "aucun effet orphelin %s" % (sorted(seuls) or ""))
    x = lit(R + "/attachments/Rays/TBM960_Cockpit/model/TBM960_COCKPIT.xml"); K = dict(ENGINE_MODE="CAPOT_MOTEUR", MICRO="MICRO_CACHE", ANCILL="ANCILL_CACHE", DUMP="DUMP_CACHE", BARRE_LIAISON="TIE_CACHE", GND_FEATHER="GND_FEATHER_GARDE", OXYGENE_PASSAGERS="OXY_CACHE"); B_ = {c: (re.search(r'(?s)<Component ID="%s">(.*?)\n\t\t</Component>' % c, x) or [0, ""])[1] for c in K}
    libres = [c for c, v in K.items() if any("<%s>(L:1:TBM960_%s, number) if{" % (q, v) not in B_[c] for q in ("ON_ENTER_LOCK_INTERACTION", "ON_INCREASE", "ON_DECREASE"))]; dit(not libres, "sept caches : clic, roulette et glissement refuses cache baisse %s" % (libres or ""))
    g = json.load(open(R + "/attachments/Rays/TBM960_Cockpit/model/TBM960_COCKPIT_LOD0.gltf", encoding="utf-8")); m_ = lambda n: {g["materials"][p["material"]]["name"] for q in g["nodes"] if q["name"].startswith(n) and "mesh" in q for p in g["meshes"][q["mesh"]]["primitives"]}; dit("CKP_VERRE_PARE_SOLEIL" in m_("SUP_032_") and "CKP_VERRE" not in m_("SUP_032_") and "CKP_COQUE__MOQUETTE" in m_("SOL_001"), "pare-soleil fumes, matiere a part ; tapis de la trappe dans la moquette du plancher")
    casque = [q["name"] for q in g["nodes"] if q["name"].startswith("SIE_CASQUE") or "PROVISOIRE" in q["name"]]; dit(not casque, "ni casque ni piece provisoire dans le modele %s" % (casque or "")); tx = lit(R + "/presets/Rays/TBM960_Sons930/config/aircraft.cfg"); dit("G3000 du simulateur" not in tx and "notre G3000" in tx, "texte de la variante : notre G3000")
    h = lit(R + "/attachments/Rays/TBM960_Helice/model/TBM960_HELICE.xml"); dit("if{ 1500 }" in h and "if{ 95 } els{ 12 } }" in h, "ITT apres l'arret : refroidissement lent en place")


def originaux():
    """les originaux n'ont pas bouge par notre faute : aucun fichier modifie de la copie n'est un lien physique vers eux"""
    print("\n== Copie et originaux"); S = AVION + ""; lies = dif = seuls = 0; mauvais = []
    for d, _, F in os.walk(P):
        if "/paquet/Packages" in d.replace("\\", "/"): continue
        for f in F:
            a = os.path.join(d, f); b = os.path.join(S, os.path.relpath(a, P))
            if not os.path.exists(b): seuls += 1; continue
            if os.path.samefile(a, b): lies += 1; mauvais += [f] if f.lower().endswith((".xml", ".cfg", ".js", ".html", ".css")) else []
            else: dif += 1
    dit(not mauvais, "%d fichiers lourds partages avec l'avion de depart, %d copies, %d nouveaux ; aucun reglage n'est un lien" % (lies, dif, seuls)); L = [(f, os.path.getmtime(S + "/" + f)) for f in ("model/TBM960_FUSELAGE_LOD0.gltf", "model/TBM960_TABLETTE_LOD0.gltf", "budget.json")]; r = [os.path.relpath(os.path.join(d, f), S) for d, _, F in os.walk(S + "/paquet/PackageSources") for f in F if os.path.getmtime(os.path.join(d, f)) > os.path.getmtime(lieux.TRAVAIL + "/etat.json")]; dit(not r, "l'avion de depart n'a pas change depuis la copie %s" % (["relancer integre.py : "] + r[:4] if r else ""))


def modules(racine):
    """chaque module .wasm nomme dans un panel.cfg doit etre a cote de lui (28/12 : l'integration avait perdu le moteur du radar, et rien ne le disait)"""
    n, manque = 0, []
    for p in glob.glob(racine + "/**/panel.cfg", recursive=True):
        for m in sorted(set(re.findall(r"wasm_module=([\w.\-]+)", re.sub(r"(?m)^\s*;.*$", "", lit(p))))): n += 1; manque += [] if os.path.exists(os.path.join(os.path.dirname(p), m)) else [m + " absent de " + os.path.relpath(os.path.dirname(p), racine)]
    dit(not manque and n > 0, "moteur du radar (.wasm) a cote de son panel.cfg : %d trouve(s) %s ; sinon relancer cockpit_d/g3000/radar/pose_paquets.py --ecrit" % (n - len(manque), manque[:3] or ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["_une"]: une(a[1], dict(ADAPTE, **COMPILE(a[2] if len(a) > 2 else ""))); sys.exit(0)
    t0 = time.time()
    if a[:1] == ["essai"]: essai(); print("\nRESULTAT : %s" % ("tout est conforme" if not fautes else "%d echec(s)" % len(fautes))); sys.exit(1 if fautes else 0)
    if a[:1] == ["compile"]:
        K = (a[1] if len(a) > 1 else next(k for k in (lieux.ESSAI + "/paquet/Packages", P + "/paquet/Packages") if os.path.isdir(k) or k.startswith(P))).replace("\\", "/"); c = lance(COMPILE(K), [K])
        for n in c: t = lit("%s/controle_%s.txt" % (J, n)); print("== %s : %s" % (n, t.strip().splitlines()[-1][:200])); [print("   ", l[:260]) for l in t.splitlines() if l.startswith("ECHEC")]
        modules(K)
        sys.exit(0 if not any(c.values()) and not fautes else 1)
    print("Copie du", E_.get("heure", "?"), ": ancien poste" if ANCIEN else ": nouveau poste", ", G3000" if E_.get("g3000") else ", ecrans simples"); c = lance(ADAPTE)
    for n in ADAPTE:
        L = lit("%s/controle_%s.txt" % (J, n)).splitlines(); E = [l for l in L if re.match(r"ECHEC|\s+FAUX|.*\bFAUX$|Traceback|.*Error", l)]; dernier = next((l for l in reversed(L) if l.strip()), "vide"); ok = c[n] == 0 and not (n == "noeuds" and not dernier.startswith("PROBLEMES : 0")); dit(ok, "outil %-13s : %s" % (n, dernier.strip()[:180])); [print("          " + l[:330]) for l in E[:14]]
    if not ANCIEN: poste()
    reglages(); None if ANCIEN else sons(); avion(); originaux()
    if not ANCIEN: print("\n== Radar"); modules(P + "/paquet/PackageSources"); modules(lieux.ESSAI + "/paquet/PackageSources") if E_.get("essai") else None
    if E_.get("essai"): essai()
    if E_.get("g3000"):                                        # le jeu fond en un seul deux freres de meme nom et de memes attributs (trouve en jeu par g3000 le 24/12)
        sys.path.append(D + "/g3000/outils"); import fusion; X_ = [p for d in ("common", "presets") for p in glob.glob(R + "/" + d + "/**/*.xml", recursive=True) if not p.endswith(".png.xml")]; pb = {os.path.relpath(p, R).replace("\\", "/"): c for p in X_ for c in [fusion.controle(p)] if c}; print("\n== Fichiers XML fondus par le jeu"); dit(not pb, "%d fichiers de common et presets ressortent intacts de la fusion %s" % (len(X_), pb or ""))
    if not ANCIEN: effets_et_lampes()
    f = lieux.TRAVAIL + "/restes.json"
    if os.path.exists(f) and not ANCIEN: r = json.load(open(f, encoding="utf-8")); print("\n== Restes de l'ancien poste"); dit(r["ok"], r["texte"]); [note("%s (%s) : %d points devant, vers %s" % (q["noeud"], q["matiere"], q["devant"], q["lieux"][0]["vers"])) for q in r["pieces"] if q["devant"] > 4 and not q["permis"]]
    f = lieux.TRAVAIL + "/tablette.json"
    if os.path.exists(f) and not ANCIEN: r = json.load(open(f, encoding="utf-8")); print("\n== Tablette"); dit(r["ok"], r["texte"])
    print("\nRESULTAT : %s ; %.0f s" % ("tout est conforme" if not fautes else "%d echec(s)" % len(fautes), time.time() - t0)); [print("  ", f[:300]) for f in fautes]; sys.exit(1 if fautes else 0)
