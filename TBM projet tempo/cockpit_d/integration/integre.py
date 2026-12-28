# -*- coding: utf-8 -*-
"""integre.py : fait dans integration/projet une copie de l'avion 0.7.0 et y pose le poste detaille et le G3000. Relancable a volonte : tout repart des originaux.

"H:/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 integre.py [ancien] [sans_g3000] [garde_cabine] [retire_cabine] [sans_essai] [allege]
  ancien         l'avion 0.7.0 tel quel (ANCIEN_POSTE = True)
  sans_g3000     nouveau poste, nos trois ecrans actuels (G3000 = False)
  garde_cabine   laisse les pieces de la cabine simple ; retire_cabine : les retire meme sans la coque
  allege         textures exterieures les moins visibles a 2048 (ALLEGE = True)
  sans_essai     ne refait pas le paquet d'essai (ESSAI = False) : integration/projet garde les noms de la vraie livraison
Rien n'est ecrit hors de integration/. Les gros fichiers inchanges sont des liens physiques vers les originaux : dans integration/projet, ne jamais ouvrir un fichier en ecriture, et ne jamais lancer paquet.py sans "verifier"."""
import filecmp, glob, json, os, re, shutil, sys, time

ESSAI = True               # True : fait aussi integration/essai/paquet, la meme copie sous ses propres noms (rays-aircraft-tbm960-cockpit), pour vivre a cote de la 0.7.0 ; False : seulement les noms d'origine
ANCIEN_POSTE = False       # True : retour au poste simple, rien d'autre ne change
G3000 = True               # False : nos trois ecrans actuels sur les nouvelles vitres
ECLAIRAGE = True           # False : sans les lampes du poste livrees par comportements (les feux de cabine restent ceux de la 0.7.0)
PORTE_PILOTE = "fuselage"  # porte pilote et son cadre : ceux de l'avion, entiers ; "poste" : ancien essai avec la garniture POR_013 de la coque (0.7.0 seulement)
PRISES = True              # False : sans les zones de clic a part (comportements/prises.json)
SONS_DES_COMMANDES = True  # False : sans les bruits de boutons livres par comportements (sound.xml et wav dans la piece du poste)
CABINE = "auto"            # auto : la cabine simple perd ses pieces de poste des que la coque est livree ; "garde" ; "retire"
ALLEGE = False             # True : textures exterieures les moins visibles ramenees a 2048 dans la copie (liste et mesures : outils/allege.py, LISEZMOI)
VERSION = None             # par exemple "0.8.0" ; None : la version du paquet d'origine
TAILLE_MAX = {"COMP": 2048}      # cartes du poste ramenees a cette taille au plus dans la copie (memoire) ; les originaux 4K ne bougent pas

ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, ICI + "/outils"); import lieux; from lieux import D, T, DST, JEU, TRAVAIL; SRC = lieux.AVION
OBJET = "paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez"; COPYS = "paquet/PackageSources/Copys/rays-aircraft-tbm960-nez"; DEF = "paquet/PackageDefinitions/rays-aircraft-tbm960-nez.xml"; MOD = OBJET + "/attachments/Rays/TBM960_Cockpit"; NOM = "TBM960_COCKPIT"
GUID = "{a6b9ad0e-7f0c-4f43-9a57-3d1b7f2f960d}"; PREREGLAGES = ("TBM960_Nez", "TBM960_Sons930"); LOURDS = (".bin", ".png", ".wav", ".pck", ".jpg", ".ttf", ".gltf")
sys.dont_write_bytecode = True; voulus = set(); FAIT = []; ALERTES = []


def dit(t): print(t, flush=True); FAIT.append(t)
def alerte(t): print("ATTENTION :", t, flush=True); ALERTES.append(t)


# ------------------------------------------------------------------ fichiers : jamais d'ecriture dans un lien physique
def pose(r): voulus.add(os.path.normcase(os.path.normpath(DST + "/" + r))); p = DST + "/" + r; os.makedirs(os.path.dirname(p), exist_ok=True); return p


def lie(a, r):
    b = pose(r)
    if os.path.exists(b):
        if os.path.samefile(a, b): return
        os.remove(b)
    os.link(a, b)


def copie(a, r):
    b = pose(r)
    if os.path.exists(b) and not os.path.samefile(a, b) and os.path.getsize(a) == os.path.getsize(b) and abs(os.path.getmtime(a) - os.path.getmtime(b)) < 1 and filecmp.cmp(a, b, False): return
    shutil.copy2(a, b + ".neuf"); os.replace(b + ".neuf", b)


def ecrit(r, x, date=None):
    """Ecrit un fichier de la copie. Inchange : garde sa date, pour que la compilation reste rapide."""
    b = pose(r); x = x.encode("utf-8") if isinstance(x, str) else x
    if os.path.exists(b) and open(b, "rb").read() == x and date is None and os.stat(b).st_nlink == 1: return b
    open(b + ".neuf", "wb").write(x); os.replace(b + ".neuf", b)
    if date: os.utime(b, (date, date))
    return b


lit = lambda r: open(DST + "/" + r, encoding="utf-8").read()


