# Les 25 points de contrôle, bâtis sur les données assemblées (les nombres du manuel sont repris des tableaux, pas retapés)
def fr(x,nd=None):
    if isinstance(x,bool) or x is None: return '-' if x is None else str(x)
    if isinstance(x,float) and nd is None and abs(x-round(x))<1e-9: x=int(round(x))
    return (f'{x:,.{nd}f}' if nd is not None else f'{x:,}').replace(',',' ').replace('.',',')
def duree(s):
    a,b=s.split(':'); return f'{int(a)} min' if b=='00' else f'{int(a)} min {b} s'
def sec(s): a,b=s.split(':'); return int(a)*60+int(b)
def construire(J):
    def dec(m): t=next(t for t in J['decollage']['tableaux'] if t['masse_lb']==m and t['separateur']=='OFF'); return t,{l[0]:l for l in t['par_ecart_isa_c']['0']}
    def att(m): t=next(t for t in J['atterrissage']['tableaux'] if t['masse_lb']==m); return t,{l[0]:l for l in t['par_ecart_isa_c']['0']}
    def vario(cas,m,h): t=next(t for t in J['taux_de_montee'] if t['cas'].startswith(cas)); x=next(x for x in t['masses'] if x['masse_lb']==m); return {l[0]:l[1] for l in x['par_ecart_isa_c']['0']}[h],x['vitesse_kias'],t['page_pdf']
    def temps(v,m,h): t=next(t for t in J['montee_temps_carburant_distance'] if t['vitesse'].startswith(v) and t['isa_c']==0); x=next(x for x in t['masses'] if x['masse_lb']==m); return next(l for l in x['lignes'] if l[0]==h),t['page_pdf']
    def cro(r,h,m):
        t=next(t for t in J['croisiere']['tableaux'] if t['regime']==r and t['isa_c']==0 and t['separateur']=='OFF' and t['air']=='P2.5'); c=J['croisiere']['colonnes']; l=next(l for l in t['lignes'] if l[0]==h); return l[2],l[3],l[c.index(f'kias_{m}lb')],l[c.index(f'ktas_{m}lb')],t['page_pdf']
    def pal(m,h,k): b=next(b for b in J['deduits']['palier_lisse']['cas'] if b['masse_lb']==m and b['alt_ft']==h); return next(l for l in b['lignes'] if l[0]==k)
    S={(l[0],l[2].split(',')[0]):l for l in J['decrochage']['lignes']}
    fin={x['masse_lb']:x['trq_pct'] for x in J['deduits']['finale_3_degres']}; pl={l[0]:l for l in J['plane']['taux']['lignes']}
    N=[]
    def me(nom,v,unite,tol):
        if tol[0]=='%': a,b=v*(1-tol[1]/100),v*(1+tol[1]/100)
        elif tol[0]=='±': a,b=v-tol[1],v+tol[1]
        else: a,b=tol[1],tol[2]
        g=lambda x: None if x is None else round(x) if abs(x)>=200 else round(x,1)
        a,b=(g(a),g(b)); 
        if a is not None and b is not None and a>b: a,b=b,a
        return dict(grandeur=nom,attendu=v,unite=unite,mini=a,maxi=b)
    def pt(theme,condition,valeur,tolerance,source,*mes): N.append(dict(n=len(N)+1,theme=theme,condition=condition,valeur=valeur,tolerance=tolerance,source=source,mesures=list(mes)))
    pt('Démarrage','au sol, sur batterie, STARTER 2 s','carburant après Ng 8 % ; démarreur coupé à Ng 45 % ; ITT < 850 °C ; ralenti sol Ng 58,5 %','Ng 55 à 63 %','[O] p. 335-336',me('Ng au ralenti sol',58.5,'%',('min',55,63)),me('ITT maximale au démarrage',850,'°C',('min',None,850)))
    pt('Roulage','très lentement, pédales à fond ; puis avec frein intérieur','diamètre décrit par le bout d\'aile : 24,0 m ; avec frein 20,5 m ; au ralenti sol l\'avion ne part pas seul','± 2 m','[O] p. 347, 731, 732',me('diamètre sans frein',24.0,'m',('±',2)),me('diamètre avec frein',20.5,'m',('±',2)))
    pt('Reprise du moteur','85 KIAS, volets LDG, du ralenti vol à la manette à fond','100 % en 3 à 4 s ; hélice tenue à 1 925 tr/min','5 s au plus ; 1 905 à 1 955 tr/min, pointe sous 2 030','[O] AAIB p. 10 (PT6A-64), 14 CFR 33.73',me('temps de 0 à 100 %',3.4,'s',('min',2.5,5)),me('régime d\'hélice',1925,'tr/min',('min',1905,1955)))
    for m,nom in ((6579,'Décollage moyen'),(7394,'Décollage lourd')):
        t,x=dec(m); y=x[0]; z=x[4000]
        pt(nom,f'{fr(m)} lb, volets TO, 100 % avant de lâcher les freins, rotation à {t["vr_kias"]} KIAS, {fr(t["assiette_deg"])}° à cabrer',f'roulage {fr(y[2])} ft ; 50 ft passés à {fr(y[3])} ft et {t["vitesse_50ft_kias"]} KIAS (à 4 000 ft : {fr(z[2])} et {fr(z[3])} ft)','± 10 %',f'[O] p. {t["page_pdf"]}',me('roulage niveau mer',y[2],'ft',('%',10)),me('passage 50 ft niveau mer',y[3],'ft',('%',10)),me('roulage à 4 000 ft',z[2],'ft',('%',10)),me('passage 50 ft à 4 000 ft',z[3],'ft',('%',10)))
    pt('Tenue d\'axe','même décollage, sans vent, compensateur de lacet dans le vert','l\'avion tire à gauche : environ 5 kg au pied droit au début, pédales presque au neutre à la rotation','axe tenu à ± 3 m sans les freins','[P] Collins 2006 ; [O] p. 391')
    pt('Train et volets','10° à cabrer ; train UP sous 150 KIAS ; volets UP au-dessus de 115 KIAS, compensateur inchangé','effort presque nul à la rentrée du train, faible à celle des volets','15 lb au plus à la profondeur','[P] Collins 2006 ; [O] 14 CFR 60 tableau B2D (générique)')
    for k in ('124','170'):
        a,v,p1=vario(k,6594,2000); b,_,_=vario(k,7394,2000)
        pt(f'Montée {k} KIAS','lisse, couple maximal, au passage de 2 000 ft',f'{fr(a)} ft/min à 6 594 lb ; {fr(b)} à 7 394 lb','± 8 %',f'[O] p. {p1}',me('vario 6 594 lb',a,'ft/min',('%',8)),me('vario 7 394 lb',b,'ft/min',('%',8)))
    l,p1=temps('124',7394,28000); l2,_=temps('124',7394,10000)
    pt('Montée complète','7 394 lb, 124 KIAS tenus du niveau de la mer à 28 000 ft',f'{duree(l[1])} ; {fr(l[2])} USG ; {fr(l[3])} NM ; 10 000 ft en {duree(l2[1])}','± 10 %',f'[O] p. {p1}',me('temps',sec(l[1]),'s',('%',10)),me('carburant',l[2],'USG',('%',10)),me('distance',l[3],'NM',('%',10)))
    q=cro('MXCR',0,6300); pt('Palier maximal bas','6 300 lb, niveau de la mer, lisse, 100 %, vitesse stabilisée',f'{q[2]} KIAS, {q[3]} KTAS ; {fr(q[1])} USG/h','± 5 kt ; débit ± 5 %',f'[O] p. {q[4]}',me('vitesse indiquée',q[2],'KIAS',('±',5)),me('vitesse vraie',q[3],'KTAS',('±',5)),me('débit',q[1],'USG/h',('%',5)))
    q=cro('MXCR',28000,7100); pt('Palier maximal haut','7 100 lb, 28 000 ft, lisse, manette à fond',f'{q[0]} % ; {q[2]} KIAS, {q[3]} KTAS ; {fr(q[1])} USG/h','± 3 points ; ± 5 kt ; ± 5 %',f'[O] p. {q[4]}',me('couple',q[0],'%',('±',3)),me('vitesse indiquée',q[2],'KIAS',('±',5)),me('vitesse vraie',q[3],'KTAS',('±',7)),me('débit',q[1],'USG/h',('%',5)))
    q=cro('MXCR',31000,6300); r=cro('LRCR',31000,6300)
    pt('Plafond','6 300 lb, 31 000 ft : couple maximal, puis longue distance',f'{q[0]} %, {q[2]} KIAS, {q[3]} KTAS, {fr(q[1])} USG/h ; puis {r[0]} %, {r[2]} KIAS, {r[3]} KTAS, {fr(r[1])} USG/h','± 4 points ; ± 6 kt ; ± 5 %',f'[O] p. {q[4]}, {r[4]}',me('couple maximal',q[0],'%',('±',4)),me('vitesse vraie maximale',q[3],'KTAS',('±',8)),me('débit maximal',q[1],'USG/h',('%',5)),me('couple longue distance à 150 KIAS',r[0],'%',('±',4)),me('débit longue distance',r[1],'USG/h',('%',5)))
    k=[pal(6579,1000,z) for z in (150,170,200)]
    pt('Palier à faible couple','6 579 lb, 1 000 ft, lisse, couple qui tient le palier','120 KIAS 25 % ; '+' ; '.join(f'{z[0]} KIAS {z[1]} %' for z in k),'± 4 points','[O] p. 564 pour 120 KIAS ; [E] pour les autres',me('couple à 120 KIAS',25,'%',('±',4)),*[me(f'couple à {z[0]} KIAS',z[1],'%',('±',4)) for z in k])
    for c,nom,cond,extra in (('UP','Décrochage lisse','6 579 lb, ralenti, ailes horizontales, 1 kt/s, 5 000 à 10 000 ft',' ; alarme 5 à 10 kt avant ; roulis à gauche possible, rattrapable'),('TO','Décrochage volets TO','idem, train sorti',''),('LDG','Décrochage volets LDG','idem, train sorti','')):
        s=S[(6579,c)]; pt(nom,cond,f'{s[3]} KIAS ({s[4]} KCAS){extra}','± 3 kt','[O] p. 422'+(', 868 ; AAIB p. 9' if c=='UP' else ''),me('vitesse de décrochage',s[3],'KIAS',('±',3)),*([me('avance de l\'alarme',7,'kt',('min',5,10))] if c=='UP' else []))
    s=S[(6579,'UP')]; z=S[(6579,'LDG')]
    pt('Décrochage incliné','6 579 lb, ralenti, virage coordonné à 45° (1,4 g) puis 60° (2 g)',f'lisse {s[7]} et {s[9]} KIAS ; LDG {z[7]} et {z[9]} KIAS','± 4 kt','[O] p. 422',me('lisse 45°',s[7],'KIAS',('±',4)),me('lisse 60°',s[9],'KIAS',('±',4)),me('LDG 45°',z[7],'KIAS',('±',4)),me('LDG 60°',z[9],'KIAS',('±',4)))
    pt('Plané','moteur arrêté, hélice en drapeau, lisse, 120 KIAS',f'{fr(pl[2000][2])} ft/min à 2 000 ft, {fr(pl[10000][2])} à 10 000 ft ; finesse 13,7, soit 11,3 NM depuis 5 000 ft','finesse 12,5 à 15','[M] p. 136 ; taux [E]',me('chute à 2 000 ft',pl[2000][2],'ft/min',('%',9)),me('chute à 10 000 ft',pl[10000][2],'ft/min',('%',9)),me('finesse',13.7,'',('min',12.5,15)))
    d={l[0]:l for l in J['descente']['lignes']}[31000]
    pt('Descente','lisse, 230 KCAS (225 KIAS), 2 000 ft/min, de 31 000 ft au niveau de la mer',f'{duree(d[4])} ; {fr(d[5])} USG ; {fr(d[6])} NM','± 10 %',f'[O] p. {J["descente"]["page_pdf"]}',me('temps',sec(d[4]),'s',('%',10)),me('carburant',d[5],'USG',('%',10)),me('distance',d[6],'NM',('%',10)))
    pt('Roulis','volant à fond : de 30° à 30° opposés, LDG, 85 KIAS ; puis lisse, 170 KIAS, 10 000 ft','60° en environ 3 s ; puis environ 60 °/s établis','2,3 à 4,2 s ; 45 à 75 °/s','[O] BEA p. 19, 14 CFR 23.157 ; [P] Collins 2006',me('60° en LDG',3,'s',('min',2.3,4.2)),me('taux établi lisse',60,'°/s',('min',45,75)))
    pt('Oscillations','lisse, 150 à 180 KIAS, amortisseur de lacet coupé','longue oscillation de 30 à 55 s, amortie ; roulis hollandais de 2 à 4 s, éteint en 2 à 3 cycles ; 30° d\'inclinaison lâchés restent 30°','amortissement net ; ± 5° en 20 s','[P] Collins 2006 ; [E] ; [O] 14 CFR 60 tableau B2D',me('période longue',42,'s',('min',30,55)),me('période de roulis hollandais',3,'s',('min',2,4)),me('inclinaison après 20 s',30,'degrés',('±',5)))
    pt('Finale','6 579 lb, train et volets LDG, 85 KIAS, pente de 3°, avion compensé',f'{fin[6579]} % ({fin[5512]} % à 5 512 lb, {fin[7110]} % à 7 110 lb) ; 440 ft/min de chute ; l\'avion tient seul sa vitesse','± 4 points ; ± 50 ft/min','[E], recoupé par [P] SimCom et AOPA',me('couple',fin[6579],'%',('±',4)),me('vario',-440,'ft/min',('±',50)))
    a,v,p1=vario('après',6594,0); b,v2,_=vario('après',7394,0)
    pt('Remise de gaz','train et volets LDG, 100 %, niveau de la mer, 10° à cabrer',f'{fr(a)} ft/min à 6 594 lb et {v} KIAS ; {fr(b)} à 7 394 lb et {v2} KIAS ; lacet à gauche, pied droit nécessaire','± 10 %',f'[O] p. {p1}, 370',me('vario 6 594 lb',a,'ft/min',('%',10)),me('vario 7 394 lb',b,'ft/min',('%',10)))
    t,x=att(6250); u,y=att(7110)
    pt('Atterrissage','volets LDG, freinage maximal sans inversion ; puis par 20 kt de vent de travers',f'6 250 lb, {t["approche_kias"]} KIAS à 50 ft, toucher à {t["toucher_kias"]} : roulage {fr(x[0][1])} ft, total {fr(x[0][2])} ft ; 7 110 lb, {u["approche_kias"]} et {u["toucher_kias"]} KIAS : {fr(y[0][1])} et {fr(y[0][2])} ft ; axe tenu par 20 kt de travers','± 10 %',f'[O] p. {t["page_pdf"]}, {u["page_pdf"]}, 405',me('roulage 6 250 lb',x[0][1],'ft',('%',10)),me('total 6 250 lb',x[0][2],'ft',('%',10)),me('roulage 7 110 lb',y[0][1],'ft',('%',10)),me('total 7 110 lb',y[0][2],'ft',('%',10)))
    assert len(N)==25,len(N)
    return N
