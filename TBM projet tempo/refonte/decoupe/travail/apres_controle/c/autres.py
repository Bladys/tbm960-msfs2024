from com import *
import re, glob, os
names = set()
for m in ("EMPENNAGE", "PORTES", "CABINE", "FUSELAGE"):
    for k in (0,3,4):
        g = lod(m, k, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize())
        names |= set(g.names()) | {a["name"] for a in g.d.get("animations", [])}
        names |= {x["name"] for x in g.d.get("materials", [])}
P2 = J + "/paquet"
hits = {}
for f in glob.glob(P2 + "/**/*", recursive=True):
    if not os.path.isfile(f) or os.path.splitext(f)[1].lower() not in (".cfg", ".xml", ".js", ".html", ".fx"): continue
    if f.endswith(".png.xml"): continue
    rel = f[len(P2)+1:].replace("\\", "/")
    if re.search(r"attachments/Rays/TBM960_(Fuselage|Empennage|Portes|Cabine)/(model|config|panel)/", rel): continue
    t = open(f, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S); t = "\n".join(l for l in t.splitlines() if not l.strip().startswith(";"))
    h = sorted(n for n in names if len(n) > 5 and re.search(r"(?<![A-Za-z0-9_:])" + re.escape(n) + r"(?![A-Za-z0-9_])", t))
    if h: hits[rel.split("Rays_TBM960_Nez/")[-1]] = h
for k, v in hits.items(): print(k, v[:30])