def miroir():
    """L'avion 0.7.0, tel qu'il est maintenant : modeles, textures, reglages, sources du paquet. Les .blend et les vieux paquets restent chez eux."""
    L = []
    for d in ["model", "model_jeu", "texture", "integration"] + sorted(x for x in os.listdir(SRC) if x.startswith("texture.")) + ["paquet/PackageDefinitions", "paquet/PackageSources"]:
        for q, _, F in os.walk(SRC + "/" + d): L += [os.path.relpath(os.path.join(q, f), SRC).replace("\\", "/") for f in F if not f.endswith((".neuf", ".blend", ".blend1"))]
    L += ["budget.json", "paquet/TBM960_NEZ.xml", "paquet/compiler.ps1"]; avant = {r: (os.stat(SRC + "/" + r).st_size, os.stat(SRC + "/" + r).st_mtime) for r in L}
    for r in L: (lie if r.lower().endswith(LOURDS) else copie)(SRC + "/" + r, r)
    bouge = [r for r in L if not os.path.exists(SRC + "/" + r) or (os.stat(SRC + "/" + r).st_size, os.stat(SRC + "/" + r).st_mtime) != avant[r]]
    if bouge: alerte("l'avion 0.7.0 a change pendant la copie, relancer : %s" % bouge[:5])
    recent = max(avant.items(), key=lambda e: e[1][1]); dit("copie de l'avion " + ("refonte (fuselage en %d modeles)" % len(lieux.MODELES) if lieux.COUPE else "0.7.0") + " : %d fichiers ; le plus recent : %s (%s)" % (len(L), recent[0], time.strftime("%d/%m %H:%M", time.localtime(recent[1][1])))); return L


# ------------------------------------------------------------------ cfg
def sections(t):
    """Texte cfg -> [(nom ou "", bloc)], dans l'ordre ; les blocs mis bout a bout redonnent le texte."""
    L = [["", ""]]
    for l in t.splitlines(True):
        m = re.match(r"\s*\[([^\]]+)\]", l)
        if m: L.append([m.group(1).strip(), ""])
        L[-1][1] += l
    return L


def remplace_sections(t, extrait, noms):
    E = {n.upper(): b for n, b in sections(extrait) if n}; S = sections(t); fait = []
    for s in S:
        if s[0].upper() in noms: s[1] = E[s[0].upper()].rstrip() + "\n\n"; fait.append(s[0].upper())
    assert sorted(fait) == sorted(noms), (fait, noms); return "".join(b for _, b in S)


def cles(bloc): return {l.split(";")[0].split("=", 1)[0].strip().lower(): l.split(";")[0].split("=", 1)[1].strip() for l in bloc.splitlines() if "=" in l.split(";")[0]}


def remplace(t, a, b, n=1): assert t.count(a) == n, "attendu %d fois, trouve %d : %s" % (n, t.count(a), a[:90]); return t.replace(a, b)


# ------------------------------------------------------------------ module du poste
def fiche(nom, qualite=False):
    """Reglage d'une texture pour le compilateur : celui du socle (grains.py), qui distingue les images de grain TBM960_DETAIL_* des cartes ordinaires."""
    import sys
    s = os.path.join(os.path.dirname(ICI), "socle")
    if s not in sys.path: sys.path.append(s)
    import grains; return grains.fiche(nom)


def textures():
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; n = o = 0
    cites = {os.path.basename(i["uri"]) for f in glob.glob(JEU + "/model/*.gltf") for i in json.load(open(f, encoding="utf-8")).get("images", [])}
    for f in sorted(cites):
        a = JEU + "/texture/" + f
        if not os.path.exists(a): alerte("texture citee mais absente : " + f); continue
        s = f.rsplit("_", 1)[-1][:4]; im = Image.open(a); c = max(im.size); v = 8192 if f.startswith("TBM960_DETAIL_") else TAILLE_MAX.get(f[:-4], TAILLE_MAX.get(s, 8192))
        if c > v:
            r = ICI + "/travail/reduites/" + f; os.makedirs(os.path.dirname(r), exist_ok=True)
            if not os.path.exists(r) or os.path.getmtime(r) < os.path.getmtime(a) or Image.open(r).size[0] != v: im.convert("RGB").resize((v, v), Image.BOX).save(r + ".neuf", "PNG", compress_level=6); os.replace(r + ".neuf", r)
            a = r; c = v
        copie(a, "texture/" + f); lie(DST + "/texture/" + f, MOD + "/texture/" + f); ecrit("texture/" + f + ".xml", fiche(f)); ecrit(MOD + "/texture/" + f + ".xml", fiche(f)); n += 1; o += c * c * 4 / 3 * (.5 if s in ("ALBD", "EMIS") and "GRAVURES" not in f else 1)
    dit("textures du poste : %d images, environ %.0f Mo en memoire" % (n, o / 1e6)); return n


def noeuds_ecrans(N):
    """matiere d'ecran -> noeud de la vitre"""
    R = {}
    for n, x in N.items():
        for m in x["matieres"]:
            if m.startswith("TBM960_ECRAN"): R.setdefault(m, []).append(n)
    return R


def accorde(J):
    """Noms de positions livres autrement que ne les attend la zone comportements : pedales (reculee, avancee) et chapeaux de compensateur (Y L, Y R). 0 % = palonnier a gauche, comme dans l'ancien poste. Sans effet des que les deux zones s'accordent."""
    for a, g, d in (("PAL_001", "avancée", "reculée"), ("PAL_006", "avancée", "reculée"), ("PAL_003", "reculée", "avancée"), ("PAL_008", "reculée", "avancée"), ("VOL_002_ROTATION2", "Y L", "Y R"), ("VOL_013_ROTATION2", "Y L", "Y R")):
        p = J.anims.get(a, {}).get("pour_cent", {})
        if g in p and d in p: p.setdefault("GAUCHE", p[g]); p.setdefault("DROITE", p[d])


