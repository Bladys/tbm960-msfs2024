# lecture seule : lumieres exterieures (types 1 a 9) des avions installes ; variateur, rotation, noeud, effet
import os, re, collections, sys
R = [r"D:/addon msfs v2/aiplane", r"C:/Users/Rays/AppData/Local/Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalCache/Packages/Community2024", r"C:/Users/Rays/AppData/Local/Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalCache/Packages/Community"]
N = {"1":"beacon","2":"strobe","3":"nav","5":"landing","6":"taxi","7":"recog","8":"wing","9":"logo"}; T = collections.defaultdict(list); vus = set()
for r in R:
    if not os.path.isdir(r): continue
    for p in sorted(os.listdir(r)):
        if p in vus or "rays-" in p: continue
        vus.add(p); fx = {}; C = []
        for d, _, F in os.walk(os.path.join(r, p)):
            for f in F:
                if f.lower().endswith(".fx"): fx[f[:-3].lower()] = os.path.join(d, f)
                if f.lower() == "systems.cfg": C.append(os.path.join(d, f))
        S = collections.OrderedDict()
        for c in C:
            for l in open(c, encoding="utf8", errors="ignore"):
                if not re.match(r"\s*lightdef", l, re.I): continue
                g = dict((a.strip().lower(), b.strip()) for a, _, b in (x.partition(":") for x in l.split("=", 1)[1].split("#"))); t = g.get("type", "")
                if t not in N: continue
                e = g.get("effectfile", "").lower(); v = ""
                if e in fx:
                    s = open(fx[e], encoding="utf8", errors="ignore").read(); q = lambda k: (re.findall(r"(?im)^\s*%s\s*=\s*([^\r\n;]+)" % k, s) or ["-"])[0].strip(); v = "I=%s R=%s in=%s out=%s vol=%s" % tuple(q(k) for k in ("Intensity", "Range", "SpotInner", "SpotOuter", "Volumetric"))
                S.setdefault((N[t], g.get("potentiometerindex"), "noeud" if g.get("node", '""') not in ("", '""') else "-", g.get("effectfile"), v), []).append(g.get("localrotation"))
        if S:
            print("##", p, len(C), "systems.cfg")
            for k, w in S.items():
                if k[0] in ("landing", "taxi", "nav", "wing"): print("  ", *k, "rot", w[0], "x%d" % len(w))
                T[k[0]].append(k[1])
print("\nVARIATEURS", {k: dict(collections.Counter(v).most_common(8)) for k, v in T.items()})
