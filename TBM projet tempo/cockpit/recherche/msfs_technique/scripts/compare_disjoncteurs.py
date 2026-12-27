# Compare la liste des disjoncteurs de faits_commandes.json et celle de faits_systemes.json.
import json, re
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/brouillon/"
c = json.load(open(F + "faits_commandes.json", encoding="utf-8"))["elements"]
s = json.load(open(F + "faits_systemes.json", encoding="utf-8"))["disjoncteurs"]
a = json.load(open(B + "attribution.json", encoding="utf-8"))
norm = lambda t: re.sub(r"[^A-Z0-9]", "", t.upper())
dc = [(e["code"], e["gravure"], e.get("nombre"), e.get("planche"), e.get("option")) for e in c if e["genre"].startswith("disjoncteur") or e["code"].startswith("DIS")]
print("faits_commandes :", len(dc), "somme des nombres", sum((x[2] or 1) if isinstance(x[2], int) else 1 for x in dc))
print("faits_systemes  :", len(s))
nc = {norm(x[1]): x for x in dc}
ns = {norm(x["disjoncteur"]): x for x in s}
print("\nseulement dans faits_commandes :")
for k in nc:
    if k not in ns: print("  ", nc[k])
print("\nseulement dans faits_systemes :")
for k in ns:
    if k not in nc: print("  ", ns[k]["barre"], "|", ns[k]["disjoncteur"], "|", ns[k]["protege"], "|", ns[k]["option"])
print("\nbarre différente :")
da = {norm(x["gravure"]): x for x in a["disjoncteurs"]}
for k in da:
    if k in ns and norm(da[k]["barre"]) != norm(ns[k]["barre"]): print("  ", da[k]["code"], da[k]["gravure"], da[k]["barre"], "/", ns[k]["barre"])
print("clés attribution", list(a.keys()), len(a["commandes"]), len(a["disjoncteurs"]))
