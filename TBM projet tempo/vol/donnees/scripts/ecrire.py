# Assemble donnees_vol.json : faits contrôlés (faits.py), tableaux du manuel (tables_pim.json), valeurs déduites (derive, inertie, perf)
import json,os,math,datetime
import faits as FX
from faits import F,DOCS,PM,o,w,e,m
ICI=FX.ICI; RAC=FX.RAC
lire=lambda n: json.load(open(os.path.join(ICI,n),encoding='utf8'))
T=lire('tables_pim.json'); D=lire('derive.json'); I=lire('inertie.json'); P=lire('perf.json')
def ref(p,tab=None,**k):
    d=dict(etiquette='O',page_pdf=p,page_manuel=PM[str(p)]['manuel'],section=PM[str(p)]['section'])
    if tab: d['tableau']=tab
    d.update(k); return d
ms=lambda s: '%d:%02d'%(s//60,s%60)
J={}
J['meta']=dict(titre='Données de vol réelles du TBM 960, pour régler et contrôler le modèle de vol en pilotage manuel',date='2026-12-24',
 etiquettes=dict(O='officiel : manuel du constructeur, fiches de navigabilité, règlement, rapports d\'enquête, publications scientifiques',D='documentation de Microsoft Flight Simulator (non employée ici)',M='mesuré par moi sur une figure du manuel',E='estimé : calculé par moi, avec la méthode indiquée',P='rapporté par un essai de presse ou un pilote ; ni officiel ni vérifiable au nombre près'),
 manuel=dict(titre='Pilot\'s Information Manual TBM 960, édition 0, révision 04',fichier='H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf',pages=945,lien='https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf',page_pdf='numéro d\'ordre de la page dans le fichier PDF',page_manuel='numéro imprimé, par exemple 5.10.2'),
 unites='KIAS vitesse indiquée ; KCAS vitesse corrigée ; KTAS vitesse vraie ; TRQ en % (100 % = 895 ch = 667 kW à 1 925 tr/min) ; USG gallon américain (3,785 l) ; ft pied ; altitude = altitude-pression ; écart ISA en °C',
 couple_des_autres_modeles='un pourcentage lu sur un TBM 900/930/940 (100 % = 850 ch) se multiplie par 0,95 ; sur un TBM 700 (700 ch) par 0,78')
J.update(F)
# --------------------------------------------------- chargements d'essai
A=F['masses_centrage']['bras_de_chargement']['valeur']
def chargement(nom,carb,avant,milieu,arriere,soute):
    l=[(2170,4.727),(carb,A['carburant']),(avant,A['sieges_avant']),(milieu,A['sieges_intermediaires']),(arriere,A['sieges_ou_fret_arriere']),(soute,A['soute_arriere'])]
    M=sum(a for a,b in l); x=sum(a*b for a,b in l)/M
    return dict(cas=nom,masse_a_vide_kg=2170,carburant_kg=carb,carburant_usg=round(carb/3.041,1),sieges_avant_kg=avant,sieges_intermediaires_kg=milieu,sieges_arriere_kg=arriere,soute_arriere_kg=soute,masse_kg=round(M),masse_lb=round(M/.45359237),bras_cg_m=round(x,3),cg_pct=round((x-4.392)/1.51*100,1),cg_longitudinal_cfg_ft=round(-x/.3048,2))
J['chargements_d_essai']=dict(etiquette='E',methode='masse et centrage à vide de l\'exemple du manuel (page 590 du PDF) et bras officiels ; à saisir tels quels dans le simulateur',positions_cfg_ft={k:round(-v/.3048,2) for k,v in A.items()},cas=[
 chargement('essai courant 2 984 kg (6 579 lb)',444,170,150,0,50),chargement('masse maximale 3 354 kg (7 394 lb)',754,170,150,60,50),chargement('atterrissage lourd 3 225 kg (7 110 lb)',625,170,150,60,50),chargement('léger 2 500 kg (5 512 lb)',245,85,0,0,0)])
# --------------------------------------------------- tableaux du manuel
c5=['alt_ft','trq_pct','roulage_ft','passage_50ft_ft']
J['decollage']=dict(conditions=o('train sorti, volets TO, procédure de décollage court (couple maximal avant de lâcher les freins), piste en dur, sèche et plate','',478,'Landing gear DN and flaps TO','Short takeoff procedure','Hard, dry and level runway'),
 corrections=o('vent de face -10 % par 10 kt ; vent arrière +30 % par 10 kt ; herbe dure +7 %, courte +10 %, piste mouillée +15 %, herbe haute +25 %, glissante +30 %','',478,'10% every 10 kt of headwind','30% every 10 kt of tail wind','7% on hard grass','10% on short grass','15% on wet runway','25% on high grass','30% on slippery runway'),
 volets_rentres=o('distances +15 % et VR +5 KIAS','',[388,389],'Takeoff distances increased by 15%','Increased by 5 KIAS'),
 tableaux=[dict(ref(t['page'],t['tableau']),masse_lb=t['masse_lb'],separateur=t['separateur'],vr_kias=t['vr_kias'],vitesse_50ft_kias=t['v50_kias'],assiette_deg=t['assiette_deg'],colonnes=c5,par_ecart_isa_c={k:[[p['alt_ft'],p['trq'],p['roulage_ft'],p['d50_ft']] for p in v] for k,v in t['isa'].items()}) for t in T['decollage']],
 deduit=dict(etiquette='E',texte='accélération moyenne et durée du roulage si l\'accélération était constante',lignes=D['decollage']))
J['atterrissage']=dict(conditions=o('train sorti, volets LDG, freinage maximal sans inversion, piste en dur, sèche et plate','',566,'Landing gear DN and flaps LDG','Maximum breaking without reverse','Hard, dry and level runway'),
 corrections=o('mêmes corrections de vent et de revêtement qu\'au décollage','',566,'10% every 10 kt of headwind','30% every 10 kt of tail wind','15% on wet runway','30% on slippery runway'),
 tableaux=[dict(ref(t['page'],t['tableau']),masse_lb=t['masse_lb'],approche_kias=t['approche_kias'],toucher_kias=t['toucher_kias'],colonnes=['alt_ft','roulage_ft','passage_50ft_ft'],par_ecart_isa_c={k:[[p['alt_ft'],p['roulage_ft'],p['d50_ft']] for p in v] for k,v in t['isa'].items()}) for t in T['atterrissage']],
 deduit=dict(etiquette='E',texte='décélération moyenne',lignes=D['atterrissage']))
nomt={'v124':'124 KIAS, lisse','v170':'170 KIAS, lisse','remise_gaz':'après remise de gaz : train sorti, volets LDG','volets_TO':'train rentré, volets TO'}
J['taux_de_montee']=[dict(ref(t['page'],t['tableau']),cas=nomt[k],conditions='couple maximal de montée',masses=[dict(masse_lb=x['masse_lb'],vitesse_kias=x['vitesse_kias'],colonnes=['alt_ft','ft_min'],par_ecart_isa_c={i:[[p['alt_ft'],p['ft_min']] for p in v] for i,v in x['isa'].items()}) for x in t['masses']]) for k,t in T['taux_montee'].items()]
J['montee_temps_carburant_distance']=[dict(ref(t['page'],t['tableau']),vitesse=('124 KIAS' if t['vitesse_kias']==124 else '170 KIAS puis M 0,40'),isa_c=t['isa'],masses=[dict(masse_lb=x['masse_lb'],colonnes=['alt_ft','temps_min_s','carburant_usg','distance_nm'],lignes=[[p['alt_ft'],ms(p['temps_s']),p['carburant_usg'],p['distance_nm']] for p in x['points']]) for x in t['masses']]) for t in T['montee_temps_carburant_distance']]
def isa_oat(fl): return 15-1.9812*fl/10
def en_isa(fl,d):
    x=isa_oat(fl); k=sorted((float(a),b) for a,b in d.items())
    if x<=k[0][0]: return k[0][1] if k[0][1]==100 or abs(x-k[0][0])<2.1 else None
    for (a,b),(c,g) in zip(k,k[1:]):
        if a<=x<=c: return round(b+(g-b)*(x-a)/(c-a))
    return None
J['couple_maximal']=[dict(etiquette='O',regime=c['regime'],pages_pdf=c['pages'],section=PM[str(c['pages'][0])]['section'],tableaux=c['tableaux'],separateur=c['separateur'],air=c['air'],en_isa_pct={k:en_isa(int(k),v) for k,v in c['fl'].items()},par_niveau_et_oat_c=c['fl']) for c in T['couple_max']]
cc=['alt_ft','oat_c','trq_pct','usg_h']+[f'{a}_{x}lb' for x in (5500,6300,7100,7300) for a in ('kias','ktas')]
J['croisiere']=dict(colonnes=cc,regimes=dict(MXCR='maximum',RCR='recommandé',LRCR='longue distance'),air=dict([('P2.5','prélèvement normal'),('P2.5 HI ou P3','message P2.5 HI ou P3 affiché')]),
 anomalie='les tableaux RCR et LRCR impriment un seul couple et un seul débit pour toutes les masses alors que la vitesse y augmente avec la masse, ce qui est impossible à couple égal ; aucune note ne l\'explique (pages 530, 531, 546 et 547 lues). Seul MXCR est cohérent : c\'est lui qu\'il faut prendre pour régler la traînée. Le couple recalculé avec la polaire de la section « deduits » correspond à environ 7 100 lb pour RCR et 6 300 lb pour LRCR [E]',
 tableaux=[dict(ref(c['page'],c['tableau']),regime=c['regime'],isa_c=c['isa'],separateur=c['separateur'],air=c['air'],lignes=[[p.get(k) for k in ('alt_ft','oat_c','trq','usg_h','ias_5500','tas_5500','ias_6300','tas_6300','ias_7100','tas_7100','ias_7300','tas_7300')] for p in c['points']]) for c in T['croisiere']])
for t,c in zip(J['croisiere']['tableaux'],T['croisiere']):
    if c['douteux']: t['note']='le manuel n\'imprime que les colonnes 5 500 et 6 300 lb à '+' et '.join(f'{a:,}'.replace(',',' ') for a,b in c['douteux'])+' ft'
J['debit_carburant']=dict(etiquette='E',methode='droite USG/h = a + b x TRQ, ajustée sur les tableaux de croisière en atmosphère standard, séparateur fermé (pages 505, 535, 551) ; les points RCR sont retrouvés à 0,8 USG/h près',colonnes=['alt_ft','a','b'],lignes=[[0,35.3,.532],[5000,30.6,.508],[10000,26.8,.488],[15000,23.3,.492],[20000,18.9,.500],[24000,15.4,.517],[28000,11.9,.540],[31000,9.6,.560]])
d_=T['descente']
J['descente']=dict(ref(562,'5.12.1'),conditions=o('230 KCAS, lisse, puissance réglée pour tenir le vario','',562,'CAS = 230 KCAS','Power as required to maintain Vz'),colonnes=['alt_ft']+[f'{a}_{v}' for v in (1500,2000,2500) for a in ('temps','usg','nm')],lignes=[[p['alt_ft']]+[z for v in (1500,2000,2500) for z in (ms(p[f'vz{v}']['temps_s']),p[f'vz{v}']['carburant_usg'],p[f'vz{v}']['distance_nm'])] for p in d_['points']])
a_=T['attente']
J['attente']=dict(ref(564,'5.13.1'),conditions=o('120 KIAS, lisse, couple d\'environ 25 %','',564,'IAS = 120 KIAS','TRQ ≈ 25%'),colonnes=['alt_ft','usg_10min_5500lb','usg_30min_5500lb','usg_10min_6300lb','usg_30min_6300lb'],lignes=[[p['alt_ft'],p['m5500']['usg_10min'],p['m5500']['usg_30min'],p['m6300']['usg_10min'],p['m6300']['usg_30min']] for p in a_['points']],
 couple_deduit=e({'5500 lb':'22 à 26 %','6300 lb':'24 à 29 %'},'% TRQ','débit du tableau reporté dans la droite de débit'))
J['exemples_autopoussee']=o([dict(alt_ft=3000,kias=120,trq=28,cas='palier 120 KIAS'),dict(alt_ft=5000,kias=180,trq=41,cas='longue distance'),dict(alt_ft=28000,kias=210,trq=98,cas='croisière maximale')],'',772,'TRQ = 98%','IAS ≃ 210 kt','TRQ = 41%','IAS ≃ 180 kt','TRQ ≃ 28%',note='masse non indiquée')
J['plane']=dict(vitesse=o(120,'KIAS, moteur arrêté, hélice en drapeau, lisse',138,'propeller feathered','120 KIAS'),
 finesse=m(13.7,'',136,'figure 3.6.1 : le trait « Max Range Descent » relie 31 060 ft à 70,05 NM sur les coordonnées du dessin vectoriel ; vent nul ; masse non indiquée sur la figure'),
 taux=dict(etiquette='E',methode='120 KIAS converti en vitesse vraie, finesse 13,7',colonnes=['alt_ft','ktas','ft_min'],lignes=[[x['alt_ft'],x['ktas'],x['ft_min']] for x in D['plane']]),
 descente_rapide=m('environ 11,8 NM pour perdre 19 000 ft (rapport 3,8) au ralenti à VMO, lisse','',136,'même figure, trait « Max Rate Descent »'))
# --------------------------------------------------- déductions
q=D['CLmax']
J['deduits']=dict(etiquette='E',
 avertissement='rien ici n\'est publié par le constructeur : ce sont des valeurs identifiées sur les tableaux du manuel, à prendre comme point de départ et à recaler sur les points de contrôle',
 polaire=dict(CD0=[0.024,'0,0239 à 0,0244'],k=[0.048,'CD = CD0 + k CL²'],oswald=[0.81,'0,75 à 0,88'],finesse_maximale_helice_neutre=round(1/(2*math.sqrt(.0241*.048)),1),CL_de_finesse_maximale=round(math.sqrt(.0241/.048),2),methode='ajustement sur 254 points du manuel (croisière maximale ISA-10, ISA, ISA+10 ; montées à 124 et 170 KIAS ; attente) avec une loi de rendement d\'hélice ; écart-type 2,6 %, écart maximal 8,4 %'),
 trainees_ajoutees=dict(volets_TO=[0.0112,'± 0,0013'],train_et_volets_LDG=[0.0885,'± 0,0024'],train_seul=[0.035,'0,020 à 0,055 : seul repère, « montée dégradée de 50 % » train sorti'],volets_LDG_seuls=[0.053,'par différence'],helice_en_drapeau=[0.003,'0,0016 à 0,0036, pour retrouver la finesse de 13,7'],methode='tableaux de montée volets TO (page 499) et de remise de gaz (page 498)'),
 CL_max=dict(UP=q['UP']['moyenne'],TO=q['TO']['moyenne'],LDG=q['LDG']['moyenne'],etendue=dict(UP='1,59 à 1,75',TO='1,85 à 1,95',LDG='2,56 à 2,71'),methode='vitesses de décrochage KCAS du manuel, 4 masses et 4 inclinaisons, surface 18,00 m²'),
 helice=dict(rendement=dict(croisiere='0,84 à 0,85',montee_170='0,81 à 0,82',montee_124='environ 0,76',faible_puissance='0,80 à 0,83'),coefficient_de_puissance_100pct=dict(niveau_mer=0.250,niveau_280=0.609),J=dict([('124 KTAS',0.86),('326 KTAS',2.26)]),colonnes=['alt_ft','trq_pct','ktas','J','rendement','traction_N'],lignes=[[b['alt_ft'],b['trq'],x['ktas'],x['J'],x['eta'],x['traction_N']] for b in D['eta'] for x in b['points']],
  avertissement='au-dessous d\'environ 100 KTAS la loi est extrapolée : les distances de décollage du manuel demandent une accélération plus faible que celle de cette traction'),
 palier_lisse=dict(colonnes=['kias','trq_pct','usg_h','CL'],cas=[dict(masse_lb=b['masse_lb'],alt_ft=b['alt_ft'],lignes=[[x['kias'],x['trq_pct'],round(x['usg_h']),x['CL']] for x in b['points']]) for b in P['palier_lisse']]),
 palier_volets_train=dict(alt_ft=1000,colonnes=['kias','trq_pct','minimum','maximum'],cas=[dict(volets=b['volets'],train=b['train'],masse_lb=b['masse_lb'],lignes=[[x['kias'],x['trq_pct'],min(x['fourchette_trq']),max(x['fourchette_trq'])] for x in b['points']]) for b in P['palier_configurations']],note='la fourchette vient de la traînée du train seul, mal connue'),
 finale_3_degres=P['finale'],
 controle_de_la_polaire=dict(montee=P['controle_montee'],vitesse_maximale=P['controle_vitesse_max'],presse='35 % à 150 KIAS et 22 % sur le plan de descente (SimCom), 45 % à 170 KIAS (Collins), 25 % sur le plan (AOPA) : multipliés par 0,95 ils donnent 33, 21, 43 et 24 % ; le calcul donne 33, 24 à 26, 43 et 24 à 26 %'),
 couple_RCR_LRCR_recalcule=P['anomalie_RCR_LRCR'],
 inerties=dict(unite='kg·m² ; 1 slug·ft² = 1,35582 kg·m²',a_vide=I['a_vide'],carburant=I['carburant'],en_charge=I['charge'],avions_comparables=I['comparables'],equipements=I['equipements_officiels_TBM900'],avertissement='les inerties officielles du TBM ne sont pas publiées ; le remplissage des ailes en dièdre fait varier Ixx du simple au triple'),
 roulis=dict(Cl_plein_braquage=I['Cl_plein_braquage'],pb_sur_2V=I['pb_2V_plein_braquage'],cas=I['roulis']),
 derivees=dict(valeurs=I['derivees_E'],unite='par radian sauf indication',methode='géométrie officielle (surfaces, bras, allongements) et formules classiques ; Cn_beta et Cmq comparés au PC-9/A et au Beech 99'),
 modes=dict(cas=I['modes_E'],avertissement='commandes bloquées ; l\'essai de presse donne environ 30 s de phugoïde à 15 000 ft, plus court que les 54 s calculées'))
J['sources']={k:dict(titre=v[1],lien=v[2]) for k,v in DOCS.items()}
J['sources']['pim960']=dict(titre='Daher, Pilot\'s Information Manual TBM 960, édition 0 révision 04',lien=J['meta']['manuel']['lien'])
