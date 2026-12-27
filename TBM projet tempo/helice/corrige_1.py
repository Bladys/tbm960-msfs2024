import os
p='helice/ecrire_050.py'; s=open(p,encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("comme sur le film : 45 % de manette = 45 % de couple, 61 = 67, 100 = 100.","comme sur le film : manette 45 = couple 45, 61 = 67, 100 = 100 (en pour cent).")
r('for n in ("HELICE_HEURE", "BETA", "HORS_DRAPEAU",','for n in ("HELICE_HEURE", "HELICE_AGE", "BETA", "HORS_DRAPEAU",')
r('''    # premier passage : en drapeau si le moteur est arrete, au petit pas s'il tourne deja
    "%(BETA)s 1 &lt; if{ l2 if{ 11 %(BETA>)s 1 %(HORS_DRAPEAU>)s } els{ 86.1 %(BETA>)s 0 %(HORS_DRAPEAU>)s } }",
''','''    # premier passage : en drapeau. Moteur trouve en marche dans les cinq secondes qui suivent le chargement (depart en vol ou sur la piste) : tout de suite au petit pas
    "%(BETA)s 1 &lt; if{ 86.1 %(BETA>)s 0 %(HORS_DRAPEAU>)s 0 %(HELICE_AGE>)s }",
    "%(HELICE_AGE)s l1 + 99 min %(HELICE_AGE>)s",
    "%(HELICE_AGE)s 5 &lt; l2 and if{ 11 %(BETA>)s 1 %(HORS_DRAPEAU>)s }",
''')
open(p,'w',encoding='utf-8',newline='\n').write(s)
