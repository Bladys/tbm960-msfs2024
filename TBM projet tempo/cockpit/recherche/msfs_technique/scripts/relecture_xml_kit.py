# -*- coding: utf-8 -*-
"""Balises mal fermees dans le kit, en tolerant les # dans les noms de balises (ecriture propre au simulateur)."""
import re, glob, xml.parsers.expat
KIT = "C:/MSFS 2024 SDK/ModelBehaviorDefs/"
for d in ("Asobo_EX1", "WorkingTitle/GlassCockpit/G3000v2"):
    n = 0
    for f in sorted(glob.glob(KIT + d + "/**/*.xml", recursive=True)):
        t = open(f, encoding="utf-8-sig", errors="replace").read()
        t = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
        t = re.sub(r"<(/?)([^<>\s/!?][^<>\s/]*)", lambda m: "<" + m.group(1) + re.sub(r"[^A-Za-z0-9_]", "_h_", m.group(2)).join(["n", ""]), t)
        t = re.sub(r"&(?!(?:lt|gt|amp|quot|apos);)", "&amp;", t)
        t = re.sub(r"^\s*<\?xml[^>]*\?>", "", t)
        try:
            p = xml.parsers.expat.ParserCreate(); p.Parse(t.encode("utf-8"), True); n += 1
        except xml.parsers.expat.ExpatError as e:
            L = t.split("\n")
            print(f.replace("\\", "/")[len(KIT):], "|", e, "|", L[e.lineno - 1].strip()[:200])
    print(d, ": fichiers sains", n)
