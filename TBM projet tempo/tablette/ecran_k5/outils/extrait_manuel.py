# Releve les tableaux de la section 5 du manuel (refs/pim_txt.txt) : decollage 5.9, montee 5.10.1, remise des gaz 5.10.10, atterrissage 5.14.
# Tout nombre manquant ou en trop arrete le programme : rien n'est devine.
import json, pathlib, re, sys
ICI = pathlib.Path(__file__).resolve().parent
T = (ICI.parents[2] / "refs" / "pim_txt.txt").read_text(encoding="utf-8", errors="replace")
pages = {}
for m in re.finditer(r"===== pdf page (\d+) =====\n(.*?)(?=\n===== pdf page |\Z)", T, re.S):
    pages[int(m.group(1))] = m.group(2)
nb = lambda s: int(s.replace(",", ""))
est_nb = lambda s: re.fullmatch(r"\d{1,3}(,\d{3})+|\d+", s) is not None
isa = lambda s: 0 if s.replace(" ", "") == "ISA" else int(re.sub(r"[^0-9+-]", "", s.replace("ISA", "")))

def decollage(num):
    L = [x.strip() for x in pages[num].splitlines() if x.strip()]
    titre = next(x for x in L if x.startswith("Table 5.9."))
    j = L.index(titre)
    if "lbs" not in titre: titre += " " + L[j + 1]
    lb = nb(re.search(r"([\d,]+) lbs", titre).group(1))
    sep = "INERT SEP" in titre or "INERT SEP" in L[0] + L[1]
    v50 = int(re.search(r"At 50 ft = (\d+) KIAS", " ".join(L)).group(1))
    vr = int(re.search(r"VR = (\d+) KIAS", " ".join(L)).group(1))
    res, temps, i = {}, [], 0
    while i < len(L):
        if re.fullmatch(r"ISA( ?[+-] ?\d+ ?°C)?", L[i]):
            temps = []
            while re.fullmatch(r"ISA( ?[+-] ?\d+ ?°C)?", L[i]): temps.append(isa(L[i])); i += 1
            continue
        if L[i] in ("0", "2,000", "4,000", "6,000", "8,000") and temps and i + 1 < len(L) and L[i + 1].endswith("%"):
            alt = nb(L[i]); i += 1
            for t in temps:
                c, gr, d50 = L[i], L[i + 1], L[i + 2]
                assert re.fullmatch(r"\d+%", c) and est_nb(gr) and est_nb(d50), (num, alt, t, L[i:i + 3])
                res[(alt, t)] = [int(c[:-1]), nb(gr), nb(d50)]; i += 3
            continue
        i += 1
    alts = sorted({a for a, _ in res}); isas = sorted({t for _, t in res})
    assert len(res) == len(alts) * len(isas), (num, len(res), alts, isas)
    return dict(page=num, lb=lb, separateur=sep, vr=vr, v50=v50, alt=alts, isa=isas, trq=[[res[a, t][0] for t in isas] for a in alts], roulage=[[res[a, t][1] for t in isas] for a in alts], d50=[[res[a, t][2] for t in isas] for a in alts])

def atterrissage(num):
    L = [x.strip() for x in pages[num].splitlines() if x.strip()]
    lb = nb(re.search(r"([\d,]+) lbs", next(x for x in L if x.startswith("Table 5.14."))).group(1)); tout = " ".join(L)
    app = int(re.search(r"Approach speed IAS = (\d+)", tout).group(1)); tou = int(re.search(r"Touchdown speed IAS = (\d+)", tout).group(1))
    res, temps, i = {}, [], 0
    while i < len(L):
        if re.fullmatch(r"ISA( ?[+-] ?\d+ ?°C)?", L[i]):
            temps = []
            while re.fullmatch(r"ISA( ?[+-] ?\d+ ?°C)?", L[i]): temps.append(isa(L[i])); i += 1
            continue
        if L[i] in ("SL", "0", "2,000", "4,000", "6,000", "8,000") and temps and est_nb(L[i + 1]) and est_nb(L[i + 2]):
            alt = 0 if L[i] == "SL" else nb(L[i]); i += 1
            for t in temps:
                assert est_nb(L[i]) and est_nb(L[i + 1]), (num, alt, t, L[i:i + 2])
                res[(alt, t)] = [nb(L[i]), nb(L[i + 1])]; i += 2
            continue
        i += 1
    alts = sorted({a for a, _ in res}); isas = sorted({t for _, t in res})
    assert len(res) == len(alts) * len(isas), (num, len(res), alts, isas)
    return dict(page=num, lb=lb, vapp=app, vtoucher=tou, alt=alts, isa=isas, roulage=[[res[a, t][0] for t in isas] for a in alts], d50=[[res[a, t][1] for t in isas] for a in alts])

