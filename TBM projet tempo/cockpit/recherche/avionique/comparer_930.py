# Compare les messages CAS du TBM 960 (faits_avionique_cas.json) avec ceux du guide Garmin du TBM 930 (190-02047-02, p203-205).
# Ajoute au JSON : sur_930 (oui / non), nom_930 si different, condition_930 si elle apporte un chiffre.
import json, re, sys
import pymupdf as fitz
PDF = 'C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1798045879189-npudwr.pdf'
J = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_avionique_cas.json'
d = fitz.open(PDF)
lig = []
for p in (203, 204, 205):
    lig += [re.sub(r'\s+', ' ', l).strip() for l in d[p - 1].get_text().split('\n') if l.strip()]
sec, vus = None, {'rouge': [], 'ambre': [], 'blanc': []}
for l in lig:
    if l == 'Warning Messages': sec = 'rouge'
    elif l == 'Caution Messages': sec = 'ambre'
    elif l == 'ADVISORY Messages': sec = 'blanc'
    elif l == 'VOICE ALERTS': break
    elif sec and re.fullmatch(r"[A-Z0-9][A-Z0-9 \-\*]+", l) and l not in ('AFCS', 'EAS', 'EIS', 'XPDR/AUDIO') and len(l) > 2 and not l.isdigit():
        vus[sec].append(l.rstrip('*'))
def norme(t):
    t = re.sub(r' (L-R|L|R)$', '', t.replace(' - ', ' '))
    t = re.sub(r'^XPDR[12] ', 'XPDR ', t)
    return {'AURAL WARN 1 CHNL': 'AURAL WRN 1 CHL', 'AUX BOOST PMP ON': 'AUX BP ON'}.get(t, t)
g = {c: {} for c in vus}
for c in vus:
    for t in vus[c]: g[c].setdefault(norme(t), t)
print({c: len(g[c]) for c in g}, sum(len(g[c]) for c in g))
COND = {
 ('ITT', 'rouge'): "démarrage : > 1 000 °C, 870 °C (5 s) ou 840 °C (20 s) ; en marche : > 840 °C",
 ('OIL PRESS', 'rouge'): "< 60 psi", ('OIL PRESS', 'ambre'): "entre 60 et 100 psi", ('OIL TEMP', 'ambre'): "< 0 °C ou > 104 °C",
 ('FUEL LOW', 'ambre'): "≤ 9,1 USG", ('LOW VOLTAGE', 'ambre'): "< 26 V", ('VACUUM LOW', 'ambre'): "dépression < 3,75 inHg",
 ('PITOT HT ON', 'ambre'): "chauffage du pitot nommé en marche, moteur arrêté", ('STALL HEAT ON', 'ambre'): "chauffage de la sonde de décrochage en marche",
}
j = json.load(open(J, encoding='utf8'))
neuf = {c: [] for c in g}; com = {c: 0 for c in g}
for m in j['messages']:
    c = m['couleur']; t = m['texte']
    ok = t in g[c]
    m['sur_930'] = 'oui' if ok else 'non'
    m['nom_930'] = g[c][t] if ok and norme(g[c][t]) == t and g[c][t].startswith(('AURAL WARN', 'AUX BOOST')) else ''
    m['condition_930'] = COND.get((t, c), '')
    if ok: com[c] += 1; g[c][t] = None
    else: neuf[c].append(t)
seuls = {c: [k for k, v in g[c].items() if v] for c in g}
print('communs', com, sum(com.values())); print('nouveaux 960', {c: len(v) for c, v in neuf.items()}, sum(map(len, neuf.values())))
for c in neuf: print('  ', c, ', '.join(neuf[c]))
print('930 seulement', seuls)
j['comparaison_930'] = dict(source='Garmin 190-02047-02 Rev. A, G3000 Cockpit Reference Guide for the Daher TBM 930 (juin 2020), p203-205 du PDF',
    communs=sum(com.values()), nouveaux_sur_960=neuf, absents_du_960=seuls,
    reserve="« non » veut dire absent du guide du 930. Le message peut exister sur le TBM 940.")
json.dump(j, open(J, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
