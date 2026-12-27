# Assemble faits_avionique.md : partie 1 + partie 2, avec les tableaux CAS tires du JSON.
import json, re
D='H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/avionique/'
S='H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_avionique.md'
j=json.load(open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_avionique_cas.json',encoding='utf8'))
E={'usage normal':'N','depassement ou erreur':'E','automatisme':'A','panne':'P'}
o=[]
for c,titre in (('rouge','Messages rouges'),('ambre','Messages ambres'),('blanc','Messages blancs')):
    L=[m for m in j['messages'] if m['couleur']==c]
    o+=[f'**{titre} ({len(L)})** [D]','','| Message | Condition | Système | Emploi | Pages |','|---|---|---|---|---|']
    for m in L:
        nom=' / '.join(m['affichages'])
        cond=m['condition']
        if m['restriction']: cond+=f" ({m['restriction']})"
        if m['version']: cond+=f" ; {m['version']}"
        if m.get('condition_930'): cond+=f". Sur le 930 : {m['condition_930']}"
        o.append(f"| {nom} | {cond} | {m['systeme']} | {E[m['emploi']]} | {', '.join('p'+str(p) for p in m['pages_pdf'])} |")
    o.append('')
t=open(D+'faits_modele_1.md',encoding='utf8').read().rstrip()+'\n\n'+open(D+'faits_modele_2.md',encoding='utf8').read()
assert t.count('<!--TABLE_CAS-->')==1
t=t.replace('<!--TABLE_CAS-->','\n'.join(o).rstrip())
open(S,'w',encoding='utf8').write(t)
for x in ('</content>','</invoke>','<!--'): assert x not in t,x
# controle des tableaux
nb=None; pb=0; deb=0; ntab=0
for i,l in enumerate(t.split('\n'),1):
    if l.startswith('|'):
        k=len(re.split(r'(?<!\\)\|',l))-2
        if nb is None: nb=k; deb=i; ntab+=1
        elif k!=nb: pb+=1; print('ligne',i,'colonnes',k,'au lieu de',nb,l[:90])
    else: nb=None
print('lignes',t.count('\n'),'caracteres',len(t),'tableaux',ntab,'problemes',pb)
print('titres :',[l for l in t.split('\n') if l.startswith('#')])
for mot in ('TODO','xxx ','???'): print(mot,t.count(mot))
