import os
p='helice/poser_marche.py'; s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''  const d = MO.t - MO.depuis; GRANDEURS.forEach(''','''  const d = MO.t - MO.depuis, np = MO.np; GRANDEURS.forEach(''')
r('''  MO.beta = Math.min(MO.beta, B.drapeau); MO.couple = Math.max(0, MO.couple);
};''','''  MO.beta = Math.min(MO.beta, B.drapeau); MO.couple = Math.max(0, MO.couple); if (film === MARCHE.arret) MO.np = Math.min(np, MO.np);
};''')
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
