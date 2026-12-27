import json,re
T=json.load(open('cockpit/faits/faits_msfs_technique.json',encoding='utf-8')); I=json.load(open('cockpit/faits/faits_commandes.json',encoding='utf-8'))['elements']
print(T['disjoncteurs'][0]); print(len(T['disjoncteurs']), len(T['disjoncteurs_en_option'])); print(T['disjoncteurs_en_option'][:3])
C={x['code']:x for x in I if x['planche']!='avant MOD70-0800-00' and x['genre']=='disjoncteur'}
cmd=[x for x in C.values() if x['classe']=='commande']; print(len(cmd), sum(x['nombre'] for x in cmd))
s=open('cockpit/faits/faits_systemes.md',encoding='utf-8').read(); i=s.index('## 3. Disjoncteurs par barre'); j=s.index('## 4. Procédures normales')
L=[[c.strip() for c in l.strip().strip('|').split('|')] for l in s[i:j].split('\n') if l.startswith('| ')][1:]; L=[l for l in L if not l[0].startswith('---') and l[1]!='aucun']
n=lambda t: re.sub(r'[^A-Z0-9]','',t.upper().replace('†',''))
sysn={n(l[1]):l for l in L}; tec={n(x.get('gravure') or C[x['code']]['gravure']):x for x in T['disjoncteurs']+T['disjoncteurs_en_option'] if x['code'] in C}
cm={n(x['gravure']):x for x in cmd}
print('poste, absents du tableau :',[k for k in cm if k not in sysn]); print('tableau, absents du poste :',[(l[0],l[1]) for k,l in sysn.items() if k not in cm])
print([ (x['gravure'],x['classe'],x['positions']) for x in C.values() if x['classe']!='commande'])