def comportements(N):
    """XML du poste : celui de la zone comportements s'il est livre, sinon une version de secours sans clic, tiree de l'ancien poste (automatismes, alarmes, vibrations, luminosite des ecrans)."""
    niveaux = open(JEU + "/%s_NIVEAUX.xml" % NOM, encoding="utf-8").read(); lods = re.search(r"\t<LODS>.*?</LODS>\n", niveaux, re.S).group(0); la = {os.path.basename(f) for f in glob.glob(JEU + "/model/*.gltf")}; lods = "".join(l for l in lods.splitlines(True) if "ModelFile" not in l or re.search(r'ModelFile="([^"]+)"', l).group(1) in la)
    try:                                                       # la zone comportements ecrit son XML pour cet export precis : aucun noeud absent n'y est cite
        sys.path.insert(0, D + "/comportements"); import genere; J = genere.Jeu(JEU); J.noeuds.update({k: v for k, v in N.items() if k not in J.noeuds}); accorde(J); g = genere.Genere(J, False); t = g.tout_ecrire(); assert t.count("<Component ") > 100 and "</ModelInfo>" in t, "texte trop court"
        if g.fautes:                                           # une animation absente ferait une erreur dans le jeu : le composant fautif est laisse de cote, il reviendra avec la livraison de sa zone
            mal = sorted({f.split(" :", 1)[0].strip() for f in g.fautes}); ote = []
            for c in mal:
                t, n = re.subn(r"(?ms)^\t\t<Component ID=\"%s\">.*?^\t\t</Component>\n" % re.escape(c), "", t); ote += [c] * bool(n)
            alerte("genere.py signale %d faute(s) (animations pas encore livrees) ; composants laisses de cote : %s%s" % (len(g.fautes), ", ".join(ote), "" if len(ote) == len(mal) else " ; NON RETIRES : %s" % sorted(set(mal) - set(ote))))
        t, n = re.subn(r"(?m)^[ \t]*50 \(&gt;L:1:TBM960_TEMP, number\)\n", "", t); dit("TEMP : remise a 50 au debut de chaque vol %s, sa position est gardee par [LocalVars_EX1]" % ("retiree" if n else "deja absente"))
        t = re.sub(r"[ \t]*<LODS>.*?</LODS>\n?", lambda m: lods, t, count=1, flags=re.S); cote = sorted({a[1] for a in g.absents}); json.dump(cote, open(TRAVAIL + "/laisses_de_cote.json", "w", encoding="utf-8")); return t, "ecrits par comportements/genere.py (%s) pour cet export, %d composants, %d noeuds pas encore livres laisses de cote%s" % (time.strftime("%H:%M", time.localtime(os.path.getmtime(D + "/comportements/genere.py"))), len(g.ecrits), len(cote), " : " + ", ".join(cote[:12]) if cote else ""), None
    except Exception as e: alerte("genere.py n'a pas marche (%s: %s) : fichier XML livre a la place" % (type(e).__name__, str(e)[:160]))
    livres = [p for p in (D + "/comportements/sortie/%s.xml" % NOM, D + "/comportements/%s.xml" % NOM) if os.path.exists(p)]
    if livres:
        t = open(livres[0], encoding="utf-8").read(); t = re.sub(r"[ \t]*<LODS>.*?</LODS>\n?", lambda m: lods, t, count=1, flags=re.S) if "<LODS>" in t else re.sub(r"(<ModelInfo[^>]*>\n?)", lambda m: m.group(1) + lods, t, count=1)
        if "guid=" not in t: t = t.replace("<ModelInfo", '<ModelInfo guid="%s"' % GUID, 1)
        return t, "comportements livres (%s, %s)" % (os.path.relpath(livres[0], D), time.strftime("%H:%M", time.localtime(os.path.getmtime(livres[0])))), os.path.getmtime(livres[0])
    v = open(SRC + "/model/TBM960_POSTE.xml", encoding="utf-8").read(); C = re.findall(r"((?:[ \t]*<!--(?:(?!-->).)*-->\n)*)([ \t]*<Component ID=\"([^\"]+)\">.*?\n\t\t</Component>\n)", v, re.S); garde = []
    for com, corps, i in C:
        g = re.findall(r'<UseTemplate Name="([^"]+)"', corps)
        if i == "CONFIG" or (g and set(g) == {"ASOBO_Update_Template"}): garde.append(corps)
        elif i == "POSTE_VIBRATION": garde.append(corps.replace("POSTE_VIB_", "COCKPIT_VIB_"))
    for m, L in sorted(noeuds_ecrans(N).items()):
        for n in L: garde.append("\t\t<Component ID=\"LUEUR_%s\">\n\t\t\t<UseTemplate Name=\"ASOBO_GT_Component_Emissive_Template\">\n\t\t\t\t<NODE_ID>%s</NODE_ID>\n\t\t\t\t<COMPONENT_ID>LUEUR_%s_E</COMPONENT_ID>\n\t\t\t\t<EMISSIVE_CODE>(A:ELECTRICAL BUS VOLTAGE:'BusPrincipal'_n, volts) 18 &gt;= (L:1:TBM960_LUM_ECRANS, number) *</EMISSIVE_CODE>\n\t\t\t</UseTemplate>\n\t\t</Component>\n" % (n, n, n))
    tete = "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<!-- VERSION DE SECOURS ecrite par integration/integre.py : aucune commande cliquable. Les automatismes sont ceux de l'ancien poste -->\n<ModelInfo guid=\"%s\" version=\"1.1\">\n%s" % (GUID, lods) + v[v.index("\t<CompileBehaviors"):v.index("\t\t<Component ID=")]
    alerte("pas encore de comportements livres : version de secours, %d automatismes de l'ancien poste, aucune commande cliquable" % len(garde)); return tete + "".join(garde) + "\t</CompileBehaviors>\n</ModelInfo>\n", "secours", None


