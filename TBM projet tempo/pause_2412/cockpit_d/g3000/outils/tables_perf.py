"""Tables de decollage (5.9, p480-487) et d'atterrissage (5.14, p567-569) du manuel -> greffons/src/49_tables_perf.js.
   Relues par le texte du PDF, puis controlees : comptes, croissance avec l'altitude, la temperature et la masse."""
import pymupdf, re, json, os
D = pymupdf.open('H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
B = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/'
ALT = [0, 2000, 4000, 6000, 8000]
def table(page, decollage):
    L = [l.strip().replace('\u2212', '-').replace('\u2013', '-') for l in D[page - 1].get_text().split('\n')]
    L = [l for l in L if l]
    bloc, temps, vals, res = [], [], [], {}
    per = 3 if decollage else 2; i = 0
    while i < len(L):
        l = L[i]
        if re.fullmatch(r'ISA( [+-] ?\d+ ?.C)?', l):
            temps = []
            while i < len(L) and re.fullmatch(r'ISA( [+-] ?\d+ ?.C)?', L[i]):
                m = re.search(r'([+-]) ?(\d+)', L[i]); temps.append(int(m.group(1) + m.group(2)) if m else 0); i += 1
            # aller jusqu'a la premiere altitude (0 ou SL)
            while L[i] not in ('0', 'SL'): i += 1
            for a in ALT:
                t = L[i]; assert (0 if t in ('0', 'SL') else int(t.replace(',', ''))) == a, (page, a, t)
                i += 1
                for T in temps:
                    q = L[i:i + per]; i += per
                    if decollage: trq = int(q[0].rstrip('%')); g, d = q[1], q[2]
                    else: trq = None; g, d = q
                    res[(T, a)] = (trq, int(g.replace(',', '')), int(d.replace(',', '')))
            continue
        i += 1
    txt = ' '.join(L)
    m = re.search(r'VR = (\d+) KIAS', txt); v50 = re.search(r'At 50 ft = (\d+) KIAS', txt); ap = re.search(r'Approach speed IAS = (\d+)', txt); td = re.search(r'Touchdown speed IAS = (\d+)', txt)
    w = int(re.search(r'Weight ([\d,]+) lbs', txt).group(1).replace(',', ''))
    return {'w': w, 'page': page, 'sep': 'INERT SEP' in L[0] if L else False, 'vr': m and int(m.group(1)), 'v50': v50 and int(v50.group(1)), 'vapp': ap and int(ap.group(1)), 'vtd': td and int(td.group(1)), 't': res}
TEMPS = [-35, -20, -10, 0, 10, 20, 30, 37]
def controle(T, dec):
    pb = []
    if sorted(T['t']) != sorted((t, a) for t in TEMPS for a in ALT): pb.append('p%d : %d cases sur 40' % (T['page'], len(T['t'])))
    for c in (1, 2):
        for a in ALT:
            v = [T['t'][(t, a)][c] for t in TEMPS]
            if any(y < x for x, y in zip(v, v[1:])): pb.append('p%d alt %d colonne %d non croissante avec la temperature : %s' % (T['page'], a, c, v))
        for t in TEMPS:
            v = [T['t'][(t, a)][c] for a in ALT]
            if any(y <= x for x, y in zip(v, v[1:])): pb.append('p%d temp %d colonne %d non croissante avec l altitude : %s' % (T['page'], t, c, v))
    for k, v in T['t'].items():
        if not v[1] < v[2]: pb.append('p%d %s roulage >= passage' % (T['page'], k))
    return pb
if __name__ == '__main__':
    dec = [table(p, True) for p in range(480, 488)]; att = [table(p, False) for p in (567, 568, 569)]
    pb = sum([controle(t, True) for t in dec] + [controle(t, False) for t in att], [])
    for sep in (False, True):
        S = sorted([t for t in dec if t['sep'] == sep], key=lambda t: t['w'])
        for a, b in zip(S, S[1:]):
            for k in a['t']:
                if b['t'][k][2] < a['t'][k][2]: pb.append('masse %d < %d en %s : %s %s' % (b['w'], a['w'], k, a['t'][k], b['t'][k]))
    A = sorted(att, key=lambda t: t['w'])
    for a, b in zip(A, A[1:]):
        for k in a['t']:
            if b['t'][k][2] < a['t'][k][2]: pb.append('atterrissage, masse %d < %d en %s' % (b['w'], a['w'], k))
    for t in dec: print('p%d  %d lb  sep=%s  VR %s  50 ft %s  ISA au niveau de la mer %s  ISA+37, 8000 ft %s' % (t['page'], t['w'], t['sep'], t['vr'], t['v50'], t['t'][(0, 0)], t['t'][(37, 8000)]))
    for t in att: print('p%d  %d lb  approche %s  toucher %s  %s  %s' % (t['page'], t['w'], t['vapp'], t['vtd'], t['t'][(0, 0)], t['t'][(37, 8000)]))
    print('PROBLEMES :', pb or 'aucun')
    def js(t, dec): return {'w': t['w'], 'v': [t['vr'], t['v50']] if dec else [t['vapp'], t['vtd']], 'q': [[t['t'][(T, a)][0] for T in TEMPS] for a in ALT] if dec else None, 'g': [[t['t'][(T, a)][1] for T in TEMPS] for a in ALT], 'd': [[t['t'][(T, a)][2] for T in TEMPS] for a in ALT]}
    o = {'temps': TEMPS, 'alt': ALT, 'dec': [js(t, True) for t in sorted((t for t in dec if not t['sep']), key=lambda t: t['w'])], 'decSep': [js(t, True) for t in sorted((t for t in dec if t['sep']), key=lambda t: t['w'])], 'att': [js(t, False) for t in A]}
    p = B + 'greffons/src/49_tables_perf.js'
    s = '/* 49_tables_perf.js : ecrit par outils/tables_perf.py depuis le manuel (5.9 p480-487, 5.14 p567-569), ne pas modifier a la main.\n   temps : ecart a l\'ISA en degres C ; alt : altitude-pression en pieds ; w : masse en livres ; v : vitesses ; q : couple au lacher des freins ; g : roulage ; d : passage a 50 ft, en pieds */\nG.PERF = ' + json.dumps(o, separators=(',', ':')) + ';\n'
    open(p + '.neuf', 'w', encoding='utf8', newline='\n').write(s); os.replace(p + '.neuf', p); print(len(s), 'octets')
