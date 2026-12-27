from com import *
import os, re, hashlib
def cfg_fallbacks(d):
    f = d + "/texture.cfg"
    if not os.path.exists(f): return []
    return [os.path.normpath(os.path.join(d, l.split("=",1)[1].strip())) for l in open(f, encoding="utf-8", errors="replace") if l.strip().lower().startswith("fallback.")]
def resolve(d, name, seen=()):
    if os.path.exists(d + "/" + name): return os.path.normpath(d + "/" + name)
    for f in cfg_fallbacks(d):
        if f in seen: continue
        r = resolve(f, name, seen + (f,))
        if r: return r
used = {}
for m in MODS:
    base = PK + "/attachments/Rays/TBM960_" + m.capitalize()
    imgs = set(); unused_tex = []
    for k in range(5):
        g = lod(m, k, base + "/model")
        for im in g.d.get("images", []): imgs.add(im["uri"])
    used[m] = imgs
    miss = [i for i in imgs if not resolve(base + "/texture", os.path.basename(i))]
    missx = [i for i in imgs if not resolve(base + "/texture", os.path.basename(i) + ".xml")]
    own = os.path.isdir(base + "/texture")
    print(m, len(imgs), "images, introuvables:", miss, "fiches introuvables:", missx, "uri avec dossier:", [i for i in imgs if "/" in i or "\\" in i][:3])
for d in cfg_fallbacks(PK + "/attachments/Rays/TBM960_Portes/texture"): print(" repli", d, os.path.isdir(d))
# ancien fuselage : memes images ?
ref = set()
for k in range(5):
    ref |= {im["uri"] for im in lod("FUSELAGE", k, REF).d.get("images", [])}
allnew = set().union(*used.values())
print("ancien", len(ref), "nouveau", len(allnew), "perdues:", sorted(ref - allnew), "en plus:", sorted(allnew - ref))
# livrees : pour chaque image utilisee par les quatre modules, quel fichier sert
L = PK + "/liveries/Rays"
for liv in sorted(os.listdir(L)):
    d = L + "/" + liv + "/texture"
    over = sorted(n for n in allnew if os.path.exists(d + "/" + n))
    fb = cfg_fallbacks(d)
    miss = [n for n in allnew if not resolve(d, n)]
    print(liv, "surcharge", len(over), "images des modules ; replis manquants", [f for f in fb if not os.path.isdir(f)], "; introuvables", miss)
    # images de la livree qui ne servent a aucun des quatre ni aux autres
    for m in MODS:
        base = PK + "/attachments/Rays/TBM960_" + m.capitalize() + "/texture"
        # ordre de repli de la livree : quel fichier est pris
        for n in used[m]:
            if n in over: continue
            r = resolve(d, n); r2 = resolve(base, n)
            if r and r2 and os.path.normpath(r) != os.path.normpath(r2):
                print("   ", m, n, "livree prend", r.split("Rays_TBM960_Nez")[-1], "module prend", r2.split("Rays_TBM960_Nez")[-1])