def dernier_export():
    """travail/jeu_neuf, une fois fini (provisoire.json y est ecrit en dernier), prend la place de travail/jeu."""
    n = JEU + "_neuf"
    if not os.path.exists(n + "/provisoire.json"): return
    if os.path.exists(JEU): shutil.rmtree(JEU + "_avant", ignore_errors=True); os.rename(JEU, JEU + "_avant")
    os.rename(n, JEU); print("nouvel export pris", flush=True); import disparus; a, b = disparus.retient(JEU); print("par rapport aux exports precedents : %d noms nouveaux %s ; %d absents %s" % (len(a), a[:12] or "", len(b), b[:40] or ""), flush=True)


def module():
    """Pose le module TBM960_Cockpit : modeles, textures, comportements, ecrans."""
    import propre, porte, lampes, cabine, retouches; cabine.PORTE = PORTE_PILOTE; propre.tout(JEU + "/model"); retouches.tout(JEU + "/model"); L = []; suivie = []; cabine.BOUCHE = ()
    if PORTE_PILOTE == "fuselage":
        cabine.BOUCHE = porte.bouche_possible(JEU); L = porte.retire(JEU, ("POR_013", "GAU_034", "GAU_034_CADRE") if cabine.BOUCHE else ())
        if cabine.BOUCHE: porte.axe_seul(JEU); suivie = porte.suit(JEU + "/model"); dit("bouche d'air du pilote GAU_034 : posee dans la bague de l'avion (%.1f mm, %.0f degres), orientable, suit la porte ; buse figee retiree" % porte.assoit(JEU)[:2])
        else: dit("bouche d'air du pilote : celle de l'avion, figee (GAU_034 non livree, ou buse de l'avion non reconnue)")
    else: suivie = porte.suit(JEU + "/model")
    if L: dit("porte pilote : celle de l'avion ; retires du poste : " + ", ".join(L))
    eclaire = ECLAIRAGE and lampes.livre()
    if eclaire: lampes.noeuds(JEU + "/model")
    dit("pare-soleil fumes (matiere a part), tapis de la trappe SOL_001 dans la moquette du plancher")
    N = json.load(open(JEU + "/noeuds.json", encoding="utf-8")); prov = json.load(open(JEU + "/provisoire.json", encoding="utf-8")); n = 0; import prises; ou = JEU + "/model/"
    if PRISES and prises.lit(): R = prises.tout(JEU + "/model", TRAVAIL + "/prises"); ou = TRAVAIL + "/prises/"; orphelines = sorted({e["parent"] for e in prises.lit()} - set(N)); N.update(prises.noeuds(N)); dit("zones de clic a part : %s par niveau" % ", ".join(str(len(v)) for q, v in sorted(R.items()))); None if not orphelines else alerte("prises.json cite des noeuds absents de l'export : " + ", ".join(orphelines))
    for f in sorted(glob.glob(JEU + "/model/%s_LOD*.gltf" % NOM)):
        j = json.load(open(f, encoding="utf-8")); b = j["buffers"][0]["uri"]
        for x in (os.path.basename(f), b): copie(ou + x, "model/" + x); lie(DST + "/model/" + x, MOD + "/model/" + x)
        n += 1
    dit("poste detaille : %d niveaux, zones %s" % (n, ", ".join("%s (%s)" % e for e in prov["fichiers"].items()))); sans = sorted(prov["sans_cartes"])
    if sans: alerte("zones sans cartes 4K, couleurs unies provisoires : " + ", ".join(sans))
    textures(); t, dou, _ = comportements(N); dit("comportements : " + dou)
    vifs = {x["name"] for x in json.load(open(JEU + "/model/%s_LOD0.gltf" % NOM, encoding="utf-8")).get("animations", [])}; vides = sorted({x for x in re.findall(r"<ANIM_NAME>(\w+)</ANIM_NAME>", t) if x not in vifs and x in N and x + "_PRISE" in N})
    if vides: t = re.sub(r"\t*<ANIM_NAME>(%s)</ANIM_NAME>\r?\n" % "|".join(vides), "", t); dit("ANIM_NAME sans objet retire pour %s : ces pieces se cachent ou se montrent, sans mouvement (composant developpe identique)" % ", ".join(vides))
    if suivie and "POR_013" not in t: assert t.count("</CompileBehaviors>") == 1; t = t.replace("\t</CompileBehaviors>", porte.COMPOSANT + "\t</CompileBehaviors>", 1); dit("garniture de la porte pilote : composant ajoute ici, meme code et meme courbe que la porte du fuselage")
    for r in ("model/%s.xml" % NOM, MOD + "/model/%s.xml" % NOM): ecrit(r, t)
    E = noeuds_ecrans(N); p = open(D + "/g3000/config/" + ("panel.cfg" if G3000 else "panel_poste_simple.cfg"), encoding="utf-8").read(); p = p.replace("attachments\\Rays\\TBM960_Poste\\panel", "attachments\\Rays\\TBM960_Cockpit\\panel"); cites = re.findall(r"(?m)^texture\s*=\s*(\S+)", p); sans = [c for c in cites if c not in E]
    if sans: alerte("vitres citees par panel.cfg mais absentes du modele : %s (sections retirees)" % sans); p = "".join(b for s, b in sections(p) if not any(re.search(r"(?m)^texture\s*=\s*%s\s*$" % c, b) for c in sans)); p = renumerote(p)
    pl = sorted(n for n, x in N.items() if PLAQUE in x["matieres"])
    if pl: p = p.rstrip("\n") + "\n\n; ---- plaque de la planche : immatriculation choisie par le joueur dans le menu. Numero 03 : 01 et 02 sont au fuselage. Pas de parametre de livree : la plaque reste lisible avec toutes\n[VPainting03]\nsize_mm = 2048,512\ntexture = %s\nlocation = interior\npainting00 = Registration/Registration.html?font_style=bold&font_color=white, 0, 0, 2048, 512\n" % PLAQUE; dit("plaque d'immatriculation : VPainting03 sur " + ", ".join(pl))
    else: alerte("plaque d'immatriculation pas encore livree par planche_centre (matiere %s absente)" % PLAQUE)
    if eclaire: k = lampes.regles(lit, ecrit, copie, OBJET, MOD); dit("eclairage du poste : 16 lampes (rheostats et circuits du poste) ; fuselage : %d feux, ceux du poste retires, ceux de l'acces sur ACCESS ; phare d'aile droit sur son circuit" % k)
    ecrit(MOD + "/panel/panel.cfg", p); dit("ecrans : %s" % ", ".join("%s sur %s" % (m.replace("TBM960_ECRAN_", ""), "+".join(L)) for m, L in sorted(E.items()))); return N


