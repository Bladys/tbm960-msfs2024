from com import *
import re
def comps(f):
    t = open(f, encoding="utf-8").read(); t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    out = []
    for m in re.finditer(r'<Component ID="([^"]+)"', t):
        i = m.start(); depth = 0
        for mm in re.finditer(r'<Component\b|</Component>', t[i:]):
            depth += 1 if mm.group().startswith("<C") else -1
            if depth == 0: out.append((m.group(1), re.sub(r"\s+", " ", t[i:i+mm.end()]))); break
    return out
new = [c for m in MODS for c in comps(PK + "/attachments/Rays/TBM960_%s/model/TBM960_%s.xml" % (m.capitalize(), m)) if c[0] != "CONFIG"]
for lab, f in [("reference_model", REF + "/TBM960_FUSELAGE.xml"), ("stable paquet", W + "/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Fuselage/model/TBM960_FUSELAGE.xml")]:
    old = dict(c for c in comps(f) if c[0] != "CONFIG"); nd = dict(new)
    print(lab, "anciens", len(old), "nouveaux", len(new), "uniques", len(nd))
    print("  absents:", sorted(set(old) - set(nd)), " en plus:", sorted(set(nd) - set(old)), " differents:", [k for k in old if k in nd and old[k] != nd[k]])
