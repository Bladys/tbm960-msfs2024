import os,re
def pose(f,L):
    t=open(f,encoding="utf-8").read()
    for a,b in L: assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    compile(t,f,"exec"); open(f+".neuf","w",encoding="utf-8",newline="\n").write(t); os.replace(f+".neuf",f)
pose("integre.py",[
('def electricite():\n','''GARDEES = (("OXY_CONSO", 0), ("MD302_PILE", 0), ("LUM_PANNEAU", 0), ("TEMP", 50))     # oxygene et pile de secours depenses, rheostat PANEL, bouton TEMP : gardes d'un vol a l'autre (demande de comportements, LISEZMOI ch. 7)


def gardees(t):
    """Ajoute les variables GARDEES a la fin de [LocalVars_EX1], numeros a la suite ; sans effet si elles y sont deja. Nom sans L:1:, comme les 38 autres."""
    m = re.search(r"(?ms)^\\[LocalVars_EX1\\][^\\n]*\\n.*?(?=^\\[|\\Z)", t); s = m.group(0); L = list(re.finditer(r"(?m)^LocalVar(?:Default)?\\.(\\d+)\\s*=.*$", s)); n = max(int(x.group(1)) for x in L); la = set(re.findall(r"(?m)^LocalVar\\.\\d+\\s*=\\s*(\\w+)", s)); a = ""
    for v, d in GARDEES:
        if "TBM960_" + v not in la: n += 1; a += "\\nLocalVar.%d = TBM960_%s\\nLocalVarDefault.%d = %s" % (n, v, n, d)
    i = m.start() + L[-1].end(); return t[:i] + a + t[i:]


def electricite():
'''),
('; ecrit(r, n); dit("systems.cfg (common) :','; n = gardees(n); ecrit(r, n); dit("[LocalVars_EX1] : %s gardees d\'un vol a l\'autre" % ", ".join(v for v, _ in GARDEES)); dit("systems.cfg (common) :'),
('        t = re.sub(r"[ \\t]*<LODS>.*?</LODS>\\n?", lambda m: lods, t, count=1, flags=re.S); cote =','        t, n = re.subn(r"(?m)^[ \\t]*50 \\(&gt;L:1:TBM960_TEMP, number\\)\\n", "", t); dit("TEMP : remise a 50 au debut de chaque vol %s, sa position est gardee par [LocalVars_EX1]" % ("retiree" if n else "deja absente"))\n        t = re.sub(r"[ \\t]*<LODS>.*?</LODS>\\n?", lambda m: lods, t, count=1, flags=re.S); cote ='),
])
pose("controle.py",[
('a, b = ([x for x in L if x[0] not in chg] for L in (orig, S)); dit(a == b,','''a, b = ([x for x in L if x[0] not in chg] for L in (orig, S)); plus = [x for x in b if x[0] == "LOCALVARS_EX1" and x not in a]; b = [x for x in b if x not in plus]; import integre as IG
    texte = "".join(lit(p) for p in glob.glob(R + "/attachments/*/TBM960_Cockpit/model/*.xml")); v = {q.group(1): (n.strip(), w.strip()) for _, k, w in S if _ == "LOCALVARS_EX1" and k.lower().startswith("localvar.") for q in [re.match(r"\\s*(\\w+)", w)] if q for n in [k.split(".")[1]]}; d0 = {k.split(".")[1].strip(): w.strip() for _, k, w in S if _ == "LOCALVARS_EX1" and k.lower().startswith("localvardefault.")}
    pbv = [g for g, d in IG.GARDEES if "TBM960_" + g not in v or float(d0.get(v["TBM960_" + g][0], "nan")) != d or "L:1:TBM960_%s," % g not in texte or re.search(r"L:TBM960_%s\\b" % g, texte)]; nums = sorted(int(x[0]) for x in v.values()); dit(not pbv and nums == list(range(1, len(nums) + 1)), "[LocalVars_EX1] : %s ajoutees, meme nom que dans le XML (L:1:TBM960_...), numeros de 1 a %d sans trou %s" % (", ".join(g for g, _ in IG.GARDEES), len(nums), pbv or "")); dit(not re.search(r"(?m)^\\s*50 \\(&gt;L:1:TBM960_TEMP, number\\)", texte), "TEMP n'est pas remis a 50 a chaque vol")
    dit(a == b,'''),
('n = sum(s == "LOCALVARS_EX1" for s, _, _ in S); dit(n > 0 and n == sum(s == "LOCALVARS_EX1" for s, _, _ in orig), "[LocalVars_EX1] : %d variables, inchangees" % n)','n = sum(s == "LOCALVARS_EX1" for s, _, _ in orig); dit(n > 0 and n == sum(s == "LOCALVARS_EX1" for s, _, _ in b), "[LocalVars_EX1] : les %d lignes de 0.7.0 inchangees" % n)'),
])