PLAQUE = "TBM960_IMMAT_POSTE"


def renumerote(p):
    k = [0]
    def f(m): k[0] += 1; return "[VCockpit%02d]" % k[0]
    return re.sub(r"\[VCockpit\d+\]", f, p)


def attaches():
    """Le nouveau poste prend la place de l'ancien (meme numero, memes reglages) dans les deux prereglages. L'ancien module reste dans les sources."""
    for q in PREREGLAGES:
        r = "%s/presets/Rays/%s/config/attached_objects.cfg" % (OBJET, q); t = lit(r); S = sections(t); k = [i for i, (n, b) in enumerate(S) if n.startswith("SIM_ATTACHMENT") and 'alias="TBM960_POSTE"' in b]; assert len(k) == 1, "attache de l'ancien poste introuvable"
        b = remplace(remplace(remplace(S[k[0]][1], "attachments/Rays/TBM960_Poste/", "attachments/Rays/TBM960_Cockpit/"), "model/TBM960_POSTE.xml", "model/%s.xml" % NOM), 'alias="TBM960_POSTE"', 'alias="%s"' % NOM); S[k[0]][1] = b; ecrit(r, "".join(b for _, b in S))
    dit("attache %s : TBM960_Cockpit a la place de TBM960_Poste, dans les deux prereglages" % S[k[0]][0])


# ------------------------------------------------------------------ ecrans, electricite, pilote automatique, greffons
def ecrans_g3000():
    pret = D + "/g3000/greffons/pret"; F = [os.path.relpath(os.path.join(d, f), pret).replace("\\", "/") for d, _, L in os.walk(pret) for f in L if not f.endswith(".neuf")]
    for f in F: copie(pret + "/" + f, COPYS + "/G3000/" + f)
    x = open(D + "/g3000/config/panel.xml", encoding="utf-8").read(); retires = []

    def ligne(m):
        f = m.group(1).rsplit("/", 1)[-1]
        if f in F: return m.group(0)
        retires.append(f); return "    <!-- greffon %s pas encore livre -->\n" % f
    x = re.sub(r"[ \t]*<Plugin>([^<]+)</Plugin>\n", ligne, x)
    if retires: alerte("greffons pas encore livres, lignes <Plugin> retirees de panel.xml : %s (sans cela l'ecran attendrait un fichier absent)" % sorted(set(retires)))
    ecrit(OBJET + "/common/panel/panel.xml", x)
    for q in PREREGLAGES: ecrit("%s/presets/Rays/%s/panel/panel.xml" % (OBJET, q), "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<!-- vide : les reglages du G3000 viennent de common/panel/panel.xml -->\n<PlaneHTMLConfig AutoMerge=\"1\"/>\n")
    if F: d = lit(DEF); g = re.search(r"\t\t<AssetGroup Name=\"TBM960_Tablette\">.*?</AssetGroup>\n", d, re.S).group(0); ecrit(DEF, d.replace(g, g + g.replace("TBM960_Tablette", "TBM960_G3000").replace("\\Tablette\\", "\\G3000\\"), 1))
    dit("G3000 : panel.xml dans common/panel, %d fichiers de greffons" % len(F))
    n = len(re.findall(r"(?m)^\[VCockpit\d+\]", lit(MOD + "/panel/panel.cfg"))) + 1; r = OBJET + "/attachments/Rays/TBM960_Tablette/panel/panel.cfg"; t = lit(r); ecrit(r, remplace(t, "[VCockpit04]", "[VCockpit%02d]" % n).replace("; tablette\n", "; tablette : numero %02d, juste apres les ecrans du poste\n" % n, 1)); dit("tablette : section VCockpit%02d au lieu de 04, pour ne pas doubler le numero de l'ecran tactile gauche" % n)


def sons_g3000():
    """Alertes et voix du G3000 : posees par le script de la zone g3000 (blocs entre reperes dans sound.xml, wav a cote)."""
    p = D + "/g3000/outils/pose_sons.py"
    if not os.path.exists(p) or not glob.glob(D + "/g3000/sons/avio_*.wav"): alerte("sons du G3000 pas livres : le G3000 est muet"); return
    import contextlib, importlib.util, io
    s = importlib.util.spec_from_file_location("pose_sons", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); W = [os.path.basename(f) for f in glob.glob(D + "/g3000/sons/avio_*.wav")]; k = 0
    for r in [OBJET + "/common/sound"] + ["%s/presets/Rays/%s/sound" % (OBJET, q) for q in PREREGLAGES]:
        if not os.path.exists(DST + "/" + r + "/sound.xml"): continue
        assert os.stat(DST + "/" + r + "/sound.xml").st_nlink == 1, r
        for w in W: x = pose(r + "/" + w); os.path.exists(x) and os.remove(x)
        with contextlib.redirect_stdout(io.StringIO()): m.pose(DST + "/" + r)
        k += 1
    dit("sons du G3000 : %d wav et leurs regles dans %d dossiers sound (voix de synthese de Windows, provisoires : a remplacer avant toute publication)" % (len(W), k))


