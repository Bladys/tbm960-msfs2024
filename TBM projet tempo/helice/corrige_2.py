import os
for p in ('avion/src/comportements.py','helice/ecrire_050.py'):
    s=open(p,'rb').read().decode('utf-8'); nl='\r\n' if '\r\n' in s else '\n'; s=s.replace('\r\n','\n')
    a='''    # temps ecoule depuis le passage precedent (l1), combustion (l2), regime du generateur de gaz en % (l3)
'''
    b='''    # vol recommence (l'horloge du simulateur saute) : tout reprend comme au chargement
    "(E:SIMULATION TIME, second) %(HELICE_HEURE)s - abs 5 &gt; if{ 0 %(BETA>)s }",
'''+a
    assert s.count(a)==1,p; s=s.replace(a,b)
    with open(p+'.neuf','wb') as f: f.write(s.replace('\n',nl).encode('utf-8'))
    os.replace(p+'.neuf',p)
