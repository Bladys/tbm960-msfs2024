# -*- coding: utf-8 -*-
"""Arbre exact des noeuds de porte et cible de chaque animation (LOD0)."""
import json
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/model/TBM960_%s_LOD0.gltf"
for m, R in (("FUSELAGE", ("PORTE_CABINE", "ESCALIER", "RAMPE", "RAMPE_BARRE", "PORTE_PILOTE", "MP_HAUT", "PORTE_SOUTE", "GPU_TRAPPE", "PRISE_DE_PARC")), ("COCKPIT", ("POR_013", "GAU_034")), ("TABLETTE", ("TAB_PORTE",))):
    j = json.load(open(B % m, encoding="utf-8")); N = j["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; ix = {n["name"]: i for i, n in enumerate(N)}
    tri = lambda n: sum(j["accessors"][p["indices"]]["count"] // 3 for p in j["meshes"][n["mesh"]]["primitives"]) if "mesh" in n else 0
    def va(i, d): print("  " * d + "%s%s%s" % (N[i]["name"], "  %d t" % tri(N[i]) if "mesh" in N[i] else "", "  [os]" if any(i in s["joints"] for s in j.get("skins", [])) else "")); [va(c, d + 1) for c in N[i].get("children", [])]
    print("=====", m)
    for r in R:
        if r in ix: print("(parent : %s)" % (N[par[ix[r]]]["name"] if ix[r] in par else "aucun")); va(ix[r], 1)
        else: print("ABSENT", r)
    print("-- animations"); vus = set()
    for a in j.get("animations", []):
        c = sorted({N[c["target"]["node"]]["name"] for c in a["channels"]}); t = max(j["accessors"][s["input"]]["max"][0] for s in a["samplers"])
        if any(w in " ".join([a["name"]] + c) for w in ("PORTE", "POR_", "TRAPPE", "GPU", "SOUTE", "GAU_034", "RAMPE", "ESC", "TAB_")): print("  %-24s %.2f s : %s" % (a["name"], t, ", ".join(c)))
