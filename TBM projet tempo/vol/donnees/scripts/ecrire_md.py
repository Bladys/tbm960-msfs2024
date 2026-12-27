# Écrit donnees_vol.json et donnees_vol.md à partir des mêmes données
import json,os
import ecrire as E
from points import construire,fr,duree
J=E.J; RAC=E.RAC; FX=E.FX
J['points_de_controle']=dict(conditions_communes='atmosphère standard, vent nul, pilote automatique, autopoussée et amortisseur de lacet coupés, séparateur fermé (INERT SEP OFF), BLEED AUTO ; masse 6 579 lb (2 984 kg) et centrage voisin de 29 % sauf mention contraire (voir chargements_d_essai)',points=construire(J))
J['non_trouve']=[
 'temps de sortie et de rentrée du train : absent des manuels TBM 700, 850, 900 et 960',
 'temps de course des volets : absent des mêmes manuels ; le 960 dit seulement « lente »',
 'temps d\'accélération du PT6E-66XT : absent ; seuls repères, 3,0 à 3,9 s mesurés sur le PT6A-64 et la limite réglementaire de 5 s',
 'Ng, couple et régime d\'hélice au ralenti vol, régime d\'hélice au ralenti sol, puissance maximale en inversion : absents',
 'variations de compensateur avec les volets, le train et la puissance : aucune valeur dans le manuel ; seulement la presse et des plages génériques',
 'moments d\'inertie, dérivées aérodynamiques et traînée du TBM : aucune publication trouvée ; valeurs estimées ici',
 'traînée du train seul : fourchette large (0,020 à 0,055)',
 'finesse en plané : lue sur une figure, sans masse indiquée',
 'vitesse maximale de freinage : le manuel ne donne qu\'un risque de blocage au-dessus de 40 KIAS',
 'fiche EASA : la ligne « spoiler, Down 20.5° » n\'est pas expliquée',
 'amendement exact du Part 23 et du Part 33 applicable au TBM 960 : non vérifié',
 'masses et bras d\'équipement : ceux du TBM 900 (moteur PT6A-66D, 226 kg), pas du TBM 960']
J['contradictions']=[
 J['croisiere']['anomalie'],
 'le manuel donne 98/95/92/88 % aux niveaux 280 à 310 dans les tableaux de couple (pages 462 à 465) et 98/94/91/87 % dans le tableau de croisière maximale (page 505)',
 'le tableau 5.11.56 (page 558) porte en note ISA-5 alors qu\'il est titré ISA',
 'deux températures mal imprimées dans les tableaux de croisière, transcrites telles quelles : -1 °C à 10 000 ft page 527 (sûrement +1), -22 °C à 24 000 ft page 529 (sûrement -12)',
 'braquage de la roue avant : environ 20° dans le texte (page 730), 19° sur la figure (page 731)',
 'assiette au sol : +2° dans le manuel (page 352), 1,7° à cabrer selon AOPA 2021, 1° à piquer selon AOPA 2022',
 'puissance : 895 ch dans le manuel et la fiche moteur ; AOPA 2022 écrit 850 ch pour le TBM 960',
 'décollage du TBM 900 selon Collins 2014 : 7 à 8 s et 500 m ne sont pas compatibles entre eux',
 'phugoïde : environ 30 s mesurée (Collins 2006), 54 s calculée à 180 KIAS']
# ------------------------------------------------------------------ vérifications internes
J['verifications']=dict(chaines_manuel=FX.COMPTE['pim'],chaines_autres_documents=FX.COMPTE['docs'],echecs=len(FX.ECHECS),
 pages_vues_en_image=[12,13,38,40,46,47,48,50,126,136,296,351,416,422,430,431,464,480,482,484,486,489,490,493,496,498,499,505,529,535,551,562,564,567,568,569,584,591,731,732],
 pages_vues_en_partie=[527,539,542,543],
 tableaux='85 tableaux du manuel extraits par coordonnées ; un second programme (scripts/controle_final.py) retrouve leurs 13 904 valeurs dans le texte de la page citée, 8 cases étant vides dans le manuel ; 3 804 couples KIAS/KTAS de croisière recalculés (écart moyen 0,04 kt, maximal 1,3 kt) ; 40 pages entières et quelques lignes de 4 autres comparées à l\'image, sans écart ; les tableaux des autres pages n\'ont été contrôlés que par ces programmes')
# ------------------------------------------------------------------ JSON
def ecrit(x,n=0,larg=230):
    s=json.dumps(x,ensure_ascii=False)
    if len(s)+n<=larg or not isinstance(x,(dict,list)): return s
    p=' '*(n+1)
    if isinstance(x,dict): return '{\n'+',\n'.join(p+json.dumps(str(k),ensure_ascii=False)+': '+ecrit(v,n+1,larg) for k,v in x.items())+'\n'+' '*n+'}'
    return '[\n'+',\n'.join(p+ecrit(v,n+1,larg) for v in x)+'\n'+' '*n+']'