def sons_commandes():
    """Bruits des boutons, <AnimationSounds>, a deux endroits : dans le sound.xml de la piece dont les comportements les declenchent, paquet principal celui de common [documentation, Sounds And Modular SimObjects] ; et dans celui de chaque prereglage, qui REMPLACE celui de common (ecoute dans le jeu le 24/12 : common/sound est muet)."""
    c = D + "/comportements"; W = sorted(glob.glob(c + "/sons/*.wav"))
    if not os.path.exists(c + "/sons_de_clic.xml") or not W: return
    t = open(c + "/sons_de_clic.xml", encoding="utf-8").read(); p = re.search(r'<MainPackage Name="([^"]+)"', lit(OBJET + "/common/sound/sound.xml")).group(1); assert '<MainPackage Name="%s"' % p in t, "paquet de sons principal different de celui de common"
    manque = sorted({f for f in re.findall(r'FileName="([^"]+)"', t)} - {os.path.basename(w)[:-4] for w in W}); assert not manque, manque
    ecrit(MOD + "/sound/sound.xml", t)
    bloc = re.search(r"[ \t]*<AnimationSounds>.*?</AnimationSounds>\n", t, re.S).group(0); ou = [MOD + "/sound", OBJET + "/common/sound"] + ["%s/presets/Rays/%s/sound" % (OBJET, q) for q in PREREGLAGES if os.path.exists("%s/%s/presets/Rays/%s/sound/sound.xml" % (DST, OBJET, q))]
    for d in ou[1:]: s = lit(d + "/sound.xml"); assert "<AnimationSounds>" not in s and s.count("</SoundInfo>") == 1, d; nl = "\r\n" if "\r\n" in s else "\n"; ecrit(d + "/sound.xml", s.replace("</SoundInfo>", ("\t<!-- bruits des commandes du poste, livres par comportements -->\n" + bloc).replace("\n", nl) + "</SoundInfo>"))
    for d in ou:
        for w in W: copie(w.replace("\\", "/"), d + "/" + os.path.basename(w))
    dit("bruits des commandes : %d evenements, %d wav (jamais essayes dans le jeu)" % (t.count("<Sound "), len(W)))


def compilation_en_cours():
    """le compilateur travaille-t-il sur le paquet d'essai ?"""
    import psutil
    for p in psutil.process_iter(["name", "cmdline"]):
        c = " ".join(p.info["cmdline"] or []).lower().replace("\\", "/")
        if (p.info["name"] or "").lower().startswith("fspackagetool") or ("compiler.ps1" in c and "/essai/" in c): return True
    return False


