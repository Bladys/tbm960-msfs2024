# Relecture automatique du Markdown : colonnes, unités en double, mots sans accent
import re
t=open('donnees_vol.md',encoding='utf8').read().split('\n'); n=None; err=0
for i,l in enumerate(t,1):
    if l.startswith('|'):
        c=l.count('|')
        if n is None: n=c
        elif c!=n: print('colonnes',i,l[:100]); err+=1
    else: n=None
    for r in (r'(KIAS|°C|psi|kt|lb|°/s|% Ng|tr/min) \1\b',r'\bdegrés? \|',r'non publié s\b',r'\b(diametre|interieure|arriere|sieges|None|nan)\b',r'(kg|°C) KIAS \|',r'\) (kg|KIAS) \|',r'chargements_d_essai|deduits'):
        if re.search(r,l): print(r,i,l[:140]); err+=1
print('défauts',err,'; lignes',len(t))
