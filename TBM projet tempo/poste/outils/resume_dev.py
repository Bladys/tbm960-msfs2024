# -*- coding: utf-8 -*-
"""resume court d'un composant developpe : animation, valeur, ordres, clics. python resume_dev.py fichier.xml [ID ...]"""
import re, sys, developpe as D
k, d, out = D.charge(sys.argv[1]); ids = sys.argv[2:]
def tous(e, nom): return [x for x in e.enf if x.nom == nom] + [y for x in e.enf for y in tous(x, nom)]
def un(t): return re.sub(r"\s+", " ", t.strip())
for c in [x for x in tous(out, "Component") if x.att.get("ID") in ids or not ids]:
    print("=" * 8, c.att.get("ID"))
    for a in tous(c, "Animation"): print(" ANIM", a.att.get("Name"), "|", [un(x.txt)[:700] for x in tous(a, "Code")], "lag", [x.txt for x in tous(a, "Lag")])
    for s in tous(c, "SoundEvent"): print(" SON", s.att.get("WwiseEvent"))
    for p in tous(c, "Preset"):
        print(" PRESET", p.att.get("ID"), "| titre", [un(x.txt) for x in tous(c, "TTTitle")][:1], "| desc", [un(x.txt) for x in tous(p, "TTDescription")][:1], "| valeur", [un(x.txt)[:500] for x in tous(p, "TTValue")][:1])
        for v in [x for x in p.enf if x.nom == "Value"]: print("  VALEUR", [un(x.txt)[:500] for x in v.enf if x.nom in ("Code", "Init")], [(x.nom, x.att.get("ID"), x.att.get("Scope")) for x in tous(v, "Variable") + tous(v, "Simvar")])
        for n in ("Set", "Inc", "Dec"):
            for v in [x for x in p.enf if x.nom == n]: print("  " + n, [un(x.txt)[:1500] for x in v.enf if x.nom == "Code"], [b.att.get("Alias") or b.att.get("EventID") for b in tous(v, "Binding")])
    for m in tous(c, "IMDefault") + tous(c, "IMDrag"):
        if un(m.txt): print("  CLIC", m.nom, un(m.txt)[:1200])
    for u in tous(c, "Update"): print(" BOUCLE", u.att, un(u.txt)[:1500])
    for u in tous(c, "Visibility") + tous(c, "EmissiveFactor"): print(" ", u.nom, [un(x.txt) for x in tous(u, "Code")])
    print(" souris", [un(x.txt) for m in tous(c, "MouseRect") for x in tous(m, "IMDefault") + tous(m, "IMDrag") if "Single" in x.txt or "Drag+" in x.txt][:2], "noeud", [x.att.get("Node") for x in tous(c, "Component")][:3])
