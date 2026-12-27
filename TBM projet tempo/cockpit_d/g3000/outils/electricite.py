"""Relit la section [ELECTRICAL] ecrite par la zone comportements, la controle, et calcule les charges.
   python electricite.py [chemin.cfg]"""
import re, sys, collections
B = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/'
F = sys.argv[1] if len(sys.argv) > 1 else B + 'comportements/electricite_proposee.cfg'

def lire(chemin):
    els, sec = collections.OrderedDict(), None
    for l in open(chemin, encoding='utf8'):
        l = l.split(';')[0].strip()
        if l.startswith('['): sec = l; continue
        if sec != '[ELECTRICAL]' or '=' not in l: continue
        m = re.match(r'(\w+)\.(\d+)\s*=\s*(.*)', l)
        if not m: continue
        d = dict(re.findall(r'(?:^|#)(\w+):((?:\[[^\]]*\]|[^#])*)', m.group(3)))
        els[(m.group(1), int(m.group(2)))] = {k: v.strip() for k, v in d.items()}
    return els

def controle(els):
    err, noms = [], {}
    for (g, n), d in els.items():
        if g in ('supplier', 'consumer', 'breaker', 'diode'): continue
        if d['Name'] in noms: err.append('nom double : ' + d['Name'])
        noms[d['Name']] = g
    for g in {g for g, _ in els}:
        ns = [n for (k, n) in els if k == g]
        if ns != list(range(1, len(ns) + 1)): err.append('numeros non suivis : ' + g)
    lignes = collections.Counter(); graphe = collections.defaultdict(list)
    comp = {d['Name'] for (g, _), d in els.items() if g in ('breaker', 'diode', 'relay')}
    cons = {d['Name'] for (g, _), d in els.items() if g == 'consumer'}; sup = {d['Name'] for (g, _), d in els.items() if g == 'supplier'}
    for (g, n), d in els.items():
        if g == 'line':
            a, b = d['Connection'].split(',')
            for x in (a, b):
                if x not in noms or noms[x] == 'line': err.append('ligne %s : %s inconnu' % (d['Name'], x))
                elif noms[x] != 'bus': lignes[x] += 1
            graphe[a].append((b, d)); graphe[b].append((a, d))
            for c in [c for c in d.get('Components', '').split(',') if c]:
                if c not in comp: err.append('composant inconnu : ' + c)
        if 'ConsumerCfg' in d and d['ConsumerCfg'] not in cons: err.append('charge inconnue : ' + d['ConsumerCfg'])
        if 'SupplierCfg' in d and d['SupplierCfg'] not in sup: err.append('source inconnue : ' + d['SupplierCfg'])
    for x, g in noms.items():
        if g in ('circuit', 'battery', 'generator', 'externalpower') and lignes[x] != 1: err.append('%s : %d ligne(s)' % (x, lignes[x]))
        if not re.fullmatch(r'\w+', x) or not x.isascii(): err.append('nom a eviter : ' + x)
    return err, noms, graphe

if __name__ == '__main__':
    els = lire(F); err, noms, graphe = controle(els)
    print(len(els), 'elements', collections.Counter(g for g, _ in els)); print('ERREURS', err)
    amp = {d['Name']: (float(d['Amperage']) if 'Amperage' in d else float(d['Wattage']) / float(d['Voltage'])) for (g, _), d in els.items() if g == 'consumer'}
    # barre d'attache de chaque circuit
    def barre(x, vus=()):
        for y, d in graphe[x]:
            if y in vus: continue
            if noms[y] == 'bus' and not y.startswith('Bus_') : return y
            if noms[y] == 'bus': return barre(y, vus + (x,))
    tot = collections.defaultdict(lambda: [0, 0, []]); manuels = ('PITOT', 'PROP_DEICE', 'LIGHT_', 'FLAP_MOTOR', 'GEAR_MOTOR', 'STARTER', 'FUEL_PUMP', 'AUTOPILOT')
    rang = collections.Counter()
    for (g, n), d in els.items():
        if g != 'circuit': continue
        t = d['Type'].replace('CIRCUIT_', ''); rang[t] += 1
        b = barre(d['Name']); a = amp[d['ConsumerCfg']]
        i = 1 if any(t.startswith(m) for m in manuels) else 0
        tot[b][i] += a
        if len(sys.argv) > 2: print(n, d['Name'], t, rang[t], b, a)
    s = [0, 0]
    for b, (p, c, _) in tot.items(): print('%-14s permanent %5.1f A   commande %6.1f A' % (b, p, c)); s[0] += p; s[1] += c
    print('total permanent %.1f A' % s[0])
