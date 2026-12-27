# -*- coding: utf-8 -*-
"""Controle independant : positions connues de chaque reglage du kit (POS_<NOM>_CODE / _CHECK), en suivant les appels,
comparees aux jeux de positions du JSON."""
import re, glob, json, sys
KIT = "C:/MSFS 2024 SDK/ModelBehaviorDefs/Asobo_EX1/"
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_msfs_technique.json"
src = sys.argv[1] if len(sys.argv) > 1 else B
corps = {}
for f in glob.glob(KIT + "**/*.xml", recursive=True):
    t = open(f, encoding="utf-8-sig", errors="replace").read()
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    for m in re.finditer(r"<ParametersFn Name=\"([^\"]+)\">(.*?)\n\t</ParametersFn>", t, flags=re.S):
        corps.setdefault(m.group(1), (f.replace("\\", "/")[len(KIT):], m.group(2)))
def pos(nom, vu=None):
    vu = vu or set()
    if nom in vu or nom not in corps: return set(), set()
    vu.add(nom)
    c = corps[nom][1]
    code = set(re.findall(r"<POS_([A-Z0-9_]+?)_CODE\b", c)); chk = set(re.findall(r"<POS_([A-Z0-9_]+?)_CHECK\b", c))
    for n in re.findall(r"UseParametersFn Name=\"([^\"#]+)\"", c):
        a, b = pos(n, vu); code |= a; chk |= b
    return code, chk
if __name__ == "__main__":
    d = json.load(open(src, encoding="utf-8"))
    jeu = {}
    for j in d["jeux_de_positions"]:
        for c in j["commandes"]: jeu.setdefault(c, []).append((j["nom"], j["positions"]))
    regl = {}
    for c in d["commandes"]:
        r = c.get("reglage_du_kit") or ""
        for n in re.findall(r"ASOBO_[A-Za-z0-9_]+", r): regl.setdefault(n, []).append(c["code"])
    print("reglages du kit cites par les commandes :", len(regl))
    for n in sorted(regl):
        code, chk = pos(n)
        ouvert = "IE_GET_STATE" in corps[n][1] if n in corps else None
        ev = "ON_EVENT" in corps[n][1] if n in corps else None
        print("\n", n, "|", corps.get(n, ("ABSENT",))[0].split("/")[-1])
        print("    CODE", sorted(code), " CHECK", sorted(chk), "| IE_GET_STATE" if ouvert else "", "| ON_EVENT" if ev else "")
        for k in regl[n]:
            g = [c["gabarit"] for c in d["commandes"] if c["code"] == k][0]
            js = jeu.get(k)
            verdict = ""
            if js and code:
                for nom, p in js:
                    inc = [x for x in p if x not in code]
                    verdict += " INCONNUES DU KIT : %s" % inc if inc else " ok"
            elif code and not js: verdict = " PAS DE JEU DE POSITIONS"
            print("    ", k, g, js, verdict)
