# lit des pages du PIM en retirant les lignes de pied de page : lire_net.py 162-171 252-256 ...
import sys,re
sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from pg import d
JETE=re.compile(r"^(Section \d+A?|Description|Emergency Procedures|Normal Procedures|Limitations|Pilot's Information Manual|PIM TBM 960 - Edition 0|Rev\. \d+|PIM - DO NOT USE.*|Page [\d.A-Za-z]+|\s*)$")
for a in sys.argv[1:]:
    b=[int(x) for x in a.split('-')]; b=b if len(b)==2 else b*2
    for p in range(b[0],b[1]+1):
        l=[x for x in d[p].split('\n') if not JETE.match(x)]
        t='\n'.join(l)
        t=re.sub(r'\n(?=[a-z(<>0-9.])',' ',t); t=re.sub(r'(\n-)\s*\n',r'\1 ',t)
        print(f'--- {p}'); print(t)