def propre(x):
    if isinstance(x,dict): return {k:propre(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [propre(v) for v in x]
    if isinstance(x,float) and x==int(x): return int(x)
    return x
ordre=['meta','points_de_controle','reperes','masses_centrage','carburant','chargements_d_essai','dimensions_geometrie','vitesses_limites','vitesses_normales','VR_selon_masse','etalonnage_badin','decrochage','alarme_de_decrochage','vrille_sortie','decollage','taux_de_montee','montee_temps_carburant_distance','couple_maximal','croisiere','debit_carburant','descente','attente','exemples_autopoussee','plane','moteur','helice','demarrage','volets','gouvernes','effets_de_configuration','train_freins','vent_de_travers','procedures','atterrissage','comportement_mesure','presse','reglement','simulateurs_part60','avions_comparables','deduits','contradictions','non_trouve','verifications','sources']
assert set(ordre)==set(J),set(J)^set(ordre)
JJ=propre({k:J[k] for k in ordre}); fj=os.path.join(RAC,'donnees_vol.json')
open(fj,'w',encoding='utf8',newline='\n').write(ecrit(JJ)+'\n')
assert json.load(open(fj,encoding='utf8'))==json.loads(json.dumps(JJ)),'relecture JSON'
# ------------------------------------------------------------------ MD
COURT=dict(tcds='TCDS A.010',tcds_moteur='TCDS IM.E.008',h700='manuel TBM 700 A/B',pim850='PIM TBM 850',pim900='PIM TBM 900',bea='BEA 2013',aaib='AAIB 5/2005',cfr23='14 CFR 23',part60='14 CFR 60 app. B',cfr33='14 CFR 33.73',art1='Gerzanics, TBM 940',art2='Collins 2014, TBM 900',art3='Callies, TBM 900',art4='George, TBM 900',fly2006='Flying 2006, TBM 850',aopa2006='AOPA 2006, TBM 850',collins2006='Collins 2006, TBM 850',aopa960='AOPA 2022, TBM 960',aopa2021='AOPA 2021',aopa2014='AOPA 2014, TBM 900',aopa2012='AOPA 2012, TBM 850',pp='Plane & Pilot, TBM 900',sliwa='Sliwa',ain2006='AIN 2006, TBM 850',aw3='Aviation Week',pc9='DSTO-TR-0479',be99='NASA TM-72863',navion='NASA CR-96008',cr165768='NASA CR-165768')
def pages(p): 
    if isinstance(p,list): 
        p=sorted(p); return ('-'.join(map(str,(p[0],p[-1]))) if p==list(range(p[0],p[-1]+1)) and len(p)>1 else ', '.join(map(str,p)))
    return str(p)
def src(d):
    t='['+d['etiquette']+']'
    if 'source' in d: t+=' '+COURT[d['source']]
    if d.get('page_pdf'): t+=' p. '+pages(d['page_pdf'])
    if d.get('page_manuel'): t+=f' ({d["page_manuel"]})'
    return t
SP={}
def special(d,t): SP[id(d)]=t
def val(d):
    if id(d) in SP: return SP[id(d)]
    v,u=d['valeur'],d.get('unite') or ''
    if isinstance(v,dict): return ' ; '.join(f'{k.replace("_"," ")} {x if isinstance(x,str) else fr(x)}' for k,x in v.items())+(f' ({u})' if u else '')
    if isinstance(v,list) and all(isinstance(x,(int,float)) for x in v):
        us=[x.strip() for x in u.split(',')]
        if len(us)>=len(v): return ', '.join(f'{fr(x)} {y}' for x,y in zip(v,us))+(' '+', '.join(us[len(v):]) if len(us)>len(v) else '')
        return ', '.join(map(fr,v))+' '+u
    if isinstance(v,(int,float)): return f'{fr(v)} {u}'.strip()
    return v+(f' {u}' if u and u not in v and v[-1].isdigit() else '')
def x_(sec,k): return J[sec][k]
d=x_('reperes','centrage_en_pourcent'); special(d,d['valeur']+', en % de corde')
d=x_('masses_centrage','huile_et_inutilisable'); w=d['valeur']; special(d,f'huile {fr(w["huile_kg"])} kg au bras {fr(w["huile_bras_m"])} m ; carburant inutilisable {fr(w["carburant_inutilisable_kg"])} kg au bras {fr(w["carburant_inutilisable_bras_m"])} m')
d=x_('masses_centrage','bras_roues'); w=d['valeur']; special(d,f'roue avant {fr(w["roue_avant"])} m ; roues principales {fr(w["roues_principales"])} m')
d=x_('vitesses_normales','retrait_des_volets'); special(d,d['valeur'].replace('115 ;','115 KIAS ;').replace('(100)','(100 KIAS)')); assert SP[id(d)].count('KIAS')==2
d=x_('vitesses_normales','givre_minimales'); special(d,'KIAS : '+d['valeur'])
for a,b in (('moteur','regime_100pct_turbines'),('helice','regime')): d=x_(a,b); special(d,d['valeur']+' tr/min')
d=x_('moteur','couple_certifie_moteur'); special(d,f'{fr(d["valeur"][0])} N·m en continu ; {fr(d["valeur"][1])} N·m pendant 20 s')
d=x_('helice','calages'); w=d['valeur']; special(d,f'petit pas {fr(w["petit_pas"])}° ; drapeau {fr(w["drapeau"])}° ; inversion {fr(w["inversion"])}° (à 30 in du centre)')
d=x_('volets','positions'); special(d,' ; '.join(f'{k} {v}°' for k,v in d['valeur'].items()))
d=x_('train_freins','braquage_roue_avant'); special(d,f'{d["valeur"][0]}° pédales à fond ; {d["valeur"][1]}° avec freinage dissymétrique')
for k in ('virage_sans_frein','virage_avec_freins'): d=x_('train_freins',k); w=d['valeur']; special(d,f'diamètre {w["diametre"]:.2f} m ; rayon au bout d\'aile {w["rayon_bout_d_aile"]:.2f}, à la roue avant {w["rayon_roue_avant"]:.2f}, à la roue intérieure {w["rayon_roue_interieure"]:.2f} m'.replace('.',','))
d=x_('train_freins','amortisseurs'); w=d['valeur']; special(d,f'avant {w["avant_psi"]} psi ; principaux {w["principaux_psi"]} psi (azote)')
d=x_('vent_de_travers','majoration'); special(d,'en kt, '+d['valeur'])
L=[]; A=L.append
def titre(s,n=2): A(''); A('#'*n+' '+s); A('')
def table(cols,rows):
    A('| '+' | '.join(cols)+' |'); A('|'+'|'.join('---' for _ in cols)+'|')
    for r in rows: A('| '+' | '.join(fr(x) if isinstance(x,(int,float)) else str(x) for x in r)+' |')
    A('')
def faits(d,noms): table(['Donnée','Valeur','Source'],[[n,val(d[k])+(f'. {d[k]["note"][0].upper()+d[k]["note"][1:]}' if d[k].get('note') else ''),src(d[k])] for k,n in noms])
A('# TBM 960 : données de vol réelles'); A('')
A('Pour régler et contrôler le modèle de vol en pilotage manuel. Les mêmes données, avec tous les écarts de température et tous les régimes, sont dans `donnees_vol.json`.'); A('')
A('**Comment lire.** [O] officiel ; [M] mesuré par moi sur une figure du manuel ; [E] estimé par calcul ; [P] rapporté par un essai de presse ou un pilote. « p. 38 (2.2.1) » : page 38 du fichier PDF, numéro imprimé 2.2.1. Manuel : Pilot\'s Information Manual TBM 960, édition 0, révision 04.'); A('')
A('**Unités.** KIAS : vitesse indiquée ; KCAS : corrigée ; KTAS : vraie. TRQ : couple, 100 % = 895 ch (667 kW) à 1 925 tr/min. USG : gallon américain (3,785 l). Les tableaux sont en atmosphère standard, séparateur fermé, sauf mention contraire.'); A('')
A('**Couple des autres modèles.** Un pourcentage lu sur un TBM 900, 930 ou 940 (850 ch) se multiplie par 0,95 pour le 960 ; sur un TBM 700 (700 ch), par 0,78.')
titre('1. Repères')
R=J['reperes']; faits(R,[('reference_des_bras','Référence des bras'),('centrage_en_pourcent','Centrage'),('helice','Plan de l\'hélice')])
A('Bras du manuel (m) vers les fichiers du simulateur : longitudinal en pieds = - bras / 0,3048 ; repère H : a (pouces) = (1,10 - bras) / 0,0254. Le décalage de 1,10 m employé pour accrocher les modèles place l\'origine des cfg sur la référence du manuel, à 5 mm près [E].')
titre('2. Masses, centrage, carburant')
M=J['masses_centrage']
faits(M,[('masse_a_vide_standard','Masse à vide standard'),('charge_utile_maximale','Charge utile maximale'),('masse_maximale_au_parking','Maximale au parking (MRW)'),('masse_maximale_au_decollage','Maximale au décollage (MTOW)'),('masse_maximale_a_l_atterrissage','Maximale à l\'atterrissage (MLW)'),('masse_maximale_sans_carburant','Maximale sans carburant (MZFW)'),('charge_alaire','Charge alaire'),('charge_au_cheval','Charge au cheval'),('bagages','Bagages'),('exemple_a_vide','Avion à vide, exemple du manuel'),('huile_et_inutilisable','Huile et carburant inutilisable'),('bras_roues','Bras des roues'),('carburant_et_centrage','Effet du carburant')])
A('Limites de centrage (train sorti, volets rentrés), segments de droite [O] p. 47 (2.5.2) :'); A('')
table(['Masse','Limite avant','Limite arrière'],[['2 000 kg et moins','4,604 m (14 %)','4,928 m (35,5 %)'],['2 835 kg','4,664 m (18 %)','4,928 m (35,5 %)'],['2 984 kg','4,707 m (20,85 %)','4,928 m (35,5 %)'],['3 169 kg','sur la droite 2 984 - 3 186 kg','4,928 m (35,5 %)'],['3 186 kg','4,752 m (23,8 %)','sur la droite 3 169 - 3 354 kg'],['3 354 kg','4,752 m (23,8 %)','4,921 m (35 %)'],['3 454 kg','4,912 m (34,4 %)','4,916 m (34,7 %)']])
C=J['chargements_d_essai']; b=M['bras_de_chargement']['valeur']
A('Bras de chargement [O] p. 591 (6.4.12) et position pour les cfg :'.replace('6.4.12',E.PM['591']['manuel'])); A('')
table(['Poste','Bras (m)','Longitudinal (ft)'],[[k.replace('_',' ').replace('arriere','arrière').replace('sieges','sièges').replace('intermediaires','intermédiaires'),fr(v),fr(C['positions_cfg_ft'][k])] for k,v in b.items()])
K=J['carburant']; faits(K,[('total','Carburant total'),('utilisable','Utilisable'),('inutilisable','Inutilisable'),('par_reservoir','Par réservoir'),('utilisable_par_reservoir','Utilisable par réservoir'),('desequilibre_maximal','Déséquilibre maximal'),('alarme_bas_niveau','Alarme de bas niveau'),('permutation_automatique','Changement de réservoir'),('densite','Densité')])
A('Chargements d\'essai à saisir dans le simulateur [E], calculés avec la masse à vide de l\'exemple du manuel :'); A('')
table(['Cas','Carburant','Sièges avant','Milieu','Arrière','Soute arrière','Centrage','CG (ft)'],[[c['cas'],f'{fr(c["carburant_usg"])} USG ({fr(c["carburant_kg"])} kg)']+[f'{c[k]} kg' for k in ('sieges_avant_kg','sieges_intermediaires_kg','sieges_arriere_kg','soute_arriere_kg')]+[f'{fr(c["cg_pct"])} %',fr(c['cg_longitudinal_cfg_ft'])] for c in C['cas']])
titre('3. Dimensions et géométrie')
G=J['dimensions_geometrie']
table(['Donnée','Valeur','Source'],[['Longueur, hauteur, envergure','10,736 m ; 4,355 m ; 12,833 m avec winglets',src(G['longueur'])+' et 13'],['Empattement, voie','2,914 m ; 3,874 m',src(G['empattement'])],['Garde de l\'hélice au sol','0,207 m (8,15 in) au minimum',src(G['garde_helice_minimale'])],['Surface alaire','18,00 m²',src(G['surface_alaire'])]])
v=G['voilure']['valeur']; h=G['empennage_horizontal']['valeur']; d=G['derive']['valeur']; g=G['gouvernes_de_voilure']['valeur']
table(['','Voilure','Empennage horizontal','Dérive'],[
 ['Surface (m²)','18,00',fr(h['surface_m2']),fr(d['surface_m2'])],['Corde à l\'emplanture (m)',f'{fr(v["corde_emplanture_m"])} (y = 0,650)',fr(h['corde_emplanture_m']),fr(d['corde_emplanture_m'])],['Corde à l\'extrémité (m)',fr(v['corde_extremite_m']),fr(h['corde_extremite_m']),fr(d['corde_extremite_m'])],
 ['Corde moyenne (m)',f'{fr(v["corde_moyenne_m"])} (y = 2,793)',f'{fr(h["corde_moyenne_m"])} (y = 1,147)',fr(d['corde_moyenne_m'])],['Allongement',fr(v['allongement']),fr(h['allongement']),fr(d['allongement'])],['Calage, dièdre','2° ; 6,5°','0,5° ; 6,5°','-'],['Flèche','0° au quart avant','-','45° au bord d\'attaque'],['Profil',v['profils'],h['profil'],d['profil']],
 ['Gouverne (m²)',f'ailerons {fr(g["ailerons_m2"])} ; spoilers {fr(g["spoilers_m2"])} ; volets {fr(g["volets_m2"])}',f'profondeur {fr(h["profondeur_m2"])}, tab {fr(h["tab_m2"])}',f'direction {fr(d["direction_m2"])}, tab {fr(d["tab_m2"])}']])
A('Source : [O] manuel TBM 700 A/B, p. 399 et 402 du PDF ; mêmes nombres dans le manuel du TBM 850. Depuis le TBM 900, la dérive a une arête dorsale agrandie dont la surface n\'est pas publiée.')
titre('4. Vitesses')
V=J['vitesses_limites']; faits(V,[('VMO','VMO'),('VA','VA (manœuvre)'),('VFE_TO','Volets TO'),('VFE_LDG','Volets LDG'),('VLO_sortie','Sortie du train'),('VLO_rentree','Rentrée du train'),('VLO_secours','Sortie en secours'),('VLE','Train sorti'),('arcs_du_badin','Couleurs du badin'),('plafond','Plafond'),('pression_differentielle','Pression différentielle'),('facteurs_de_charge','Facteurs de charge'),('temperatures','Températures')])
V=J['vitesses_normales']; faits(V,[('VR','Rotation'),('VX','VX'),('VY','VY'),('montee','Montée'),('retrait_des_volets','Rentrée des volets'),('approche','Approche'),('plane','Plané'),('panne_moteur_apres_decollage','Panne moteur après décollage'),('volets_bloques','Volets bloqués'),('sans_profondeur','Sans profondeur'),('givre_minimales','Minimales en givre'),('givre_effets','Effets du givre')])
A('Vitesse de rotation selon la masse, volets TO (graduations du manuel, [M] p. 351 (4.4.42)) :'.replace('4.4.42',E.PM['351']['manuel'])); A('')
x=J['VR_selon_masse']['lignes'][:-1]; table(['Masse (lb)']+[fr(a) for a,b in x[::2]],[['VR (KIAS)']+[str(b) for a,b in x[::2]]]); A('De 7 394 à 7 615 lb : 90 KIAS.'); A('')
A('Correction du badin (KIAS vers KCAS) '+src(J['etalonnage_badin'])+' :'); A('')
for k,l in J['etalonnage_badin']['valeur'].items(): A(f'- {k} : '+' ; '.join(f'{a} → {b}' for a,b in l))
titre('5. Décrochage')
A(f'Moteur au ralenti, KIAS / KCAS, {src(J["decrochage"])}. Mêmes vitesses de 7 394 à 7 615 lb, car le centrage recule en même temps.'); A('')
table(['Masse','Configuration','0°','30°','45°','60°'],[[f'{fr(l[0])} lb ({fr(l[1])} kg)',l[2]]+[f'{l[3+2*i]} / {l[4+2*i]}' for i in range(4)] for l in J['decrochage']['lignes']])
A('Alarme : '+val(J['alarme_de_decrochage'])+' '+src(J['alarme_de_decrochage'])+'. Vrille : '+val(J['vrille_sortie'])+' '+src(J['vrille_sortie'])+'.')
titre('6. Décollage')
X=J['decollage']; A('Conditions : '+val(X['conditions'])+' '+src(X['conditions'])+'.'); A('')
A('Roulage / passage des 50 ft, en pieds :'); A('')
alts=[0,2000,4000,6000,8000]
table(['Masse','VR','à 50 ft','Assiette']+['niveau mer' if a==0 else fr(a)+' ft' for a in alts]+['Page'],[[f'{fr(t["masse_lb"])} lb',f'{t["vr_kias"]} KIAS',f'{t["vitesse_50ft_kias"]} KIAS',f'{fr(t["assiette_deg"])}°']+[f'{fr(l[2])} / {fr(l[3])}' for l in t['par_ecart_isa_c']['0']]+[f'{t["page_pdf"]} ({t["page_manuel"]})'] for t in X['tableaux'] if t['separateur']=='OFF'])
A('Corrections : '+val(X['corrections'])+' '+src(X['corrections'])+'. Volets rentrés : '+val(X['volets_rentres'])+' '+src(X['volets_rentres'])+'.'); A('')
A('Accélération moyenne qu\'exigent ces distances [E] : '+' ; '.join(f'{fr(q["masse_lb"])} lb {fr(q["acceleration_moyenne_ms2"])} m/s²' for q in X['deduit']['lignes'])+'. Soit environ '+' ; '.join(f'{round(q["duree_s_si_acceleration_constante"])} s' for q in X['deduit']['lignes'])+' de roulage à accélération constante ; en réalité un peu moins, car l\'avion accélère plus fort au début.')
titre('7. Atterrissage')
X=J['atterrissage']; A('Conditions : '+val(X['conditions'])+' '+src(X['conditions'])+'. Corrections : '+val(X['corrections'])+'.'); A('')
table(['Masse','à 50 ft','Toucher']+['niveau mer' if a==0 else fr(a)+' ft' for a in alts]+['Page'],[[f'{fr(t["masse_lb"])} lb',f'{t["approche_kias"]} KIAS',f'{t["toucher_kias"]} KIAS']+[f'{fr(l[1])} / {fr(l[2])}' for l in t['par_ecart_isa_c']['0']]+[f'{t["page_pdf"]} ({t["page_manuel"]})'] for t in X['tableaux']])
titre('8. Montée')
A('Taux de montée en ft/min, couple maximal :'); A('')
rows=[]
for t in J['taux_de_montee']:
    for x in t['masses']: rows.append([t['cas'],f'{fr(x["masse_lb"])} lb',f'{x["vitesse_kias"]} KIAS']+[fr(l[1]) for l in x['par_ecart_isa_c']['0']]+[f'{t["page_pdf"]} ({t["page_manuel"]})'])
table(['Cas','Masse','Vitesse']+['niveau mer' if a==0 else fr(a)+' ft' for a in alts]+['Page'],rows)
for t in J['montee_temps_carburant_distance']:
    if t['isa_c']!=0: continue
    A(f'Du niveau de la mer à l\'altitude, {t["vitesse"]} : temps / USG / NM, {src(t)}'); A('')
    ms=t['masses']; table(['Altitude']+[f'{fr(x["masse_lb"])} lb' for x in ms],[[fr(ms[0]['lignes'][i][0])+' ft']+[f'{x["lignes"][i][1]} / {fr(x["lignes"][i][2],1)} / {fr(x["lignes"][i][3])}' for x in ms] for i in range(1,len(ms[0]['lignes']))])
A('Couple maximal disponible en atmosphère standard (%), interpolé dans les tableaux du manuel selon la température [O] p. 428-431, 445-448, 462-465 (5.8) :'); A('')
cm={c['regime']:c['en_isa_pct'] for c in J['couple_maximal']}; nv=['230','240','250','260','270','280','290','300','310']
table(['Niveau']+nv,[[{'MXCL 124 KIAS':'Montée 124 KIAS','MXCL 170 KIAS / M 0.40':'Montée 170 KIAS / M 0,40','MXCR':'Croisière maximale'}[k]]+[fr(v[n]) for n in nv] for k,v in cm.items()])
A('Au-dessous du niveau 230 : 100 % partout.')
titre('9. Croisière')
A('Atmosphère standard, séparateur fermé, prélèvement normal. KIAS / KTAS par masse. Les 56 tableaux du manuel (7 écarts de température, séparateur, prélèvement) sont dans le JSON.'); A('')
for r,n in (('MXCR','Croisière maximale'),('RCR','Croisière recommandée'),('LRCR','Croisière longue distance')):
    t=next(t for t in J['croisiere']['tableaux'] if t['regime']==r and t['isa_c']==0 and t['separateur']=='OFF' and t['air']=='P2.5')
    A(f'**{n} ({r})** {src(t)}'); A('')
    table(['Altitude (ft)','OAT (°C)','TRQ (%)','USG/h','5 500 lb','6 300 lb','7 100 lb','7 300 lb'],[[fr(l[0]),fr(l[1]),fr(l[2]),fr(l[3],1)]+[f'{l[i]} / {l[i+1]}' for i in (4,6,8,10)] for l in t['lignes']])
A('**Attention.** '+(J['croisiere']['anomalie'][0].upper()+J['croisiere']['anomalie'][1:]).replace('de la section « deduits »','de la section 21')+'.'); A('')
A('Débit selon le couple [E] : USG/h = a + b x TRQ (tiré des trois tableaux ci-dessus).'); A('')
x=J['debit_carburant']['lignes']; table(['Altitude (ft)']+[fr(l[0]) for l in x],[['a']+[fr(l[1]) for l in x],['b']+[fr(l[2],3) for l in x]])
titre('10. Descente et attente')
X=J['descente']; A('Descente : '+val(X['conditions'])+', '+src(X)+'. Temps / USG / NM jusqu\'au niveau de la mer :'); A('')
table(['Depuis','1 500 ft/min','2 000 ft/min','2 500 ft/min'],[[fr(l[0])+' ft']+[f'{l[i]} / {fr(l[i+1],1)} / {fr(l[i+2])}' for i in (1,4,7)] for l in X['lignes'] if l[0] in (31000,28000,24000,20000,16000,10000,6000,2000)])
X=J['attente']; A('Attente : '+val(X['conditions'])+', '+src(X)+'. USG en 30 minutes :'); A('')
table(['Altitude']+[fr(l[0])+' ft' for l in X['lignes']],[['5 500 lb']+[fr(l[2]) for l in X['lignes']],['6 300 lb']+[fr(l[4]) for l in X['lignes']]])
A('Exemples d\'autopoussée '+src(J['exemples_autopoussee'])+' : 3 000 ft à 120 KIAS, environ 28 % ; 5 000 ft longue distance, 41 % et environ 180 KIAS ; niveau 280 maximum, 98 % et environ 210 KIAS (masses non indiquées).')
titre('11. Plané moteur coupé')
X=J['plane']; A(f'Vitesse : {val(X["vitesse"])} {src(X["vitesse"])}. Finesse : **13,7** [M] : trait de la figure 3.6.1, p. 136 (3.6.1), 31 060 ft pour 70,05 NM, vent nul, masse non indiquée.'); A('')
x=X['taux']['lignes']; table(['Altitude (ft)']+[fr(l[0]) for l in x],[['KTAS']+[fr(l[1]) for l in x],['Taux de chute (ft/min) [E]']+[fr(l[2]) for l in x]])
A('Descente rapide : '+val(X['descente_rapide'])+' '+src(X['descente_rapide'])+'. En plané simulé moteur tournant, environ 7 % de couple imite l\'hélice en drapeau [P] Gerzanics.')
titre('12. Moteur')
faits(J['moteur'],[(k,n) for k,n in (('type','Type'),('puissance_100pct','Puissance'),('couple_100pct','Couple à 100 %'),('couple_limite','Limite de couple'),('couple_certifie_moteur','Couple certifié du moteur'),('regime_generateur','Ng'),('regime_100pct_turbines','Régimes certifiés'),('itt_en_marche','ITT en marche'),('itt_au_demarrage','ITT au démarrage'),('huile','Huile'),('ralenti_sol','Ralenti sol'),('ralentis_sol_et_vol','Deux ralentis'),('ralenti_et_roulage','Roulage'),('lois_de_manette','Manette'),('regulation','Régulation'),('mode_degrade','Mode dégradé'),('np_2000','Secours'),('demarreur','Démarreur'),('separateur','Séparateur'),('arret','Avant l\'arrêt'),('masse_et_taille','Masse et taille')) if k!='couple_100pct'])
A('Couple à 100 % : 3 309 N·m sur l\'arbre d\'hélice [E] (667 kW à 1 925 tr/min).'); A('')
A('Temps d\'accélération : non publié pour le PT6E-66XT. Repères : 3,0 à 3,9 s de 0 à 100 % sur le PT6A-64 (section 19) ; règlement, 5 s au plus du ralenti vol à 95 % [O] 14 CFR 33.73.')
titre('13. Hélice')
faits(J['helice'],[('modele','Modèle'),('sens','Sens'),('calages','Calages'),('regime','Régime'),('couleurs_du_regime','Couleurs'),('loi_de_pas','Loi de pas'),('inversion','Inversion'),('drapeau','Drapeau'),('garde_au_sol','Garde au sol')])
titre('14. Démarrage normal')
X=J['demarrage']; A('Avant : '+val(X['conditions'])+' '+src(X['conditions'])+'.'); A('')
for i,s in enumerate(X['etapes'],1): A(f'{i}. {val(s)[0].upper()+val(s)[1:]}. {src(s)}')
A(''); A('Abandon : '+val(X['abandon'])+' '+src(X['abandon'])+'.'); A(''); A('Arrêt : '+val(X['arret'])+' '+src(X['arret'])+'.')
titre('15. Volets et gouvernes')
faits(J['volets'],[('positions','Volets'),('type','Mécanisme'),('vitesses','Vitesses'),('temps','Temps de course'),('lenteur','Remarque')])
faits(J['gouvernes'],[('profondeur','Profondeur'),('tab_de_profondeur','Tab de profondeur'),('ailerons','Ailerons'),('spoilers','Spoilers'),('tab_d_aileron','Tab d\'aileron'),('direction','Direction'),('tab_de_direction','Tab de direction'),('liaison_roulis_lacet','Liaison roulis-lacet'),('spoiler_et_aileron','Spoiler et aileron'),('anti_tab','Efforts de profondeur'),('compensateur_de_profondeur','Compensateur de profondeur'),('compensateurs_au_decollage','Compensateurs au décollage')])
titre('16. Train, freins, virage au sol')
faits(J['train_freins'],[('commande','Commande'),('sens_de_rentree','Sens de rentrée'),('temps','Temps de manœuvre'),('vitesses','Vitesses'),('voyants','Voyants'),('alarme','Alarme'),('secours','Secours'),('braquage_roue_avant','Braquage de la roue avant'),('liaison_roue_avant','Liaison'),('virage_sans_frein','Virage sans frein'),('virage_avec_freins','Virage avec frein'),('freins','Freins'),('frein_de_parc','Frein de parc'),('pneus','Pneus'),('amortisseurs','Amortisseurs'),('assiette_au_sol','Assiette au sol'),('vitesse_sur_neige','Neige ou glace')])
titre('17. Vent de travers')
faits(J['vent_de_travers'],[('demontre','Démontré'),('majoration','Majoration'),('technique','Technique'),('au_sol','Au sol')])
titre('18. Procédures d\'un vol d\'essai')
table(['Phase','À faire','Source'],[[x['phase'],val(x),src(x)] for x in J['procedures']])
A('Couples utiles en vol manuel [E], à 1 000 ft et 6 579 lb : palier lisse 120 KIAS 25 %, 150 KIAS 33 %, 170 KIAS 43 % ; vent arrière train sorti et volets TO à 120 KIAS environ 40 à 50 % ; palier train et volets LDG à 90 KIAS environ 41 % ; plan de 3° à 85 KIAS environ 24 %. Le manuel recoupe 120 KIAS (p. 564) ; la presse recoupe 150 et 170 KIAS et le plan de descente ; les deux autres ne sont recoupés par rien.'); A('')
A('Effets sur le compensateur. '+J['effets_de_configuration']['manuel']['valeur'][0].upper()+J['effets_de_configuration']['manuel']['valeur'][1:]+'. Ce qu\'on sait : remise de gaz, lacet à gauche (p. 370) ; au sol très lent, le couple tourne l\'avion à gauche (p. 391) ; train presque sans effet, volets peu d\'effet [P] Collins 2006 ; avec les volets LDG et peu de puissance l\'avion pique du nez et se compense à cabrer [P] AOPA 2021 et 2022 ; environ 0,4 lb à tirer par nœud au-dessous de la vitesse compensée [O] AAIB p. 13.')
titre('19. Comportement mesuré et raconté')
A('Rapports officiels, sur TBM 700 (700 ch) :'); A('')
def valm(k):
    d=J['comportement_mesure'][k]
    return ' ; '.join(f'{a} KIAS, séparateur {"fermé" if s=="OFF" else "ouvert"} : {fr(t)} s' for a,s,t in d['valeur'])+' (de 0 à 100 %)' if k=='reprise_moteur' else (d['valeur'])
table(['Sujet','Résultat','Source'],[[n,valm(k)+(f'. {J["comportement_mesure"][k]["note"][0].upper()+J["comportement_mesure"][k]["note"][1:]}' if J['comportement_mesure'][k].get('note') else ''),src(J['comportement_mesure'][k])] for k,n in (('reprise_moteur','Reprise du moteur'),('roulis_bea','Taux de roulis'),('efforts_roulis_bea','Efforts en roulis'),('desequilibre_aaib','Déséquilibre de carburant'),('decrochages_aaib','Décrochages'),('remises_de_gaz_aaib','Remises de gaz'),('compensation_aaib','Compensation'),('couple_helice_bea','Couple de l\'hélice'),('perte_de_controle_bea','Perte de contrôle'),('couple_minimal_en_finale','Couple en finale'))])
A('Essais de presse et pilotes [P] :'); A('')
nomp=dict(commandes='Commandes',roulis='Roulis',stabilite='Stabilité',decollage='Décollage',configuration='Train, volets, puissance',decrochage='Décrochage',montee='Montée',palier='Palier',approche='Approche',arrondi='Arrondi et toucher',basse_vitesse='Basse vitesse',panne_simulee='Panne simulée',descente_rapide='Descente rapide')
table(['Sujet','Ce qui est rapporté','Source'],[[nomp[k] if i==0 else '',val(x)+(f' ({x["note"]})' if x.get('note') else ''),COURT[x['source']]] for k,l in J['presse'].items() for i,x in enumerate(l)])
titre('20. Règlement et tolérances')
faits(J['reglement'],[('vref','Approche'),('efforts_maximaux','Efforts maximaux'),('effort_au_facteur_de_charge','Effort par g'),('roulis_decollage','Roulis, décollage'),('roulis_approche','Roulis, approche'),('modes','Oscillations'),('alarme','Alarme'),('vent_de_travers','Vent de travers'),('acceleration','Reprise du moteur')])
X=J['simulateurs_part60']['monoturbine_generique']['valeur']
A('Plages officielles d\'un petit monomoteur à turbine générique, pour les entraîneurs de vol [O] 14 CFR 60 app. B, tableau B2D, p. 33-35 (ce ne sont pas des mesures du TBM) :'); A('')
table(['Essai','Plage'],[['Ralenti vers décollage ; décollage vers ralenti','4 à 8 s ; 3 à 7 s'],['Réduction au ralenti, avion compensé',X['reduction_au_ralenti']],['Pleine puissance, avion compensé',X['pleine_puissance']],['Volets sortis à mi-course',X['volets_a_mi_course']],['Train sorti',X['train_sorti']],['Longue oscillation','période 30 à 60 s'],['Roulis au tiers du débattement','4 à 25 °/s'],['Spirale',X['spirale']],['Quart du débattement de direction','3 à 6 °/s de lacet'],['Roulis hollandais, sans amortisseur',X['roulis_hollandais']],['Moitié du débattement de direction',X['derapage_a_mi_pedale']]])
titre('21. Valeurs déduites [E]')
X=J['deduits']; A(X['avertissement'][0].upper()+X['avertissement'][1:]+'.'); A('')
z=X['trainees_ajoutees']; q=X['polaire']
table(['Grandeur','Valeur','Étendue ou méthode'],[['CD0 (lisse)',fr(q['CD0'][0]),q['CD0'][1]],['k dans CD = CD0 + k CL²',fr(q['k'][0]),'facteur d\'Oswald '+fr(q['oswald'][0])+' ('+q['oswald'][1]+')'],['Traînée ajoutée, volets TO',fr(z['volets_TO'][0]),z['volets_TO'][1]],['Traînée ajoutée, train et volets LDG',fr(z['train_et_volets_LDG'][0]),z['train_et_volets_LDG'][1]],['dont train seul',fr(z['train_seul'][0]),z['train_seul'][1]],['Hélice en drapeau',fr(z['helice_en_drapeau'][0]),z['helice_en_drapeau'][1]],['CL maximal UP / TO / LDG',f'{fr(X["CL_max"]["UP"])} / {fr(X["CL_max"]["TO"])} / {fr(X["CL_max"]["LDG"])}','des vitesses de décrochage KCAS, 18,00 m²'],['Rendement d\'hélice en croisière','0,84 à 0,85','NASA CR-165768 : environ 0,85'],['Rendement en montée','0,81 à 0,82 à 170 KIAS ; 0,76 à 124 KIAS','ajustement sur les tableaux de montée'],['Pente de portance, avion','5,62 par radian (0,098 par degré)','géométrie ; PC-9/A 0,085, Beech 99 0,096 par degré'],['Finesse maximale, hélice neutre',fr(q['finesse_maximale_helice_neutre']),'pour CL '+fr(q['CL_de_finesse_maximale'])]])
c=X['controle_de_la_polaire']; A(f'Contrôle de la polaire : {c["montee"]["points"]} taux de montée du manuel retrouvés à {c["montee"]["ecart_moyen_ft_min"]} ft/min près en moyenne ({c["montee"]["ecart_max_ft_min"]} au plus) ; {c["vitesse_maximale"]["points"]} vitesses maximales à {fr(c["vitesse_maximale"]["ecart_moyen_kias"])} kt près en moyenne ({fr(c["vitesse_maximale"]["ecart_max_kias"])} au plus). Presse : {c["presse"]}.'); A('')
A('Traction de l\'hélice à 100 % de couple (N) :'); A('')
hl=X['helice']['lignes']; ks=[60,80,100,125,150,175,200,250,300]
table(['KTAS']+[str(k) for k in ks],[['niveau mer' if a==0 else fr(a)+' ft']+[fr(next(l[5] for l in hl if l[0]==a and l[1]==100 and l[2]==k)) for k in ks] for a in (0,10000,20000,28000)])
A(X['helice']['avertissement'][0].upper()+X['helice']['avertissement'][1:]+'.'); A('')
A('Couple nécessaire en palier lisse à 6 579 lb (% TRQ) :'); A('')
ks=[100,110,120,130,140,150,160,170,180,190,200,210,220,230,240]; pl=[b for b in X['palier_lisse']['cas'] if b['masse_lb']==6579]
table(['KIAS']+[str(k) for k in ks],[['niveau mer' if b['alt_ft']==0 else fr(b['alt_ft'])+' ft']+[next((fr(l[1]) for l in b['lignes'] if l[0]==k),'-') for k in ks] for b in pl])
A('Palier volets et train sortis, 1 000 ft, 6 579 lb (% TRQ ; entre parenthèses, fourchette due à la traînée du train) :'); A('')
for b in X['palier_volets_train']['cas']:
    if b['masse_lb']==6579: A(f'- volets {b["volets"]}, train {b["train"]} : '+' ; '.join(f'{l[0]} KIAS {l[1]}'+(f' ({l[2]}-{l[3]})' if l[2]!=l[3] else '') for l in b['lignes']))
A('')
A('Inerties (kg·m² ; entre parenthèses, slug·ft²). '+X['inerties']['avertissement'][0].upper()+X['inerties']['avertissement'][1:]+'.'); A('')
r=[['À vide, 2 170 kg']+[f'{fr(X["inerties"]["a_vide"][k])} ({fr(s)})' for k,s in zip(('Ixx','Iyy','Izz'),X['inerties']['a_vide']['slug_ft2'])]]
for c in X['inerties']['en_charge']: r.append([c['cas']]+[f'{fr(c[k])} ({fr(s)})' for k,s in zip(('Ixx','Iyy','Izz'),c['slug_ft2'])])
table(['Cas','Roulis Ixx','Tangage Iyy','Lacet Izz'],r)
A(f'Bornes à vide : Ixx {fr(X["inerties"]["a_vide"]["Ixx_bornes"][0])} à {fr(X["inerties"]["a_vide"]["Ixx_bornes"][1])} ; Iyy {fr(X["inerties"]["a_vide"]["Iyy_bornes"][0])} à {fr(X["inerties"]["a_vide"]["Iyy_bornes"][1])}. Méthode : rayons de giration du PC-9/A et addition des masses d\'équipement officielles du TBM 900.'); A('')
table(['Rayons de giration (m)','kx','ky','kz','Source'],[[c['avion'],fr(c['kx_m']),fr(c['ky_m']),fr(c['kz_m']),'[O] '+c['source']] for c in X['inerties']['avions_comparables']])
A('Dérivées, par radian [E] pour le TBM, [O] pour les autres :'); A('')
dv=X['derivees']['valeurs']; P9=J['avions_comparables']['PC9A']['lisse']; B9=J['avions_comparables']['Beech_99']['constructeur']; NV=J['avions_comparables']['Navion']['par_radian']
rd=lambda x: fr(round(x*57.2958,3 if abs(x)<.01 else 2))
table(['Dérivée','TBM 960 [E]','PC-9/A','Beech 99','Navion'],[['CL alpha',fr(dv['CLa_avion']),rd(P9['par_degre']['CN_alpha']),rd(B9['par_degre']['CL_alpha']),fr(NV['CL_alpha'])],['Cm alpha',f'{fr(dv["Cm_alpha_au_centrage_28pct"])} à 28 % ({fr(dv["Cm_alpha_bornes"][1])} à {fr(dv["Cm_alpha_bornes"][0])})',rd(P9['par_degre']['Cm_alpha']),rd(B9['par_degre']['Cm_alpha']),fr(NV['Cm_alpha'])],['Cm q',fr(dv['Cmq']),fr(P9['par_radian']['Cmq']),fr(B9['par_radian']['Cmq']),fr(NV['Cmq'])],['Cm profondeur',fr(dv['Cm_delta_profondeur']),rd(P9['par_degre']['Cm_delta_profondeur']),rd(B9['par_degre']['Cm_delta_profondeur']),'-'],['Cl p',fr(dv['Clp']),fr(P9['par_radian']['Clp']),fr(B9['par_radian']['Clp']),fr(NV['Clp'])],['Cl bêta','non estimé',rd(P9['par_degre']['Cl_beta']),rd(B9['par_degre']['Cl_beta']),fr(NV['Cl_beta'])],['Cn bêta',fr(dv['Cn_beta']),rd(P9['par_degre']['Cn_beta']),rd(B9['par_degre']['Cn_beta']),fr(NV['Cn_beta'])],['Cn r',fr(dv['Cnr']),fr(P9['par_radian']['Cnr']),fr(B9['par_radian']['Cnr']),fr(NV['Cnr'])],['Cn direction',fr(dv['Cn_delta_direction']),rd(P9['par_degre']['Cn_delta_direction']),rd(B9['par_degre']['Cn_delta_direction']),fr(NV['Cn_delta_direction'])]])
A(f'Les Cmq du Navion et du PC-9/A sont ceux des documents, avec leurs propres conventions. Point neutre du TBM estimé entre {dv["point_neutre_pct_corde"][0]} et {dv["point_neutre_pct_corde"][1]} % de corde.'); A('')
x=X['roulis']; A(f'Roulis, volant à fond [E] : Cl {fr(x["Cl_plein_braquage"]["valeur"])} ({fr(x["Cl_plein_braquage"]["bornes"][0])} à {fr(x["Cl_plein_braquage"]["bornes"][1])}, déduit de l\'essai de déséquilibre de l\'AAIB), pb/2V {fr(x["pb_sur_2V"])}.'); A('')
table(['Cas','Taux établi','Constante de temps','60° en'],[[f'{c["cas"]}, {c["kias"]} KIAS, {fr(c["alt_ft"])} ft',f'{c["taux_etabli_deg_s"]} °/s',f'{fr(c["constante_de_temps_s"])} s',f'{fr(c["temps_pour_60_deg_s"])} s'] for c in x['cas']])
table(['Oscillations [E]','Courte période','Phugoïde','Roulis hollandais'],[[f'{c["kias"]} KIAS, {fr(c["alt_ft"])} ft',f'{fr(c["courte_periode_puls_rad_s"])} rad/s, amortissement {fr(c["courte_periode_amortissement"])}',f'{c["phugoide_periode_s"]} s',f'{fr(c["roulis_hollandais_periode_s"])} s, amortissement {fr(c["roulis_hollandais_amortissement_sans_dihedre"])}'] for c in X['modes']['cas']])
A(X['modes']['avertissement'][0].upper()+X['modes']['avertissement'][1:]+'.')
titre('22. Contradictions relevées')
for x in J['contradictions'][1:]: A('- '+x[0].upper()+x[1:]+'.')
A('- Tableaux RCR et LRCR : voir la section 9.')
titre('23. Ce que je n\'ai pas trouvé ou pas vérifié')
for x in J['non_trouve']: A('- '+x[0].upper()+x[1:]+'.')
v=J['verifications']; A(''); A(f'Contrôles faits : {v["chaines_manuel"]+v["chaines_autres_documents"]} extraits recherchés par programme dans le texte des pages citées, {v["echecs"]} absent. {v["tableaux"][0].upper()+v["tableaux"][1:]}.')
titre('24. Sources')
for k,s in J['sources'].items():
    if k in ('aw3','pim850') or True: A(f'- {s["titre"]} : {s["lien"]}')
A(''); A('---')
titre('25 points de contrôle')
Q=J['points_de_controle']; A((Q['conditions_communes'][0].upper()+Q['conditions_communes'][1:]).replace('voir chargements_d_essai','chargements : section 2')+'.'); A('')
table(['N°','Essai','Condition','Valeur attendue','Tolérance','Source'],[[p['n'],p['theme'],p['condition'],p['valeur'],p['tolerance'],p['source']] for p in Q['points']])
A('Réglage conseillé, dans cet ordre : masses et centrage, puis 15 à 18 (portance), 11 à 13 (traînée et puissance), 8 à 10 (hélice en montée), 14 et 23 (faible couple), 19 (plané), 4, 5 et 25 (sol), enfin 6, 7, 21, 22 et 24 (comportement).')
md='\n'.join(L)
import re
md=re.sub(r'\n{3,}','\n\n',md)+'\n'
open(os.path.join(RAC,'donnees_vol.md'),'w',encoding='utf8',newline='\n').write(md)
print('contrôles',FX.COMPTE,'échecs',FX.ECHECS); print('json',os.path.getsize(fj),'octets ; md',len(md),'caractères,',md.count('\n'),'lignes')
