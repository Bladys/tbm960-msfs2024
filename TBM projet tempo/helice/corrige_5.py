import os
p='avion/src/marche_visionneur.py'; s=open(p,encoding='utf-8').read(); i=s.index("# ---------------------------------------------------------------- depart a froid"); j=s.index("# ---------------------------------------------------------------- lois")
neuf='''COLONNES = ("ng_pct", "np_retenu", "couple_pct", "itt_c", "huile_psi", "calage_deg")


def serie(points, temps):
    """lignes [t, Ng, regime, couple, ITT, huile, angle] ; une valeur illisible sur le film est interpolee entre ses voisines"""
    P = sorted((temps(p), p) for p in points if temps(p) is not None and True) if False else sorted(((temps(p), k, p) for k, p in enumerate(points)), key=lambda x: x[:2]); T, l = [], []
    for t, _, p in P:
        if not T or t > T[-1]: T.append(t); l.append(p)
    c = {}
    for n in COLONNES:
        k = [(t, float(p[n])) for t, p in zip(T, l) if p[n] is not None]; c[n] = []
        for t in T:
            a = max((x for x in k if x[0] <= t), default=k[0]); b = min((x for x in k if x[0] >= t), default=k[-1]); c[n].append(a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]))
    return [[t] + [c[n][i] for n in COLONNES[:5]] + [86.1 if c["calage_deg"][i] >= 85.9 else c["calage_deg"][i]] for i, t in enumerate(T)]


# ---------------------------------------------------------------- depart a froid, film V1
D = F["demarrage_froid_V1"]; dep = [x for x in serie(D["points"], lambda p: round(p["video_s"] - D["t0_video_s"], 2)) if x[0] <= 60]

# ---------------------------------------------------------------- arret, film V4 jusqu'a 11 s, film V3 pour le regime ensuite ; apres 11 s, Ng, ITT et huile sont prolonges [E]
arr = [x for x in serie(F["arret_V4"]["points"], lambda p: p["t_coupure_s"]) if x[0] >= 0]; arr[0][0] = 0.0
for p in F["arret_drapeau_V3"]:
    t = p["t_coupure_s"]
    if t > 11.4: arr.append([t, max(0, 12.3 * (1 - (t - 11.25) / 17)), min(p["np"], arr[-1][2]), 0, 199 - (t - 11.25) * .5, max(1, 34 - (t - 11.25) * 2.6), 86.1])
arr.append([41.0, 0, 0, 0, 184, 1, 86.1])

'''
s=s[:i]+neuf+s[j:]
s=s.replace('''    P = sorted((temps(p), p) for p in points if temps(p) is not None and True) if False else sorted(((temps(p), k, p) for k, p in enumerate(points)), key=lambda x: x[:2]); T, l = [], []
''','''    P = sorted(((temps(p), k, p) for k, p in enumerate(points)), key=lambda x: x[:2]); T, l = [], []
''')
a='int(v) if float(v).is_integer() else v\n'; assert s.count(a)==1; s=s.replace(a,'int(v) if float(v).is_integer() else round(v, 4)\n')
a='arret=allege([[round(v, 2) for v in x] for x in arr],'; assert s.count(a)==1; s=s.replace(a,'arret=allege([[round(v, 1 if i else 2) for i, v in enumerate(x)] for x in arr],')
a='M = dict(depart=allege(dep,'; assert s.count(a)==1; s=s.replace(a,'M = dict(depart=allege([[round(v, 1 if i else 2) for i, v in enumerate(x)] for x in dep],')
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
