# -*- coding: utf-8 -*-
"""essai.py : tire de integration/projet un paquet d'essai a son propre nom (integration/essai/paquet), qui vit a cote de la 0.7.0 dans le jeu. Un seul prereglage, une seule livree, sans l'ancien poste.
Les reglages sont recopies avec les noms changes ; les gros fichiers sont des liens physiques : ne jamais les ouvrir en ecriture."""
import os, re, sys, uuid
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, ICI); import lieux; DE = lieux.DST + "/paquet"; VERS = lieux.ESSAI + "/paquet"
PAQUET, OBJET, PROJET, PAGES = "rays-aircraft-tbm960-cockpit", "Rays_TBM960_Cockpit", "TBM960_COCKPIT", "TBM960C"
NOMS = [("rays-aircraft-tbm960-nez", PAQUET), ("Rays_TBM960_Nez", OBJET), ("TBM960_NEZ", PROJET), ("TBM960_Nez", "TBM960_Cockpit"), ("Rays/TBM960/", "Rays/%s/" % PAGES), ("Rays\\TBM960\\", "Rays\\%s\\" % PAGES), ("tbm960_compilation", "tbm960_cockpit_compilation")]
PREREGLAGE, LIVREE, SANS = "TBM960_Sons930", "Raystudio_N530VX", ("attachments/Rays/TBM960_Poste/",)      # l'ancien poste n'est accroche nulle part : inutile dans l'essai
TITRE = {"title": "Rays TBM 960 Cockpit Sons 930", "ui_type": "TBM 960 Cockpit", "ui_variation": "Essai du poste détaillé, sons du 930", "short_description": "TBM 960, essai du poste détaillé et du G3000"}
TEXTES = (".xml", ".cfg", ".css", ".js", ".html", ".ps1", ".json", ".txt", ".flt"); GUID = re.compile(rb"\{[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}\}"); ESPACE = uuid.UUID("6d1f7c1e-2c0b-4d0e-8f63-960c0c960c0c")


def nom(r):
    for a, b in NOMS: r = r.replace(a, b)
    return r


def garde(r):
    """vrai si ce fichier du paquet va dans l'essai"""
    m = re.search(r"/presets/Rays/([^/]+)/", r)
    if m: return m.group(1) == PREREGLAGE
    m = re.search(r"/liveries/Rays/([^/]+)/", r)
    if m: return m.group(1) == LIVREE
    return not any(s in r for s in SANS)


def guid(m):
    g = m.group(0).decode(); n = "{%s}" % uuid.uuid5(ESPACE, g.upper()); return (n.upper() if g == g.upper() else n).encode()


def texte(r, x):
    """contenu d'un reglage, noms changes ; r : chemin d'origine, x : octets"""
    for a, b in NOMS: x = x.replace(a.encode(), b.encode())
    if re.search(r"/model/[^/]+\.xml$", r) or r.endswith("/config/cameras.cfg"): x = GUID.sub(guid, x)
    if re.search(r"/presets/.*/config/aircraft\.cfg$", r):
        for k, v in TITRE.items(): x, n = re.subn(rb"(?m)^(%s\s*=\s*)\"[^\"\r\n]*\"" % k.encode(), lambda m: m.group(1) + b'"' + v.encode() + b'"', x); assert n == 1, k
    if r.startswith("PackageDefinitions/") and r.endswith(".xml"): x, n = re.subn(rb"<Title>[^<]*</Title>", "<Title>TBM 960 Cockpit (essai)</Title>".encode(), x); assert n == 1
    return x


def fichiers(d):
    for q, _, F in os.walk(d):
        s = os.path.relpath(q, d).replace("\\", "/"); s = "" if s == "." else s + "/"
        if (s + "/").startswith(("Packages/", "_PackageInt/", "PackagesMetadata/")): continue
        for f in F:
            if not f.endswith(".neuf"): yield s + f


def fais(dit):
    voulus = set(); n = l = 0
    for r in list(fichiers(DE)):
        if not garde(r): continue
        a = DE + "/" + r; r2 = nom(r); b = VERS + "/" + r2; voulus.add(r2.lower()); os.makedirs(os.path.dirname(b), exist_ok=True); s = os.stat(a)
        if r.lower().endswith(TEXTES):
            x = texte(r, open(a, "rb").read()); n += 1
            if not (os.path.exists(b) and os.stat(b).st_nlink == 1 and open(b, "rb").read() == x): open(b + ".neuf", "wb").write(x); os.replace(b + ".neuf", b)
            if int(os.path.getmtime(b)) != int(s.st_mtime): os.utime(b, (s.st_mtime, s.st_mtime))      # date gardee : l'identifiant de chaque animation en depend
        else:
            l += 1
            if os.path.exists(b):
                if os.path.samefile(a, b): continue
                os.remove(b)
            os.link(a, b)
    k = 0
    for r in list(fichiers(VERS)):
        if r.lower() not in voulus: os.remove(VERS + "/" + r); k += 1
    for d, _, _ in os.walk(VERS, topdown=False):
        if not os.path.relpath(d, VERS).startswith("Packages") and not os.listdir(d): os.rmdir(d)
    dit("paquet d'essai %s : %d reglages aux nouveaux noms, %d gros fichiers partages ; prereglage %s, livree %s%s" % (PAQUET, n, l, PREREGLAGE, LIVREE, " ; %d vieux fichiers retires" % k if k else ""))


if __name__ == "__main__": fais(print)
