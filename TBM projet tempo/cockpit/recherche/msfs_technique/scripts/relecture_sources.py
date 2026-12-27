# -*- coding: utf-8 -*-
"""Cles de sources citees mais non definies ; evenements H: et K: et variables L: du JSON contre le kit et la documentation gardee."""
import re, json, glob, os
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/"
md = open(B + "faits/faits_msfs_technique.md", encoding="utf-8").read()
d = json.load(open(B + "faits/faits_msfs_technique.json", encoding="utf-8"))
corps, sources = md.split("\n## 9.", 1)
cles = set(re.findall(r"\[(?:D|G):([a-zA-Z0-9.\-]+)\]", corps))
defs = set(m.strip().strip("`") for m in re.findall(r"^\| ([^|]+) \|", sources, flags=re.M))
print("cles citees", len(cles), "| non definies en section 9 :", sorted(k for k in cles if k not in defs))
print("definies mais jamais citees :", sorted(k for k in defs if k not in cles and len(k) < 25)[:40])
wt = ""
for f in glob.glob("C:/MSFS 2024 SDK/ModelBehaviorDefs/WorkingTitle/GlassCockpit/G3000v2/**/*.xml", recursive=True):
    wt += open(f, encoding="utf-8-sig", errors="replace").read()
doc = ""
for r in (B + "recherche/msfs_technique/doc", B + "recherche/msfs_technique/avionique", B + "recherche/msfs_technique/forum", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs"):
    for f in glob.glob(r + "/**/*.txt", recursive=True) + glob.glob(r + "/**/*.md", recursive=True):
        if "pim" in os.path.basename(f): continue
        doc += open(f, encoding="utf-8", errors="replace").read() + "\n"
print("texte de reference :", len(doc) // 1000, "k ; kit WT", len(wt) // 1000, "k")
ex1 = ""
for f in glob.glob("C:/MSFS 2024 SDK/ModelBehaviorDefs/Asobo_EX1/**/*.xml", recursive=True): ex1 += open(f, encoding="utf-8-sig", errors="replace").read()
ev = set()
for c in d["commandes"]:
    ev |= set(re.findall(r"K:(?:\d:)?([A-Z0-9_]+)", json.dumps(c, ensure_ascii=False)))
ev |= set(re.findall(r"K:(?:\d:)?([A-Z0-9_]{4,})", md))
print("\nevenements K: cites", len(ev))
for e in sorted(ev):
    if e + " " not in doc and e + "\n" not in doc and e not in doc: print("   absent de la doc gardee :", e, "| dans le kit :", e in ex1 or e in wt)
sv = set()
for w in ["LINE BREAKER PULLED", "GEAR HANDLE POSITION", "BRAKE PARKING POSITION", "PRESSURIZATION DUMP SWITCH", "ALTERNATE STATIC SOURCE OPEN", "TURBINE IGNITION SWITCH", "ELT ACTIVATED", "PROP DEICE SWITCH", "WINDSHIELD DEICE SWITCH", "STRUCTURAL DEICE SWITCH", "ENG ANTI ICE", "BLEED AIR ENGINE", "FLAPS HANDLE INDEX", "YOKE X POSITION WITH AP", "RUDDER PEDAL POSITION", "INTERACTIVE POINT GOAL", "INTERACTIVE POINT OPEN", "CIRCUIT ON", "GENERAL ENG THROTTLE LEVER POSITION", "ELEVATOR TRIM POSITION", "AILERON TRIM", "RUDDER TRIM", "FUELSYSTEM PUMP SWITCH", "LIGHT POTENTIOMETER", "CIRCUIT GENERAL PANEL ON"]:
    print("  variable", w, "| doc", w in doc, "| kit", w in ex1)
h = set(re.findall(r"H:([A-Za-z0-9_]+)", md + json.dumps(d, ensure_ascii=False)))
print("\nevenements H: cites", len(h))
for e in sorted(h):
    print("  ", e, "| doc", e in doc, "| kit WT", e in wt)
