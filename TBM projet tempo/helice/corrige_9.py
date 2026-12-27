import os
p='helice/poser_marche.py'; s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''avanceMoteur((t - avantMoteur) / 1000 || .016);''','''avanceMoteur(borne((t - avantMoteur) / 1000, 0, .1));''')
r('''const n = Math.min(reduit ? 12 : 32, Math.ceil(flou / (reduit ? 4 : 1.5))),''','''const n = Math.min(reduit ? 12 : 32, Math.ceil(flou / (reduit ? 1.5 : .6))),''')
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