def montee(num):
    L = [x.strip() for x in pages[num].splitlines() if x.strip()]
    d = L.index("Rate of climb (ft/min)") + 1; temps, buf = [], ""
    while not re.fullmatch(r"[\d,]+ lbs", L[d]):
        buf += " " + L[d]; d += 1
    temps = [isa(x) for x in re.findall(r"ISA(?: ?[+-] ?\d+ ?°C)?", buf)]
    res, lb, i = {}, None, d
    while i < len(L):
        if re.fullmatch(r"[\d,]+ lbs", L[i]): lb = nb(L[i][:-4]); res[lb] = {}; i += 2; continue
        if lb and (L[i] == "SL" or est_nb(L[i])) and i + len(temps) < len(L) and all(est_nb(x) for x in L[i + 1:i + 1 + len(temps)]):
            res[lb][0 if L[i] == "SL" else nb(L[i])] = [nb(x) for x in L[i + 1:i + 1 + len(temps)]]; i += 1 + len(temps); continue
        if L[i].startswith("Section"): break
        raise AssertionError((num, i, L[i]))
    return dict(page=num, isa=temps, masses=[dict(lb=m, alt=sorted(v), vz=[v[a] for a in sorted(v)]) for m, v in sorted(res.items())])

# montee apres une remise des gaz, train sorti et volets LDG : la vitesse indiquee change avec la masse
def remise(num):
    L = [x.strip() for x in pages[num].splitlines() if x.strip()]
    assert any(x.startswith("Table 5.10.10") for x in L) and "Landing gear DN and flaps LDG." in L, num
    d = L.index("Rate of climb (ft/min)") + 1; buf = ""
    while not re.fullmatch(r"[\d,]+ lbs", L[d]): buf += " " + L[d]; d += 1
    temps = [isa(x) for x in re.findall(r"ISA(?: ?[+-] ?\d+ ?°C)?", buf)]
    masses, i = [], d
    while not L[i].startswith("Section"):
        if re.fullmatch(r"[\d,]+ lbs", L[i]):
            assert re.fullmatch(r"\([\d,]+ kg\)", L[i + 1]) and re.fullmatch(r"\d+ KIAS", L[i + 2]), (num, L[i:i + 3])
            masses.append(dict(lb=nb(L[i][:-4]), ias=int(L[i + 2][:-5]), alt=[], isa=temps, vz=[])); i += 3; continue
        ligne = L[i + 1:i + 1 + len(temps)]
        assert masses and (L[i] == "SL" or est_nb(L[i])) and all(est_nb(x) for x in ligne), (num, i, L[i], ligne)
        masses[-1]["alt"].append(0 if L[i] == "SL" else nb(L[i])); masses[-1]["vz"].append([nb(x) for x in ligne]); i += 1 + len(temps)
    assert len(masses) == 3 and all(m["alt"] == [0, 2000, 4000, 6000, 8000] for m in masses), masses
    return sorted(masses, key=lambda m: m["lb"])

D = [decollage(p) for p in range(480, 500) if "Table 5.9." in pages[p]]
M = montee(489)
G = remise(498)
A = [atterrissage(p) for p in range(567, 575) if "Table 5.14." in pages[p]]
for d in D: print("decollage p.%d %d lb sep=%s VR %d V50 %d alt %s ISA %s trq %s" % (d["page"], d["lb"], d["separateur"], d["vr"], d["v50"], d["alt"], d["isa"], sorted({x for l in d["trq"] for x in l})))
print("montee", M["isa"], [(m["lb"], m["alt"]) for m in M["masses"]])
for g in G: print("remise des gaz p.498 %d lb %d KIAS alt %s ISA %s" % (g["lb"], g["ias"], g["alt"], g["isa"]))
for a in A: print("atterrissage p.%d %d lb Vapp %d Vt %d alt %s ISA %s" % (a["page"], a["lb"], a["vapp"], a["vtoucher"], a["alt"], a["isa"]))
# controle : chaque ligne et chaque colonne doivent croitre avec l'altitude et la temperature (decroitre en montee) ; un ecart se signale
def controle(nom, tab, sens):
    for i, l in enumerate(tab):
        for j in range(len(l) - 1):
            if sens * (l[j + 1] - l[j]) < 0: print("  ligne non monotone", nom, i, l)
    for j in range(len(tab[0])):
        for i in range(len(tab) - 1):
            if sens * (tab[i + 1][j] - tab[i][j]) < 0: print("  colonne non monotone", nom, j, tab[i][j], tab[i + 1][j])
for d in D: controle("dec %d %s roulage" % (d["lb"], d["separateur"]), d["roulage"], 1); controle("dec %d %s d50" % (d["lb"], d["separateur"]), d["d50"], 1)
for a in A: controle("att %d roulage" % a["lb"], a["roulage"], 1); controle("att %d d50" % a["lb"], a["d50"], 1)
for m in M["masses"] + G: controle("montee %d" % m["lb"], m["vz"], -1)
json.dump(dict(decollage=D, montee=M, remise=G, atterrissage=A), open(ICI / "perfs_manuel.json", "w", encoding="utf-8"), indent=1)
