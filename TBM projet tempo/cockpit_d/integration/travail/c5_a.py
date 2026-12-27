import os,re
def ed(f,L):
    t=open(f,encoding="utf-8").read()
    for a,b in L: assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    open(f+".neuf","w",encoding="utf-8",newline="\n").write(t); os.replace(f+".neuf",f)
ed("outils/lampes.py",[
('import glob, json, os, re\nimport numpy','import glob, json, os, re, unicodedata\nimport numpy'),
('  verifie(racine)  controle','  effets(...)      tous les .fx de l\'avion : completes a six sections, ranges dans common/effects et dans effects/ a la racine du paquet, retires des modules (rien n\'eclairait en jeu le 25/12)\n  verifie(racine)  controle'),
('    for f in sorted(glob.glob(C + "effects/*.fx")): copie(f.replace("\\\\", "/"), mod + "/effects/" + os.path.basename(f))\n',''),
('def verifie(racine):','''# Format herite des effets (documentation publique de Microsoft ESP, << Special Effects >>) : une source fixe, sans fin, qui porte une lumiere. Les trois sections de la documentation MSFS 2024 gardent NOS valeurs.
ZERO = lambda *noms: "".join("%s=0.00, 0.00\\n" % n for n in noms)
TETE = "[Library Effect]\\nLifetime=5\\nVersion=2.00\\nDisplay Name=%s\\nRadius=-1\\nPriority=0\\n\\n[Properties]\\nCockpit=1\\nVirtualCockpit=1\\nSpot=1\\nTower=1\\nMap=0\\n\\n"
SOURCE = "[Emitter.0]\\n" + ZERO("Lifetime", "Delay") + "Bounce=0.00\\nNo Interpolate=1\\nLight=1\\n" + ZERO("Rate", "X Emitter Velocity", "Y Emitter Velocity", "Z Emitter Velocity", "Drag", "X Particle Velocity", "Y Particle Velocity", "Z Particle Velocity", "X Rotation", "Y Rotation", "Z Rotation", "X Offset", "Y Offset", "Z Offset", "Pitch", "Bank", "Heading") + "\\n"
GRAIN = "[Particle.0]\\nLifetime=0.00, 0.00\\nType=19\\n%s" + ZERO("X Scale Rate", "Y Scale Rate", "Z Scale Rate", "Drag", "Color Rate", "X Offset", "Y Offset", "Z Offset") + "Rotation=0.00, 0.00\\nStatic=1\\nFace=1, 1, 1\\n\\n"
SIX = ("Library Effect", "Properties", "Emitter.0", "Particle.0", "ParticleAttributes.0", "LightAttributes.0")
VOULU = {"ParticleAttributes.0": ("Blend Mode", "Color Start", "Color End"), "LightAttributes.0": ("Type", "Size", "Range", "Intensity", "Softness", "Volumetric", "ChannelInterior", "ChannelExterior")}


def lit_effet(t): return {m.group(1): dict((k.strip(), v.strip()) for k, v in (l.split("=", 1) for l in m.group(2).splitlines() if "=" in l and not l.lstrip().startswith(";"))) for m in re.finditer(r"(?ms)^\\[([^\\]]+)\\][^\\n]*\\n(.*?)(?=^\\[|\\Z)", t)}


def complet(nom, t):
    """notre effet a trois sections -> les six sections ; nos valeurs ne changent pas ; ASCII pur, remarque a la fin"""
    S = lit_effet(t); mots = lambda d: "".join("%s=%s\\n" % (k, ", ".join(x.strip() for x in v.split(","))) for k, v in d.items()); p = dict(S["Particle.0"]); p.setdefault("Z Scale", "1.00,1.00"); note = " ".join(re.findall(r"(?m)^\\s*;\\s*(.*)$", t)); note = unicodedata.normalize("NFKD", note.replace("\\u2019", "'").replace("\\u00b2", "2")).encode("ascii", "ignore").decode()
    return TETE % nom + SOURCE + GRAIN % mots(p) + "[ParticleAttributes.0]\\n" + mots(S["ParticleAttributes.0"]) + "\\n[LightAttributes.0]\\n" + mots(S["LightAttributes.0"]) + ("\\n; " + note + "\\n" if note else "")


def effets(lit, ecrit, oublie, dst, objet, copys, definition, poste=True):
    """oublie(r) : ce fichier de la copie n'est plus voulu. Rend la liste des effets."""
    E = {}; F = sorted(glob.glob(dst + "/" + objet + "/attachments/Rays/*/effects/*.fx")) + (sorted(glob.glob(C + "effects/*.fx")) if poste else [])
    for f in F:
        n = os.path.basename(f)[:-3]; x = complet(n, open(f, encoding="utf-8").read())
        assert E.get(n, x) == x, "deux effets differents du meme nom : " + n
        E[n] = x
        if "/attachments/" in f.replace("\\\\", "/"): oublie(os.path.relpath(f, dst).replace("\\\\", "/"))
    for n, x in E.items(): ecrit(objet + "/common/effects/%s.fx" % n, x); ecrit(copys + "/Effets/%s.fx" % n, x)
    d = lit(definition); src = copys.split("paquet/", 1)[1].replace("/", "\\\\")
    if "TBM960_Effets" not in d: d = d.replace("\\t</AssetGroups>", "\\t\\t<AssetGroup Name=\\"TBM960_Effets\\">\\n\\t\\t\\t<Type>Copy</Type>\\n\\t\\t\\t<Flags>\\n\\t\\t\\t\\t<FSXCompatibility>false</FSXCompatibility>\\n\\t\\t\\t</Flags>\\n\\t\\t\\t<AssetDir>%s\\\\Effets\\\\</AssetDir>\\n\\t\\t\\t<OutputDir>effects\\\\</OutputDir>\\n\\t\\t</AssetGroup>\\n\\t</AssetGroups>" % src, 1); assert "TBM960_Effets" in d; ecrit(definition, d)
    return sorted(E)


def verifie_effets(racine):
    """racine : dossier de l'objet. Fautes : effet hors de common/effects, section ou valeur absente, texte non ASCII"""
    F = ["%s : effet hors de common/effects" % os.path.relpath(p, racine).replace("\\\\", "/") for p in glob.glob(racine + "/**/*.fx", recursive=True) if os.path.normpath(os.path.dirname(p)) != os.path.normpath(racine + "/common/effects")]; L = sorted(glob.glob(racine + "/common/effects/*.fx"))
    for p in L:
        b = open(p, "rb").read(); n = os.path.basename(p); S = lit_effet(b.decode("utf-8", "replace")); manque = [s for s in SIX if s not in S] + ["%s/%s" % (s, k) for s, K in VOULU.items() for k in K if k not in S.get(s, {})]
        if S.get("LightAttributes.0", {}).get("Type") == "spot": manque += [k for k in ("SpotInner", "SpotOuter") if k not in S["LightAttributes.0"]]
        if manque: F.append("%s : manque %s" % (n, ", ".join(manque)))
        if tuple(S) != SIX: F.append("%s : sections dans un autre ordre" % n)
        if any(c > 126 for c in b): F.append(n + " : caractere accentue")
        if S.get("ParticleAttributes.0", {}).get("Blend Mode") != "2": F.append(n + " : Blend Mode doit valoir 2")
        if S.get("LightAttributes.0", {}).get("ChannelInterior") != "1" and n.startswith("TBM960_POSTE"): F.append(n + " : n'eclaire pas l'interieur")
    return len(L), F


def verifie(racine):'''),
('not os.path.exists(d + "/effects/%s.fx" % a["EffectFile"])','not os.path.exists(racine + "/common/effects/%s.fx" % a["EffectFile"])'),
])
I="integre.py"
ed(I,[
('def nettoie():\n','''def effets():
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
'''),
('        if CABINE == "retire"','        effets(); itt()\n        if CABINE == "retire"'),
('" Écrans G3000 et pilote automatique du simulateur."','" Notre G3000, avec pilote automatique."'),
('"poste détaillé en cours de réglage, G3000 du simulateur"','"poste détaillé en cours de réglage, notre G3000"'),
])
