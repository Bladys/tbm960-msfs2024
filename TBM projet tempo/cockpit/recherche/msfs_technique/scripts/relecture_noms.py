# -*- coding: utf-8 -*-
"""Controle independant : chaque nom cite dans les faits existe-t-il dans le kit installe ?"""
import re, json, sys, glob, os, collections
import xml.dom.minidom, xml.parsers.expat
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/"
KIT = "C:/MSFS 2024 SDK/ModelBehaviorDefs/"
md = open(B + "faits/faits_msfs_technique.md", encoding="utf-8").read()
js = open(B + "faits/faits_msfs_technique.json", encoding="utf-8").read()
fam = {}
defs = collections.defaultdict(set)      # nom -> ensemble (famille, genre)
mal = []
for f in glob.glob(KIT + "**/*.xml", recursive=True) + glob.glob(KIT + "**/*.loc*", recursive=True):
    f = f.replace("\\", "/")
    rel = f[len(KIT):]
    fa = rel.split("/")[0]
    t = open(f, encoding="utf-8-sig", errors="replace").read()
    s = fam.setdefault(fa, set())
    s.update(re.findall(r"[A-Za-z_@][A-Za-z0-9_]*", t))
    for g, n in re.findall(r"<(Template|ParametersFn|Macro|InputEvent|TemplateAlias)\s+(?:Name|ID)=\"([^\"]+)\"", t):
        defs[n].add((fa, g))
    for n in re.findall(r"<TemplateAlias>([^<]+)</TemplateAlias>", t):
        defs[n.strip()].add((fa, "TemplateAlias"))
    if f.endswith(".xml"):
        try:
            p = xml.parsers.expat.ParserCreate()
            p.Parse(open(f, "rb").read(), True)
        except xml.parsers.expat.ExpatError as e:
            mal.append((rel, str(e)))
print("familles :", {k: len(v) for k, v in fam.items()}, " definitions :", len(defs))
print("fichiers xml mal formes :")
for m in mal: print("   ", m)
ex1 = fam["Asobo_EX1"]
txt = md + "\n" + js
noms = sorted(set(re.findall(r"\b(?:ASOBO|WT|WTG3000|WTT)_[A-Za-z0-9_]+", txt)))
print("\nnoms ASOBO_/WT_ cites :", len(noms))
for n in noms:
    d = {x for x in defs.get(n, set())}
    d1 = [x for x in d if x[0] == "Asobo_EX1"]
    if not d1:
        lignes = [i + 1 for i, l in enumerate(md.split("\n")) if n in l][:4]
        proche = n in ex1
        autres = sorted({x[0] for x in d})
        deb = [k for k in defs if k.startswith(n)][:3] if n.endswith("_") else []
        print("   PAS EN EX1 :", n, "| mot vu en EX1 :", proche, "| autres :", autres, "| lignes md", lignes, "| prefixe de", deb)
# parametres en capitales cites entre accents graves ou comme balises
caps = collections.Counter()
for bloc in re.findall(r"`([^`\n]+)`", md) + re.findall(r"```(?:xml)?\n(.*?)```", md, flags=re.S):
    for w in re.findall(r"\b[A-Z][A-Z0-9]*(?:_[A-Za-z0-9]+)+\b", bloc):
        caps[w] += 1
tous = set().union(*fam.values())
manq = [w for w in caps if w not in ex1 and not re.match(r"(ASOBO|WT|TBM|TBM960)_", w)]
print("\nmots en CAPITALES cites :", len(caps), " absents de EX1 :", len(manq))
L = md.split("\n")
for w in sorted(manq):
    print("   ", w, "| dans tout le dossier :", w in tous, "| lignes", [i + 1 for i, l in enumerate(L) if w in l][:5])