def _memoire_poste():
    """variables MEM_* de la memoire du poste (demande du 28/12/2026), liste tenue par comportements/outils/memoire_poste.py"""
    import importlib.util
    s = importlib.util.spec_from_file_location("memoire_poste", D + "/comportements/outils/memoire_poste.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return tuple(m.GARDEES)


GARDEES = (("OXY_CONSO", 0), ("MD302_PILE", 0), ("LUM_PANNEAU", 0), ("TEMP", 50)) + _memoire_poste()     # oxygene et pile de secours depenses, rheostat PANEL, bouton TEMP : gardes d'un vol a l'autre (demande de comportements, LISEZMOI ch. 7)


def gardees(t):
    """Ajoute les variables GARDEES a la fin de [LocalVars_EX1], numeros a la suite ; sans effet si elles y sont deja. Nom sans L:1:, comme les 38 autres."""
    m = re.search(r"(?ms)^\[LocalVars_EX1\][^\n]*\n.*?(?=^\[|\Z)", t); s = m.group(0); L = list(re.finditer(r"(?m)^LocalVar(?:Default)?\.(\d+)\s*=.*$", s)); n = max(int(x.group(1)) for x in L); la = set(re.findall(r"(?m)^LocalVar\.\d+\s*=\s*(\w+)", s)); a = ""
    for v, d in GARDEES:
        if "TBM960_" + v not in la: n += 1; a += "\nLocalVar.%d = TBM960_%s\nLocalVarDefault.%d = %s" % (n, v, n, d)
    i = m.start() + L[-1].end(); return t[:i] + a + t[i:]


PILOTE = D + "/pilote_auto/autopilot_conseille.cfg"             # reglage de l'asservissement, essaye en jeu apres la copie 4 ; absent : section de g3000 telle quelle


def pilote(e):
    """[AUTOPILOT] de g3000, avec les valeurs conseillees par la zone pilote_auto (cle par cle ; une cle nouvelle s'ajoute a la fin)."""
    if not os.path.exists(PILOTE): alerte("reglage du pilote automatique pas encore livre : section [AUTOPILOT] de g3000 telle quelle"); return e, ""
    N = [(l.split(";")[0].split("=", 1)[0].strip(), l.split(";")[0].split("=", 1)[1].strip()) for s, b in sections(open(PILOTE, encoding="utf-8").read()) if s.upper() == "AUTOPILOT" for l in b.splitlines() if "=" in l.split(";")[0]]; S = sections(e); s = next(x for x in S if x[0].upper() == "AUTOPILOT"); change = []
    for k, v in N:
        m = re.search(r"(?mi)^%s[ \t]*=[ \t]*([^;\r\n]*?)[ \t]*(;[^\r\n]*)?$" % re.escape(k), s[1])
        if m is None: s[1] = s[1].rstrip() + "\n%s = %s\n\n" % (k, v); change.append("%s = %s (neuf)" % (k, v))
        elif m.group(1) != v: s[1] = s[1][:m.start(1)] + v + s[1][m.end(1):]; change.append("%s %s -> %s" % (k, m.group(1), v))
    return "".join(b for _, b in S), "pilote automatique : %d valeurs de pilote_auto (%s)" % (len(change), " ; ".join(change))


def electricite():
    r = OBJET + "/common/config/systems.cfg"; e = open(D + "/g3000/config/systems_extrait.cfg", encoding="utf-8").read(); t = lit(r); noms = ["ELECTRICAL"] + (["RADIOS", "AUTOPILOT"] if G3000 else []); e, reglage = pilote(e) if G3000 else (e, ""); n = remplace_sections(t, e, noms); reglage and dit(reglage); a, b = dict(sections(t)), dict(sections(n)); assert all(a[k] == b[k] for k in a if k.upper() not in noms); n = gardees(n); ecrit(r, n); dit("[LocalVars_EX1] : %s gardees d'un vol a l'autre" % ", ".join(v for v, _ in GARDEES)); dit("systems.cfg (common) : sections %s remplacees, les %d autres identiques au caractere pres" % (", ".join(noms), len(a) - len(noms)))
    if G3000:
        r = OBJET + "/common/config/ai.cfg"; t = lit(r); c = cles(dict(sections(open(D + "/g3000/config/ai_extrait.cfg", encoding="utf-8").read()))["STICKANDRUDDER"])
        if os.path.exists(PILOTE): c.update(cles(dict(sections(open(PILOTE, encoding="utf-8").read()))["STICKANDRUDDER"]))
        for k, orig in (("pitchPID", c["pitchpid"]), ("rollPID", c["rollpid"])): t, n = re.subn(r"(?m)^%s\s*=.*$" % k, "%s = %s" % (k, orig), t); assert n == 1, k
        ecrit(r, t); dit("ai.cfg : pitchPID %s ; rollPID %s" % (c["pitchpid"], c["rollpid"]))


def lueur_tablette():
    """La vitre de la tablette n'avait aucune regle de lumiere : 20 000 cd/m2 jour et nuit. Celle des autres ecrans, livree par la zone g3000."""
    sys.path.insert(0, D + "/g3000/outils"); import lueur_tablette as LT; n = 0
    for r in ("model/TBM960_TABLETTE.xml", "model_jeu/TBM960_TABLETTE.xml", OBJET + "/attachments/Rays/TBM960_Tablette/model/TBM960_TABLETTE.xml"):
        if os.path.exists(DST + "/" + r): t = open(DST + "/" + r, encoding="utf-8", newline="").read(); u = LT.pose(t); n += u != t; ecrit(r, u)
    dit("vitre de la tablette : meme loi de lumiere que les autres ecrans (%d fichiers)" % n)


def page_tablette():
    """Page de la tablette avec le moteur anime, l'etat du moteur et la batterie (tablette/ecran_k6, 25/12/2026) ; essai.py change ensuite le chemin pour la copie d'essai."""
    k = os.path.dirname(D) + "/tablette/ecran_k6"
    for q in ("TBM960_Tablette.html", "TBM960_Tablette.css", "TBM960_Tablette.js"):
        t = open(k + "/" + q, encoding="utf-8", newline="").read(); assert os.path.exists(DST + "/" + COPYS + "/Tablette/" + q), q; ecrit(COPYS + "/Tablette/" + q, t)
    dit("tablette : page ecran_k6, moteur anime (3 fichiers)")


def textes():
    """Ce que le joueur lit dans la fiche de l'avion."""
    for q in PREREGLAGES:
        r = "%s/presets/Rays/%s/config/aircraft.cfg" % (OBJET, q); t = lit(r)
        for a, b in ((" Pas encore de pilote automatique.", " Notre G3000, avec pilote automatique."), ("écran de vol simple", "trois écrans G3000 et deux écrans tactiles"), ("commandes de base animées dans le poste de pilotage", "poste de pilotage détaillé"), ("commandes de base pour décoller, voler et atterrir, sans pilote automatique", "poste détaillé en cours de réglage, notre G3000")): t = t.replace(a, b)
        ecrit(r, t)
    if VERSION: d = lit(DEF); ecrit(DEF, re.sub(r'<AssetPackage Version="[^"]+"', '<AssetPackage Version="%s"' % VERSION, d, count=1))


def dates():
    """Identifiants d'animation : le constructeur les tire de la date du XML, a la seconde pres. Deux secondes d'ecart au moins entre tous les modeles attaches."""
    F = sorted(glob.glob(DST + "/" + OBJET + "/attachments/Rays/*/model/*.xml"), key=lambda p: (NOM in p, os.path.getmtime(p))); vues = []
    for p in F:
        t = int(os.path.getmtime(p))
        while any(abs(t - v) < 2 for v in vues): t += 2
        vues.append(t)
        for q in (p, DST + "/model/" + os.path.basename(p), DST + "/model_jeu/" + os.path.basename(p)):
            if os.path.exists(q) and int(os.path.getmtime(q)) != t: assert os.stat(q).st_nlink == 1, q; os.utime(q, (t, t))
    dit("dates des %d fichiers de comportements : toutes a deux secondes au moins" % len(F))


def effets():
    """Effets de lumiere : completes et ranges dans common/effects (et effects/ a la racine du paquet, dossier que le jeu regarde toujours d'apres la documentation)."""
    import lampes; L = lampes.effets(lit, ecrit, lambda r: voulus.discard(os.path.normcase(os.path.normpath(DST + "/" + r))), DST, OBJET, COPYS, DEF, ECLAIRAGE and lampes.livre()); dit("effets de lumiere : %d fichiers a six sections dans common/effects et dans effects/ du paquet, retires des modules (%s)" % (len(L), ", ".join(x.replace("TBM960_", "") for x in L)))


ITT_AVANT = "(L:1:TBM960_SYS_ITT_LENT, number) l0 neg (L:1:TBM960_VENTIL_T, number) 0 &lt;= if{ 95 } els{ 12 } / exp *"
ITT_APRES = "(L:1:TBM960_SYS_ITT_LENT, number) l0 neg (L:1:TBM960_SYS_ITT_LENT, number) 60 &gt; if{ (L:1:TBM960_VENTIL_T, number) 0 &lt;= if{ 95 } els{ 12 } } els{ (L:1:TBM960_VENTIL_T, number) 0 &lt;= if{ 1500 } els{ 120 } } / exp *"


def itt():
    """ITT apres l'arret : les 60 derniers degres au-dessus de l'air s'en vont en dizaines de minutes (coeur chaud du moteur ; estimation). Au-dessus de 60, la loi d'origine. Depart moteur froid : aucun changement."""
    n = 0
    for r in ("model/TBM960_HELICE.xml", "model_jeu/TBM960_HELICE.xml", OBJET + "/attachments/Rays/TBM960_Helice/model/TBM960_HELICE.xml"):
        if os.path.exists(DST + "/" + r):
            t = open(DST + "/" + r, encoding="utf-8", newline="").read()
            if ITT_APRES in t: continue
            ecrit(r, remplace(t, ITT_AVANT, ITT_APRES)); n += 1
    dit("ITT apres l'arret : refroidissement lent sous 60 degres au-dessus de l'air (%d fichiers)" % n)


def nettoie():
    """Retire de la copie ce qui n'a plus lieu d'y etre (jamais Packages, sortie du compilateur)."""
    k = 0
    for d, _, F in os.walk(DST):
        if os.path.normcase(os.path.normpath(d)).startswith(os.path.normcase(os.path.normpath(DST + "/paquet/Packages")) + os.sep) or os.path.normcase(os.path.normpath(d)) == os.path.normcase(os.path.normpath(DST + "/paquet/Packages")): continue
        for f in F:
            p = os.path.join(d, f)
            if os.path.normcase(os.path.normpath(p)) not in voulus: os.remove(p); k += 1
    for d, S, F in os.walk(DST, topdown=False):
        if not os.listdir(d): os.rmdir(d)
    if k: dit("%d vieux fichiers retires de la copie" % k)


if __name__ == "__main__":
    t0 = time.time(); a = sys.argv[1:]; ANCIEN_POSTE |= "ancien" in a; G3000 &= "sans_g3000" not in a; ESSAI &= "sans_essai" not in a; ALLEGE |= "allege" in a; CABINE = "garde" if "garde_cabine" in a else "retire" if "retire_cabine" in a else CABINE
    inconnus = set(a) - {"ancien", "sans_g3000", "garde_cabine", "retire_cabine", "sans_essai", "allege"}
    if inconnus: raise SystemExit("option inconnue : %s" % sorted(inconnus))
    os.makedirs(DST, exist_ok=True); os.makedirs(TRAVAIL, exist_ok=True); import cabine; cabine.PORTE = PORTE_PILOTE; dernier_export(); miroir()
    if ANCIEN_POSTE: dit("ANCIEN_POSTE : la copie est l'avion 0.7.0, sans changement")
    else:
        N = module(); attaches(); electricite()
        if G3000: ecrans_g3000(); textes(); sons_g3000(); lueur_tablette(); page_tablette()
        if SONS_DES_COMMANDES: sons_commandes()
        import tablette, cabine; n = tablette.monte([DST + "/model", DST + "/" + OBJET + "/attachments/Rays/TBM960_Tablette/model"], TRAVAIL + "/tablette") if tablette.MONTE else 0; n and dit("tablette remontee de %.0f mm le long de la vitre (%d niveaux) : la baguette basse de la nouvelle garniture couvrait les ventouses ; sa vue rapprochee suit" % (tablette.MONTE * 25.4, n))
        import vues
        r = OBJET + "/common/config/cameras.cfg"; ecrit(r, vues.cameras(lit(r), N)); dit("cameras.cfg : %s" % vues.RESUME)
        zones = json.load(open(JEU + "/provisoire.json", encoding="utf-8"))["zones"]
        effets(); itt()
        if CABINE == "retire" or (CABINE == "auto" and "coque" in zones): import cabine; cabine.applique(DST, pose, dit, alerte)
        else: alerte("la coque n'est pas dans l'export : les pieces de la cabine simple restent, elles se croiseront avec le poste")
    if ALLEGE: import allege; n, g = allege.applique(DST, OBJET, copie); dit("textures exterieures allegees : %d images a 2048, %.0f Mo de moins en memoire" % (n, g))
    dates(); nettoie()
    if ESSAI and (os.path.exists(lieux.ESSAI + "/GELE") or compilation_en_cours()): alerte("compilation en cours (ou fichier essai/GELE) : le paquet d'essai reste celui d'avant ; relancer quand elle est finie")
    elif ESSAI: import essai; essai.fais(dit)
    e = dict(heure=time.strftime("%d/%m/%Y %H:%M:%S"), ancien_poste=ANCIEN_POSTE, g3000=G3000, essai=ESSAI, cabine=CABINE, porte=PORTE_PILOTE, avion=SRC, fait=FAIT, alertes=ALERTES); open(TRAVAIL + "/etat.json.neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(e, ensure_ascii=False, indent=1)); os.replace(TRAVAIL + "/etat.json.neuf", TRAVAIL + "/etat.json")
    print("INTEGRE en %.0f s : %s ; %d alerte(s)" % (time.time() - t0, DST, len(ALERTES)))
