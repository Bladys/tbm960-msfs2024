import os
p='helice/poser_marche.py'; s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''data-bloc="b-marche" data-pour="ensemble helice">Moteur</button>''','''data-bloc="b-marche" data-pour="ensemble helice">Marche</button>''')
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
