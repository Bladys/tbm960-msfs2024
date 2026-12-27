# tables.py : lit les tableaux de la section 5 du PIM (couche texte du PDF, d'apres les coordonnees des mots)
# -> tables_pim.json   (chaque tableau porte sa page de PDF, son numero et ses conditions)
import re, json, sys, warnings
warnings.filterwarnings('ignore')
import pymupdf
T = 'H:/TBM 980/TBM 960/TBM projet tempo'
doc = pymupdf.open(T + '/refs/pim960/pim960.pdf')
SORTIE = T + '/vol/donnees/scripts/tables_pim.json'


def mots(n):
    """lignes de mots (x0,x1,texte) d'une page, triees de haut en bas"""
    ws = [w for w in doc[n - 1].get_text('words') if w[1] > 52 and w[3] < 560]
    ws.sort(key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    out, cur, y = [], [], None
    for w in ws:
        yc = (w[1] + w[3]) / 2
        if y is None or abs(yc - y) <= 2.2:
            cur.append(w)
            y = yc if y is None else y * .7 + yc * .3
        else:
            out.append(cur)
            cur = [w]
            y = yc
    if cur:
        out.append(cur)
    return [[(w[0], w[2], w[4]) for w in sorted(l, key=lambda w: w[0])] for l in out]


def texte(l):
    return ' '.join(w[2] for w in l)


def nombre(s):
    s = s.replace(',', '').replace('%', '').replace('−', '-')
    try:
        return float(s) if '.' in s else int(s)
    except ValueError:
        return None


def titre(n):
    for l in mots(n):
        t = texte(l)
        m = re.match(r'Table (5\.\d+\.\d+) - (.*)', t)
        if m:
            return m.group(1), m.group(2)
    return None, None


def alt(s):
    return 0 if s == 'SL' else nombre(s)


ALTS = {0, 2000, 4000, 5000, 6000, 8000, 10000, 12000, 14000, 15000, 16000, 18000} | set(range(20000, 32000, 1000))
res = {}

# ---------------------------------------------------------------- decollage
ISA_DEC = [-35, -20, -10, 0, 10, 20, 30, 37]
dec = []
for n in range(480, 488):
    ls = mots(n)
    t = [texte(l) for l in ls]
    tout = ' '.join(t)
    num, tit = titre(n)
    lb = nombre(re.search(r'Weight ([\d,]+) lbs', tout).group(1))
    v50 = int(re.search(r'At 50 ft = (\d+) KIAS', tout).group(1))
    vr = int(re.search(r'VR = (\d+) KIAS', tout).group(1))
    ass = float(re.search(r'([\d.]+)° attitude', tout).group(1))
    sep = 'OFF' if 'message OFF' in tout else ('ON' if 'message ON' in tout else '?')
    blocs, bloc = [], None
    for l in ls:
        tl = texte(l)
        if tl.startswith('Pressure'):
            bloc = []
            blocs.append(bloc)
            continue
        if bloc is None:
            continue
        vals = [w[2] for w in l]
        a = alt(vals[0]) if vals else None
        if a in (0, 2000, 4000, 6000, 8000) and len(vals) > 3 and vals[1].endswith('%'):
            nb = []
            i = 1
            while i + 2 < len(vals) + 0 and vals[i].endswith('%'):
                nb.append((nombre(vals[i]), nombre(vals[i + 1]), nombre(vals[i + 2])))
                i += 3
            bloc.append((a, nb))
    cols = {}
    k = 0
    for b in blocs:
        nc = len(b[0][1])
        for j in range(nc):
            cols[ISA_DEC[k + j]] = [dict(alt_ft=a, trq=v[j][0], roulage_ft=v[j][1], d50_ft=v[j][2]) for a, v in b]
        k += nc
    assert k == 8 and all(len(c) == 5 for c in cols.values()), (n, k)
    dec.append(dict(page=n, tableau=num, masse_lb=lb, separateur=sep, vr_kias=vr, v50_kias=v50, assiette_deg=ass, isa=cols))
res['decollage'] = dec

# ---------------------------------------------------------------- taux de montee
def roc(n, cols, masses):
    lig = []
    for l in mots(n):
        vals = [w for w in l]
        # l'etiquette de masse peut preceder l'altitude : prendre les len(cols) derniers nombres et le mot d'avant
        nb = [w[2] for w in vals]
        if len(nb) < len(cols) + 1:
            continue
        der = [nombre(x) for x in nb[-len(cols):]]
        a = alt(nb[-len(cols) - 1])
        if a in (0, 2000, 4000, 6000, 8000) and all(d is not None for d in der):
            lig.append((a, der))
    assert len(lig) == 5 * len(masses), (n, len(lig))
    out = []
    for i, m in enumerate(masses):
        out.append(dict(masse_lb=m[0], vitesse_kias=m[1], isa={c: [dict(alt_ft=a, ft_min=d[j]) for a, d in lig[5 * i:5 * i + 5]] for j, c in enumerate(cols)}))
    return dict(page=n, tableau=titre(n)[0], titre=titre(n)[1], masses=out)


C6 = [-20, -10, 0, 10, 20, 30]
C7 = [-35, -20, -10, 0, 10, 20, 30]
res['taux_montee'] = dict(
    v124=roc(489, C6, [(5794, 124), (6594, 124), (7394, 124), (7615, 124)]),
    v170=roc(490, C6, [(5794, 170), (6594, 170), (7394, 170), (7615, 170)]),
    remise_gaz=roc(498, C7, [(6594, 90), (7394, 95), (7615, 95)]),
    volets_TO=roc(499, C7, [(6594, 110), (7394, 115), (7615, 115)]))

# ---------------------------------------------------------------- temps, carburant, distance
def mmss(s):
    a, b = s.split(':')
    return int(a) * 60 + int(b)


tcd = []
for n, v, isa in [(492, 124, -20), (493, 124, 0), (494, 124, 20), (495, 170, -20), (496, 170, 0), (497, 170, 20)]:
    lig = []
    tout = ' '.join(texte(l) for l in mots(n))
    ms = [nombre(x) for x in re.findall(r'([\d,]+) lbs', tout)]
    for l in mots(n):
        vals = [w[2] for w in l]
        a = alt(vals[0])
        if a in ALTS and len(vals) == 13 and ':' in vals[1]:
            lig.append((a, vals[1:]))
    out = []
    for j, m in enumerate(ms[:4]):
        out.append(dict(masse_lb=m, points=[dict(alt_ft=a, temps_s=mmss(v[3 * j]), carburant_usg=float(v[3 * j + 1]), distance_nm=float(v[3 * j + 2])) for a, v in lig]))
    tcd.append(dict(page=n, tableau=titre(n)[0], titre=titre(n)[1], vitesse_kias=v, isa=isa, lignes=len(lig), masses=out))
res['montee_temps_carburant_distance'] = tcd

# ---------------------------------------------------------------- croisiere
cro = []
absents = []
for n in range(502, 562):
    ls = mots(n)
    tout = ' '.join(texte(l) for l in ls)
    num, tit = titre(n)
    if num is None:
        absents.append(n)
        continue
    m = re.match(r'(MXCR|RCR|LRCR)', tit)
    if not m:
        absents.append(n)
        continue
    mt = re.search(r'ISA(?: ([-+]) (\d+) ?°C)?', tit)
    isa = 0 if not mt or not mt.group(1) else int(mt.group(1) + mt.group(2))
    sep = 'ON' if re.search(r'INERT SEP', tit) else 'OFF'
    hi = 'P2.5 HI ou P3' if re.search(r'P2\.5 HI|P3', tit) else 'P2.5'
    pts, dou = [], []
    for l in ls:
        vals = [w[2] for w in l]
        a = alt(vals[0]) if vals else None
        if a in ALTS and len(vals) >= 5 and nombre(vals[1]) is not None:
            nb = [nombre(x) for x in vals[1:]]
            if len(nb) != 11 or None in nb:
                dou.append((a, vals[1:]))
                if len(nb) < 5:
                    continue
            d = dict(alt_ft=a, oat_c=nb[0], trq=nb[1], usg_h=nb[2])
            for j, ma in enumerate((5500, 6300, 7100, 7300)):
                if len(nb) >= 5 + 2 * j:
                    d[f'ias_{ma}'] = nb[3 + 2 * j]
                    d[f'tas_{ma}'] = nb[4 + 2 * j]
            pts.append(d)
    cro.append(dict(page=n, tableau=num, titre=tit, regime=m.group(1), isa=isa, separateur=sep, air=hi, points=pts, douteux=dou))
res['croisiere'] = cro
res['pages_sans_tableau_croisiere'] = absents

# ---------------------------------------------------------------- descente
pts = []
for l in mots(562):
    vals = [w[2] for w in l]
    a = alt(vals[0]) if vals else None
    if a in ALTS and len(vals) == 10:
        pts.append(dict(alt_ft=a, **{f'vz{vz}': dict(temps_s=mmss(vals[1 + 3 * j]), carburant_usg=float(vals[2 + 3 * j]), distance_nm=float(vals[3 + 3 * j])) for j, vz in enumerate((1500, 2000, 2500))}))
res['descente'] = dict(page=562, tableau='5.12.1', cas_kt=230, points=pts)

# ---------------------------------------------------------------- attente
pts = []
for l in mots(564):
    vals = [w[2] for w in l]
    a = alt(vals[0]) if vals else None
    if a in ALTS and len(vals) == 5:
        nb = [float(x) for x in vals[1:]]
        pts.append(dict(alt_ft=a, m5500=dict(usg_10min=nb[0], usg_30min=nb[1]), m6300=dict(usg_10min=nb[2], usg_30min=nb[3])))
res['attente'] = dict(page=564, tableau='5.13.1', kias=120, trq_environ=25, points=pts)

# ---------------------------------------------------------------- atterrissage
att = []
for n in (567, 568, 569):
    ls = mots(n)
    tout = ' '.join(texte(l) for l in ls)
    blocs, bloc = [], None
    for l in ls:
        vals = [w[2] for w in l]
        if vals and vals[0] == 'Pressure':
            bloc = []
            blocs.append(bloc)
            continue
        if bloc is None:
            continue
        a = alt(vals[0]) if vals else None
        if a in (0, 2000, 4000, 6000, 8000) and len(vals) == 9:
            bloc.append((a, [nombre(x) for x in vals[1:]]))
    cols = {}
    for i, b in enumerate(blocs):
        for j in range(4):
            cols[ISA_DEC[4 * i + j]] = [dict(alt_ft=a, roulage_ft=v[2 * j], d50_ft=v[2 * j + 1]) for a, v in b]
    assert len(cols) == 8 and all(len(c) == 5 for c in cols.values()), n
    att.append(dict(page=n, tableau=titre(n)[0], masse_lb=nombre(re.search(r'Weight ([\d,]+) lbs', tout).group(1)),
                    approche_kias=int(re.search(r'Approach speed IAS = (\d+)', tout).group(1)),
                    toucher_kias=int(re.search(r'Touchdown speed IAS = (\d+)', tout).group(1)), isa=cols))
res['atterrissage'] = att

# ---------------------------------------------------------------- couple maximal
def couple(pages):
    grille = {}
    for n in pages:
        col = None
        for l in mots(n):
            nb = [(w[0], w[1], nombre(w[2])) for w in l]
            vals = [v for _, _, v in nb]
            if len(vals) >= 11 and all(v is not None and 100 <= v <= 310 and v % 10 == 0 for v in vals):
                col = [((a + b) / 2, v) for a, b, v in nb]
                continue
            if col is None or not nb or any(v is None for v in vals):
                continue
            if nb[0][1] < col[0][0] - 12 and -66 <= vals[0] <= 40 and vals[0] % 2 == 0:
                for a, b, v in nb[1:]:
                    c = min(col, key=lambda k: abs(k[0] - (a + b) / 2))
                    assert abs(c[0] - (a + b) / 2) < 9, (n, l)
                    grille.setdefault(c[1], {})[vals[0]] = v
    return grille


GROUPES = [('MXCL 124 KIAS', 428, 429, 430, 431, 'OFF', 'P2.5'), ('MXCL 170 KIAS / M 0.40', 445, 446, 447, 448, 'OFF', 'P2.5'),
           ('MXCR', 462, 463, 464, 465, 'OFF', 'P2.5')]
cp = []
for g in GROUPES:
    bas, haut = couple(g[1:3]), couple(g[3:5])
    fus = {fl: dict(v) for fl, v in bas.items()}
    for fl, v in haut.items():
        for o, t in v.items():
            if o in fus.get(fl, {}) and fus[fl][o] != t:
                print('ecart FL', fl, 'OAT', o, fus[fl][o], t, g[0])
            fus.setdefault(fl, {})[o] = t
    cp.append(dict(regime=g[0], pages=list(g[1:5]), tableaux=[titre(g[1])[0], titre(g[3])[0]], separateur=g[5], air=g[6], fl={str(k): {str(o): fus[k][o] for o in sorted(fus[k])} for k in sorted(fus)}))
res['couple_max'] = cp

json.dump(res, open(SORTIE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- controles de coherence
print('decollage', len(dec), [(d['page'], d['masse_lb'], d['separateur'], d['vr_kias'], d['v50_kias'], d['assiette_deg']) for d in dec])
err = 0
for d in dec:
    for isa, c in d['isa'].items():
        for a, b in zip(c, c[1:]):
            if not (b['roulage_ft'] > a['roulage_ft'] and b['d50_ft'] > a['d50_ft'] and a['d50_ft'] > a['roulage_ft']):
                err += 1
                print('  non monotone', d['page'], isa, a, b)
    ks = sorted(d['isa'])
    for i in range(5):
        s = [d['isa'][k][i]['roulage_ft'] for k in ks]
        if s != sorted(s):
            err += 1
            print('  ISA non monotone', d['page'], i, s)
for k, t in res['taux_montee'].items():
    print(k, t['page'], t['tableau'], [(m['masse_lb'], [p['ft_min'] for p in m['isa'][0]]) for m in t['masses']])
    for m in t['masses']:
        for isa, c in m['isa'].items():
            s = [p['ft_min'] for p in c]
            if s != sorted(s, reverse=True):
                err += 1
                print('  non monotone', t['page'], m['masse_lb'], isa, s)
for t in tcd:
    print('TCD', t['page'], t['tableau'], t['vitesse_kias'], t['isa'], t['lignes'], [(m['masse_lb'], m['points'][-1]) for m in t['masses']][:1])
    for m in t['masses']:
        for q in ('temps_s', 'carburant_usg', 'distance_nm'):
            s = [p[q] for p in m['points']]
            if s != sorted(s):
                err += 1
                print('  non monotone', t['page'], m['masse_lb'], q, s)


# controle IAS -> TAS par l'atmosphere et l'etalonnage du manuel (page 416)
def kcas(kias):
    x = [125, 150, 175, 200, 225, 250, 266]
    y = [128, 154, 179, 205, 230, 255, 271]
    if kias <= x[0]:
        return kias + 3
    for i in range(len(x) - 1):
        if kias <= x[i + 1]:
            return y[i] + (y[i + 1] - y[i]) * (kias - x[i]) / (x[i + 1] - x[i])
    return kias + 5


def tas(kc, h, oat):
    p0, a0 = 101325., 340.294
    t0 = 288.15 - 0.0065 * h * .3048
    p = p0 * (t0 / 288.15) ** 5.25588
    v = kc * .514444
    qc = p0 * ((1 + .2 * (v / a0) ** 2) ** 3.5 - 1)
    ma = (5 * ((qc / p + 1) ** (2 / 7) - 1)) ** .5
    return ma * (1.4 * 287.053 * (oat + 273.15)) ** .5 / .514444, ma


pire = []
for t in cro:
    if t['douteux']:
        print('  lignes douteuses', t['page'], t['tableau'], t['douteux'][:3])
    for p in t['points']:
        for ma in (5500, 6300, 7100, 7300):
            if f'ias_{ma}' in p:
                v, mach = tas(kcas(p[f'ias_{ma}']), p['alt_ft'], 15 - .0019812 * p['alt_ft'] + t['isa'])
                e = p[f'tas_{ma}'] - v
                pire.append((abs(e), round(e, 1), t['page'], p['alt_ft'], ma, p[f'ias_{ma}'], p[f'tas_{ma}'], round(v, 1)))
pire.sort(reverse=True)
print('croisiere', len(cro), 'tableaux', sum(len(t['points']) for t in cro), 'lignes ; ecarts TAS max', pire[:12])
import statistics
print('  ecart moyen', statistics.mean(e[1] for e in pire), 'ecart type', statistics.pstdev([e[1] for e in pire]), 'n', len(pire))
print([(t['page'], t['tableau'], t['regime'], t['isa'], t['separateur'], t['air'], len(t['points'])) for t in cro])
print('sans tableau', absents)
print('descente', len(res['descente']['points']), 'attente', len(res['attente']['points']))
print('atterrissage', [(a['page'], a['masse_lb'], a['approche_kias'], a['toucher_kias'], [(p['roulage_ft'], p['d50_ft']) for p in a['isa'][0]]) for a in att])
for c in cp:
    print('couple', c['regime'], {fl: len(v) for fl, v in c['fl'].items()})
print('erreurs de coherence', err)
