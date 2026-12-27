p = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/cuire.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
i = s.index('sig = hashlib.md5(); [sig.update(x)'); j = s.index('    print("cuisson %s : %d formes basses'); 
s = s[:i] + '''sig = hashlib.md5(); [sig.update(x) for x in (UV.astype(np.float32).tobytes(), _co(act.data).tobytes(), _co(haut.data).tobytes(), json.dumps([sorted((m.name, m["num"]) for m in mats), taille, cage, portee, ech]).encode())]; fs = os.path.join(trav, "signature.json"); ord_ = sorted(mats, key=lambda m: m.name); fin_ = {"COULEUR": (0, 3), "ORM": (1, 2, 4), "NORMALE": (7,)}      # une finition changee ne refait que les passes qu'elle touche
    neuf = {p: hashlib.md5((sig.hexdigest() + repr([[MA.F[m.name][k] for k in fin_.get(p, ())] for m in ord_ if m.name in MA.F]) + str(PASSES[p])).encode()).hexdigest() for p in PASSES}; vieux = json.load(open(fs)) if os.path.exists(fs) and reprise else {}
    for p in PASSES:
        if vieux.get(p) != neuf[p]:
            for f in os.listdir(trav):
                if f.startswith(p + "_") and f.endswith(".png"): os.remove(os.path.join(trav, f))
    json.dump(neuf, open(fs, "w"))
''' + s[j:]
r('''        if passes is not None and p not in passes or (passes is None and all(os.path.exists(os.path.join(trav, "%s_%d.png" % (p, q))) for q in range(nq * nq))): print("  %-8s deja faite" % p, flush=True); continue''', '''        if passes is None or p not in passes:
            if all(os.path.exists(os.path.join(trav, "%s_%d.png" % (p, q))) for q in range(nq * nq)): print("  %-8s deja faite" % p, flush=True); continue''')
r('''            if passes is None and os.path.exists(f): continue''', '''            if (passes is None or p not in passes) and os.path.exists(f): continue''')
r('''passes : liste a refaire (les autres sont relues)."""''', '''passes : liste a refaire de force ; sans elle, seules les passes dont la forme, la mise a plat ou la finition a change sont refaites."""''')
open(p, "w", encoding="utf-8", newline="\n").write(s); import ast; ast.parse(s); print("cuire.py ok")
