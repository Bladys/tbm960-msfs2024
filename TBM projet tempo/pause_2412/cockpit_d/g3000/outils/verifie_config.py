"""Controle des fichiers de config/ : XML bien forme, balises et attributs connus de la documentation, circuits existants,
   masse a vide recalculee, enveloppe croissante. Ecrit panel_numeros.xml (memes reglages, numeros a la place des noms)."""
import re, sys, os, json, xml.etree.ElementTree as X
sys.path.insert(0, 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils')
import electricite as E
B = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/'
pb = []
# --- balises de la documentation : nom -> attributs admis (toutes places confondues), enfants
doc, nom = {}, None
for l in open(B + 'essai/mesures/tags_court.txt', encoding='utf8'):
    m = re.match(r'## <(\w+)>', l)
    if m: nom = m.group(1); doc.setdefault(nom, {'a': set(), 'e': set(), 'p': set()}); continue
    if nom and l.startswith('A:|'): doc[nom]['a'].add(l[3:].split('|')[0].strip().replace('\u2011', '-'))
    if nom and l.startswith('P:|'): doc[nom]['p'].update(re.findall(r'<(\w+)>', l))
    if nom and l.startswith('C:- <'): doc[nom]['e'].add(re.match(r'C:- <(\w+)', l).group(1))
libres = {'PlaneHTMLConfig', 'Instrument', 'Name', 'Electric', 'Plugin', 'Simvar', 'Number', 'Bus', 'Speed', 'Minimum', 'Maximum', 'Callout', 'Option', 'And', 'Or'}
p = B + 'config/panel.xml'
txt = open(p, encoding='utf8').read(); r = X.fromstring(txt.encode('utf8'))
nb = 0
for parent in r.iter():
    for e in parent:
        nb += 1
        if e.tag not in doc and e.tag not in libres: pb.append('balise inconnue ' + e.tag)
        for a in e.attrib:
            if e.tag in doc and a not in doc[e.tag]['a'] and not (a in ('id', 'inherit')) and e.tag not in ('Simvar',): pb.append('attribut inconnu %s.%s' % (e.tag, a))
        if parent.tag in doc and doc[parent.tag]['e'] and e.tag not in doc[parent.tag]['e'] and e.tag not in libres and parent.tag not in doc.get(e.tag, {'p': ()})['p']: pb.append('%s sous %s ?' % (e.tag, parent.tag))
# --- circuits
els = E.lire(B + 'config/systems_extrait.cfg'); err, noms, _ = E.controle(els); pb += err
num = {d['Name']: n for (g, n), d in els.items() if g == 'circuit'}
vus = re.findall(r"CIRCUIT ON:'(\w+)'_n", txt)
for c in vus:
    if c not in num: pb.append('circuit absent de systems.cfg : ' + c)
t2 = re.sub(r"CIRCUIT ON:'(\w+)'_n", lambda m: 'CIRCUIT ON:%d' % num.get(m.group(1), 0), txt)
t2 = t2.replace('TBM 960 : réglage du G3000 v2 fourni par le simulateur.', 'TBM 960 : COPIE DE SECOURS de panel.xml, avec les numéros des circuits à la place de leurs noms.\n  Écrite par outils/verifie_config.py : à refaire si systems.cfg change.', 1)
X.fromstring(t2.encode('utf8')); open(B + 'config/panel_numeros.xml.neuf', 'w', encoding='utf8', newline='\n').write(t2); os.replace(B + 'config/panel_numeros.xml.neuf', B + 'config/panel_numeros.xml')
# --- masse a vide sans sieges demontables
m0, b0 = 4784.0, 4.727 / 0.0254; m = m0 - 2 * 34 - 2 * 46.2; b = (m0 * b0 - 2 * 34 * 224.8 - 2 * 46.2 * 267.1) / m
wb = r.find('.//WeightBalance'); print('vide sans sieges : %.1f lb a %.2f in ; ecrit : %s a %s' % (m, b, wb.get('empty-weight'), wb.get('empty-arm')))
if abs(m - float(wb.get('empty-weight'))) > .05 or abs(b - float(wb.get('empty-arm'))) > .05: pb.append('masse a vide')
print('CG vide : %.1f %% (manuel : 22,2)' % ((b0 - 172.93) / 59.45 * 100))
for t in ('MinimumArm', 'MaximumArm'):
    v = json.loads(r.find('.//' + t).text); w = [x[1] for x in v]
    if w != sorted(w): pb.append(t + ' : masses non croissantes')
for a, l in ((181.3, 14), (183.6, 18), (185.3, 20.85), (187.1, 23.8), (193.4, 34.4), (193.6, 34.7), (193.7, 35), (194.0, 35.5)): print('  %.1f in = %.2f %% (manuel %s)' % (a, (a - 172.93) / 59.45 * 100, l), end='')
print()
# --- modele de masse de l'exemple du manuel p593-594
s = {'pilot': 200, 'copilot': 200, 'inter-l': 220, 'rear-cargo': 176, 'aft-baggage': 220}; W = float(wb.get('empty-weight')); M = W * float(wb.get('empty-arm'))
for st in r.iter('Station'):
    i = st.get('id'); c = s.get(i, 0) + (0 if i.startswith('rear-') and i != 'rear-cargo' else float(st.get('empty-weight', 0))); W += c; M += c * float(st.get('arm'))
print('exemple du manuel (vide 4 740 lb a 186,4 dans le livre) : sans carburant %.0f lb, %.1f %% ; manuel : 5 664 lb, 33,9 %%' % (W, (M / W - 172.93) / 59.45 * 100))
import fusion
for f in ('panel.xml', 'panel_numeros.xml'): pb += ['fusion par le jeu, %s : %s' % (f, x) for x in fusion.controle(B + 'config/' + f)]
cfg = open(B + 'config/panel.cfg', encoding='utf8').read(); print('ecrans panel.cfg :', re.findall(r'^texture = (\S+)', cfg, re.M))
print(nb, 'balises,', len(vus), 'circuits cites ; PROBLEMES :', sorted(set(pb)) or 'aucun')
