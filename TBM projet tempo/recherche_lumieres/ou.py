import os, re, collections
R=[r"D:/addon msfs v2/aiplane", r"C:/Users/Rays/AppData/Local/Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalCache/Packages/Community2024", r"C:/Users/Rays/AppData/Local/Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalCache/Packages/Community"]
C=collections.defaultdict(set); A=[]; I=collections.defaultdict(list); vus=set()
for r in R:
    if not os.path.isdir(r): continue
    for p in os.listdir(r):
        if p in vus or "rays-" in p: continue
        vus.add(p); mod=False
        for d,_,F in os.walk(os.path.join(r,p)):
            q=d.replace("\\","/")[len(r)+len(p)+1:].strip("/")
            for f in F:
                if f.lower()=="attached_objects.cfg": mod=True
                if not f.lower().endswith(".fx"): continue
                k="racine/effects" if q.lower()=="effects" else "attachments/.../effects" if "/attachments/" in "/"+q.lower() else "common/effects" if q.lower().endswith("common/effects") else "avion/effects" if q.lower().endswith("/effects") else "autre"
                C[k].add(p)
                if k.startswith("att"): A.append(p+": "+q)
                s=open(os.path.join(d,f),encoding="utf8",errors="ignore").read(); v=re.findall(r"(?im)^\s*Intensity\s*=\s*([\d.]+)",s)
                n=f.lower()
                if re.match(r"light_asobo_(nav|strobe|beacon|landing|taxi)",n) and v: I[f].append(v[0])
        if mod: C["(avions modulaires)"].add(p)
print({k:len(v) for k,v in C.items()}); print("attachments:",sorted(set(A))[:12]); print("modulaires:",sorted(C["(avions modulaires)"])[:40])
for k,v in sorted(I.items()): print(k,dict(collections.Counter(v)))
