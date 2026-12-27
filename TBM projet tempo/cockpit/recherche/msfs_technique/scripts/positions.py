import json, collections
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/brouillon/"
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
a = json.load(open(B + "attribution.json", encoding="utf-8"))
c = {e["code"]: e for e in json.load(open(F + "faits_commandes.json", encoding="utf-8"))["elements"]}
d = collections.OrderedDict()
for x in a["commandes"]:
    g = x["gabarit"].replace("ASOBO_CT_", "").replace("_Template", "")
    if g in ("Switch", "Toggleable_Button", "Knob", "Lever", "ASOBO_Add_Cover_Helper", "Joystick"):
        d.setdefault((g, tuple(c[x["code"]].get("positions") or [])), []).append(x["code"])
for k, v in d.items(): print(k[0], "|", " / ".join(map(str, k[1])), "|", " ".join(v))
