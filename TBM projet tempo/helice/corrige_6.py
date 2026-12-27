import os
p='helice/poser_marche.py'; s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('width:252px;background:rgb(23 25 27/.93);color:var(--craie);border-radius:6px;padding:12px 14px 13px;font-size:15px}','width:236px;background:rgb(23 25 27/.93);color:var(--craie);border-radius:6px;padding:10px 14px 13px;font-size:14px}')
r('#m-phase{font-weight:600;line-height:1.3;min-height:2.6em;margin-bottom:6px}','#m-phase{font-weight:600;line-height:1.3;min-height:2.6em;margin-bottom:5px}')
r('#m-jauges{display:grid;gap:7px}\n#m-jauges div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:3px 10px;align-items:baseline}','#m-jauges{display:grid;gap:5px}\n#m-jauges div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:baseline;line-height:1.3}')
r('#m-source{color:var(--gris);font-size:13px;line-height:1.35;margin-top:10px}','#m-source{color:var(--gris);font-size:13px;line-height:1.35}')
r('''[data-avion][data-sujet=ensemble] #pupitre{grid-template-rows:auto 1fr;row-gap:14px}''','''[data-avion][data-sujet=ensemble] #pupitre{--colonnes:minmax(0,1.7fr) minmax(0,1.25fr) minmax(0,1fr) minmax(0,1.25fr);grid-template-rows:auto 1fr;row-gap:14px}''')
r('gap:6px 20px}#m-source{margin-top:8px}','gap:6px 20px}')
r('''<dt>Générateur de gaz (Ng)</dt>''','''<dt>Générateur (Ng)</dt>''')
note='''
<p id="m-source">Départ et arrêt : valeurs relevées sur des films du TBM 960. Entre les deux : calcul avec les réglages du paquet MSFS.</p></div>
</div>'''
r(note,'''</div>
<p id="m-source">Départ et arrêt : valeurs relevées sur des films du TBM 960. Entre les deux : calcul avec les réglages du paquet MSFS.</p>
</div>''')
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
