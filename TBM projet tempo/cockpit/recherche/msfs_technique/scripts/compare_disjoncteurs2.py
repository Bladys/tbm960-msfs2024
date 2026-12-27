import json, re, collections
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/brouillon/"
c = json.load(open(F + "faits_commandes.json", encoding="utf-8"))["elements"]
s = json.load(open(F + "faits_systemes.json", encoding="utf-8"))["disjoncteurs"]
a = json.load(open(B + "attribution.json", encoding="utf-8"))
norm = lambda t: re.sub(r"[^A-Z0-9]", "", t.upper())
da = {norm(x["gravure"]): x for x in a["disjoncteurs"]}
ns = {norm(x["disjoncteur"]): x for x in s}
for k, x in ns.items():
    if k not in da:
        e = [y for y in c if norm(y["gravure"]) == k]
        print(x["barre"], x["disjoncteur"], "|", [(y["code"], y["genre"], y["a_animer"], y.get("planche"), y.get("option"), y.get("note", "")[:120] if isinstance(y.get("note"), str) else "") for y in e])
d = [y for y in c if y["code"].startswith("DIS") or y["genre"].startswith("disj")]
print(collections.Counter((y["genre"], y["a_animer"]) for y in d))
print(collections.Counter(norm(y["gravure"]) for y in d).most_common(12))
print([ (y["code"], y["gravure"], y["genre"]) for y in c if y["genre"]=="disjoncteur" and not y["a_animer"]])
