"""alarme_quota.py <pourcent vu> <seuil> : suit la consommation (octets ajoutes aux journaux) et s'arrete quand l'estimation atteint le seuil.
Etalonnage du 25/12 11 h 45 : 1230 M d'unites ponderees = 72 %. L'estimation sert de reveil ; le vrai chiffre se lit dans le compteur de l'application."""
import os, re, sys, time
S = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960"; PAR = 1230e6 / 72
vu, seuil = float(sys.argv[1]), float(sys.argv[2]); pos, vus, tot = {}, set(), 0.0
ri = re.compile(rb'"id":"(msg_[^"]+)"')
def fichiers():
    for d, _, fs in os.walk(S):
        for f in fs:
            if f.endswith(".jsonl") and "journal" not in f: yield os.path.join(d, f)
for p in fichiers(): pos[p] = os.path.getsize(p)
dernier = 0
while vu + tot / PAR < seuil:
    time.sleep(60)
    for p in fichiers():
        try:
            n = os.path.getsize(p); a = pos.get(p, 0)
            if n <= a: continue
            with open(p, "rb") as f:
                f.seek(a); b = f.read(n - a)
        except OSError: continue
        k = b.rfind(b"\n") + 1; pos[p] = a + k
        for l in b[:k].split(b"\n"):
            if b'"usage":{' not in l or b'"type":"assistant"' not in l: continue
            i = ri.search(l)
            if not i or i[1] in vus: continue
            vus.add(i[1]); u = l[l.rfind(b'"usage":{'):][:900]
            g = lambda c: (lambda m: int(m[1]) if m else 0)(re.search(b'"' + c + b'":(\\d+)', u))
            tot += (g(b"input_tokens") + 2 * g(b"cache_creation_input_tokens") + .1 * g(b"cache_read_input_tokens") + 5 * g(b"output_tokens")) * (.6 if b'"model":"claude-sonnet' in l else 1)
    if time.time() - dernier > 900: dernier = time.time(); print(time.strftime("%H:%M"), "estime %.1f %%" % (vu + tot / PAR), flush=True)
print("SEUIL", time.strftime("%H:%M"), "estime %.1f %% : lire le vrai compteur" % (vu + tot / PAR), flush=True)
