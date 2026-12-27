# compare ce que le generateur de comportements ecrirait aujourd'hui aux .xml en service (lecture seule)
import json, os, re, sys, glob
TP = "H:/TBM 980/TBM 960/TBM projet tempo"; RF = TP + "/refonte"
def comps(t):
    u = re.sub(r"(?s)<!--.*?-->", "", t)
    k = u.find("<CompileBehaviors")
    u = u[k:] if k >= 0 else ""
    d = {}
    for m in re.finditer(r'(?s)<Component ID="(\w+)"[^>]*?(?:/>|>.*?</Component>)', u):
        d[m.group(1)] = re.sub(r"\s+", " ", m.group(0)).strip()
    inc = sorted(re.findall(r'<Include\b[^>]*"([^"]+)"', u))
    return d, inc, u
def cmp(nom, gen, service):
    a, ia, _ = comps(open(service, encoding="utf-8").read())
    b, ib, _ = comps("<CompileBehaviors>" + gen + "</CompileBehaviors>") if "<CompileBehaviors" not in gen else comps(gen)
    perdus = sorted(set(a) - set(b)); neufs = sorted(set(b) - set(a)); diff = sorted(n for n in set(a) & set(b) if a[n] != b[n])
    print("%-22s service %3d, genere %3d ; PERDUS %s ; differents %s ; nouveaux %s" % (nom, len(a), len(b), perdus, diff, neufs))
    return perdus, diff
qui = sys.argv[1]; P = RF + "/avion/projet/model/"
def ids(m):
    N, A = set(), set()
    for g in glob.glob(P + m + "_LOD0.gltf"):
        j = json.load(open(g, encoding="utf-8")); N |= {n.get("name") for n in j["nodes"]}; A |= {a["name"] for a in j.get("animations", [])}
    return N, A
if qui == "fus":
    sys.path.insert(0, RF + "/avion/src/fuselage"); import comportements as C, comportements_fus as CF
    mods = ["TBM960_FUSELAGE", "TBM960_EMPENNAGE", "TBM960_PORTES", "TBM960_CABINE"]
    N, A = set(), set()
    for m in mods:
        n, a = ids(m); N |= n; A |= a
    T = CF.textes(N, A)
    for m in mods:
        cmp(m, T[m], P + m + ".xml")
elif qui == "av":
    sys.path.insert(0, RF + "/avion/src"); import comportements as C
    for m in C.MODELES:
        if os.path.exists(P + m + ".xml"):
            cmp(m, C.TETE + C.MODELES[m] + C.PIED, P + m + ".xml")
