# Lit la page publique des variables moteur : dit lesquelles peuvent etre ecrites (rond rouge = non, vert = oui).
import re,sys,html
h=open(sys.argv[1],encoding='utf-8',errors='replace').read()
out=[]
parts=h.split('<tr>')
for p in parts[1:]:
    r=p.split('</tr>')[0]
    m=re.search(r'<span id=([A-Z0-9-]+) class=anchor>',r)
    if not m: continue
    nom=m.group(1).replace('-',' ')
    i=r.rfind('checkmark_circle')
    k='?' if i<0 else ('non' if r[i:i+20].startswith('checkmark_circle_red') else 'oui')
    txt=html.unescape(re.sub('<[^>]+>',' ',r)); txt=re.sub(r'\s+',' ',txt).strip()
    out.append((nom,k,txt[-140:]))
if len(sys.argv)>2:
    for o in out: print(' | '.join(o))
else:
    print(re.findall(r'checkmark_circle[a-z_]*',h)[:5], len(out))
