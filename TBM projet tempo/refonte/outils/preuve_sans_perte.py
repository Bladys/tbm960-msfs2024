# -*- coding: utf-8 -*-
"""Rien ne s'est perdu entre un modele en service et le meme modele refait ? Complete compare_modeles.py (qui suit les mouvements) par ce que lui ne regarde pas : le fichier .xml, composant par composant, les matieres et leurs reglages.
    python preuve_sans_perte.py <dossier model de reference> <dossier model neuf> MODELE... [strict=1] [admis=NOM,NOM...]
ECHEC : identifiant change, composant perdu ou different, noeud, animation ou extension de noeud perdu (niveaux 0 a 2 ; au loin, une petite piece fondue dans sa voisine est seulement A VOIR), niveau de detail en moins, seuils pas decroissants ou dernier seuil non nul.
A VOIR : matiere ou image en moins, reglage de matiere different, triangles en hausse de plus de 10 % (faces cachees revenues ?). Avec strict=1 (meme geometrie exportee de nouveau), ces lignes sont aussi des ECHECS.
admis : noms de noeuds, d'animations, de composants ou de matieres retires expres ; ils sont affiches et ne comptent pas. Code 1 s'il y a un echec."""
import json, os, re, sys
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); REF, NEUF, NOMS = A[0], A[1], A[2:]; STRICT = O.get("strict") == "1"; ADMIS = {x for x in O.get("admis", "").split(",") if x}; ECH = VOIR = 0
assert NOMS, "donner au moins un modele"


def echec(t):
    global ECH
    ECH += 1; print("ECHEC  " + t)


def voir(t):
    global VOIR
    if STRICT: return echec(t)
    VOIR += 1; print("A VOIR " + t)


def court(L): L = sorted(L); return ", ".join(L[:12]) + (" ... (%d en tout)" % len(L) if len(L) > 12 else "")


def perdus(quoi, a, b, f):
    p = set(a) - set(b)
    if p & ADMIS: print("admis  %s retires expres : %s" % (quoi, court(p & ADMIS)))
    if p - ADMIS: f("%s perdus : %s" % (quoi, court(p - ADMIS)))


def lis_xml(p):
    t = open(p, encoding="utf-8").read(); u = re.sub(r"(?s)<!--.*?-->", "", t); net = lambda x: re.sub(r"\s+", " ", x).strip(); k = u.find("<CompileBehaviors"); c = {}
    for i, m in enumerate(re.finditer(r'(?ms)^\t\t<Component ID="(\w+)"[^>]*?(?:/>|>.*?^\t\t</Component>)', u[k:] if k >= 0 else "")): assert m.group(1) not in c, "composant en double"; c[m.group(1)] = net(m.group(0))
    return re.search(r'guid="([^"]+)"', t).group(1), [(float(a), b) for a, b in re.findall(r'<LOD\s+minSize="([\d.]+)"\s+ModelFile="([^"]+)"', u)], c, sorted(re.findall(r'<Include\b[^>]*"([^"]+)"', u))


def lis_gltf(p):
    j = json.load(open(p, encoding="utf-8")); g = lambda n: re.sub(r"\.\d{3}$", "", n); T = j.get("textures", []); I = [os.path.basename(i["uri"]) for i in j.get("images", [])]
    def image(x): t = T[x["index"]]; s = t.get("source", next((e["source"] for e in t.get("extensions", {}).values() if "source" in e), None)); return I[s]
    def net(x):
        if isinstance(x, dict): return {k: (image(x) if k == "index" and "index" in x and isinstance(x[k], int) and x[k] < len(T) else net(v)) for k, v in sorted(x.items()) if k != "texCoord"}
        if isinstance(x, list): return [net(v) for v in x]
        return round(x, 4) if isinstance(x, float) else x
    M = {}
    for m in j.get("materials", []): M.setdefault(g(m["name"]), net({k: v for k, v in m.items() if k != "name"}))
    ext = {(n.get("name"), k) for n in j["nodes"] for k in n.get("extensions", {}) if k != "ASOBO_unique_id"}; tri = sum(j["accessors"][p["indices"]]["count"] // 3 for m in j.get("meshes", []) for p in m["primitives"])
    return dict(noeuds={n.get("name") for n in j["nodes"]}, anims={a["name"] for a in j.get("animations", [])}, mats=M, images=set(I), ext={"%s/%s" % x for x in ext}, tri=tri)


for nom in NOMS:
    print("== " + nom); (ga, la, ca, ia), (gb, lb, cb, ib) = (lis_xml(os.path.join(d, nom + ".xml")) for d in (REF, NEUF))
    if ga != gb: echec("identifiant change : %s -> %s" % (ga, gb))
    if ia != ib: echec("fichiers inclus differents : %s -> %s" % (ia, ib))
    perdus("composants", ca, cb, echec); d = [n for n in ca if n in cb and ca[n] != cb[n]]
    if set(d) - ADMIS: echec("composants differents : " + court(set(d) - ADMIS))
    if set(cb) - set(ca): print("       composants nouveaux : " + court(set(cb) - set(ca)))
    if len(lb) < len(la): echec("%d niveaux -> %d" % (len(la), len(lb)))
    s = [x for x, _ in lb]
    if len(s) > 1 and (s[-1] != 0 or any(x <= y for x, y in zip(s, s[1:]))): echec("seuils : %s" % s)
    if la != lb: print("       seuils : %s -> %s" % (" ".join("%g" % x for x, _ in la), " ".join("%g" % x for x in s)))
    for q_, ((_, fa), (_, fb)) in enumerate(zip(la, lb)):
        a, b = lis_gltf(os.path.join(REF, fa)), lis_gltf(os.path.join(NEUF, fb)); print("       %s : %d -> %d triangles, %d -> %d noeuds, %d -> %d matieres" % (fb, a["tri"], b["tri"], len(a["noeuds"]), len(b["noeuds"]), len(a["mats"]), len(b["mats"])))
        for k, q, f in (("noeuds", "noeuds", echec if q_ < 3 else voir), ("anims", "animations", echec if q_ < 3 else voir), ("ext", "extensions de noeud", echec if q_ < 3 else voir), ("mats", "matieres", voir), ("images", "images", voir)): perdus(q, a[k], b[k], f)
        for m in sorted(set(a["mats"]) & set(b["mats"]) - ADMIS):
            x, y = a["mats"][m], b["mats"][m]
            if x != y: voir("matiere %s : %s" % (m, "; ".join("%s %s -> %s" % (k, json.dumps(x.get(k))[:110], json.dumps(y.get(k))[:110]) for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k))[:420]))
        if b["tri"] > a["tri"] * 1.1: voir("triangles en hausse : %d -> %d" % (a["tri"], b["tri"]))
print("PREUVE : %d echec(s), %d a voir" % (ECH, VOIR)); sys.exit(1 if ECH else 0)
