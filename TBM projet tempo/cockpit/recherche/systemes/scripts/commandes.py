# Regroupe les actions des procedures par organe de commande (compte, pages par section, positions demandees)
import re, collections, json
base = r"H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/systemes/txt/"
rows = [l.rstrip("\n").split("\t") for l in open(base + "actions.tsv", encoding="utf-8")][1:]
G = [
 ("Manette THROTTLE", r"^throttle"),
 ("Levier FLAPS", r"^flaps\b(?! asym)"),
 ("Palette LANDING GEAR", r"^landing gear (lever|control)|^landing gear$|^gear (lever)?$|^ldg gear (lever|control)"),
 ("IGNITION", r"^ignition"),
 ("INERT SEP", r"^inert(ial)? sep"),
 ("BLEED", r"^bleed"),
 ("ENGINE MODE", r"^engine mode"),
 ("STARTER", r"^starter"),
 ("FUEL TANK SELECTOR", r"^fuel tank|^fullest tank|^less full"),
 ("DE ICE SYSTEM (mode)", r"^de.ice system mode|^de.ice system$|^all deicing"),
 ("AIRFRAME DE ICE", r"^airframe de.ice"),
 ("PROP DE ICE", r"^prop de.ice"),
 ("WINDSHIELD", r"^windshield"),
 ("ICE LIGHT", r"^ice light"),
 ("PITOT L/R & STALL HTR", r"^pitot l/r"),
 ("AUX BP", r"^aux bp(?! on$)"),
 ("GENERATOR", r"^generator"),
 ("SOURCE", r"^source"),
 ("CRASH LEVER", r"^crash"),
 ("ESS BUS TIE", r"^ess bus tie"),
 ("RESET MAIN GENERATOR", r"^main generator reset"),
 ("RESET ST-BY GENERATOR", r"^st-by generator reset"),
 ("FAN", r"^fan"),
 ("TEMP", r"^temp\b"),
 ("DEFOG", r"^defog"),
 ("DUMP", r"^dump"),
 ("EMERGENCY RAM AIR", r"^emergency ram air"),
 ("Freins au pied", r"^brakes?\b"),
 ("PARK BRAKE", r"^park"),
 ("AP/TRIMS", r"^ap/trims"),
 ("AP/TRIM DISC (volant)", r"^ap/trim disc"),
 ("AT / touches AFCS", r"^at\b|^ap / yd|^ap$|^yd$|^ga\b|^flc|^vs\b|^alt\b|^hdg|^appr|^nav$|^spd|^lvl"),
 ("ALT SEL / altimetre", r"^alt sel|^altimeter|^baro"),
 ("FUEL SEL", r"^fuel sel"),
 ("SHIFT", r"^shift"),
 ("SEATS HTRS", r"^seats? h"),
 ("OXYGEN", r"^oxygen$|^oxygen switch"),
 ("PASSENGER OXYGEN", r"^passenger oxygen"),
 ("MICRO/MASK", r"^micro"),
 ("Masques equipage", r"^(crew )?oxygen masks|^mask"),
 ("GND FEATHER", r"^gnd feather"),
 ("TAXI / LDG (EXT LIGHTS)", r"^ldg( lights?)?$|^taxi( lights?)?$|^taxi/ldg|^ldg /|^ldg, "),
 ("NAV / STROBE", r"^nav( lights?)?$|^strobe"),
 ("PULSE", r"^pulse"),
 ("EXT LIGHTS (panneau)", r"^ext lights|^ext\."),
 ("INT LIGHTS / PANEL / CABIN / ACCESS", r"^int lights|^cabin / access|^panel|^cabin lights|^access|^cabin switch"),
 ("CB LIGHT", r"^cb"),
 ("DISPLAY BACKUP", r"display backup"),
 ("TEST", r"^test\b"),
 ("LIGHT TEST / CHECK DOWN", r"light test|check down"),
 ("ALTERNATE STATIC SOURCE", r"^alternate static"),
 ("BYPASS + pompe a main", r"^bypass|^hand pump|^emergency (gear )?pump"),
 ("Trims (RIS et volant)", r"^trims?\b|^pitch trim|^rudder trim|^aileron trim|^elevator trim"),
 ("ELT", r"^elt"),
 ("Disjoncteur FADEC CH.A / CH.B", r"^fadec ch"),
 ("Disjoncteur PFD 2 / ADC 2 / TAS / DATA LINK / XPDR 2 / AIR COND", r"^pfd 2$|^adc 2$|^tas$|^data link$|^xpdr 2$|^air cond"),
 ("Disjoncteurs (autres)", r"breaker"),
 ("WX RADAR", r"^wx|^gwx rad"),
 ("LFE", r"^lfe"),
 ("ENGINE CRANK (GTC)", r"^engine crank"),
 ("XPDR squawk", r"^xpdr squawk|^transponder|^xpdr code"),
 ("EXTINCTEUR cabine", r"extinguisher"),
]
agg = collections.OrderedDict((n, {"n":0,"p":collections.defaultdict(set),"act":collections.Counter()}) for n,_ in G)
rest = collections.Counter()
for sec, page, org, act in rows:
    o = org.lower().strip()
    for n, r in G:
        if re.search(r, o):
            a = agg[n]; a["n"] += 1; a["p"][sec].add(int(page)); a["act"][act[:38].strip()] += 1
            break
    else:
        rest[org] += 1
def plage(s):
    s = sorted(s); out=[]; i=0
    while i < len(s):
        j=i
        while j+1 < len(s) and s[j+1]==s[j]+1: j+=1
        out.append(str(s[i]) if i==j else f"{s[i]}-{s[j]}"); i=j+1
    return ",".join(out)
res=[]
for n,a in agg.items():
    if not a["n"]: print("VIDE", n); continue
    d={"organe":n,"mentions":a["n"],"pages":{k:plage(v) for k,v in a["p"].items()},"positions":[k for k,_ in a["act"].most_common(9) if k]}
    res.append(d)
    print(f"{a['n']:3d} {n} | " + " ; ".join(f"{k}: {v}" for k,v in d["pages"].items())[:150] + " | " + " / ".join(d["positions"])[:210])
json.dump(res, open(base+"commandes.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("reste", len(rest)); print(" ; ".join(f"{v} {k[:45]}" for k,v in rest.most_common(150)))
