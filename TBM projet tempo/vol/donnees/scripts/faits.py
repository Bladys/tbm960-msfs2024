# Faits relevés dans le manuel et les documents officiels. Chaque fait porte sa page et des chaînes que le programme recherche
# lui-même dans le texte de cette page : tout échec est imprimé par ecrire.py.
import json,re,os
ICI=os.path.dirname(os.path.abspath(__file__)); RAC=os.path.dirname(ICI)
PIM={int(k):v for k,v in json.load(open(os.path.join(ICI,'pim_norm.json'),encoding='utf8')).items()}
PM=json.load(open(os.path.join(ICI,'pages_manuel.json'),encoding='utf8'))
def norm(s):
    for a,b in (('\u2013','-'),('\u2014','-'),('\u2212','-'),('\u00a0',' '),('\u2019',"'"),('\u00ad','')): s=s.replace(a,b)
    return re.sub(r'\s+',' ',s).lower()
PIMN={k:norm(v) for k,v in PIM.items()}
DOCS={ # clé : (fichier texte, titre, lien)
 'tcds':('web/tcds_a010_i20.txt','EASA, fiche de navigabilité TCDS A.010 (TBM 700), édition 22 du 24 avril 2026','https://www.easa.europa.eu/en/downloads/16508/en'),
 'tcds_moteur':('../../refs/tcds/im_e_008.txt','EASA, fiche de navigabilité moteur TCDS IM.E.008 (série PT6A-67, PT6E-66XT), édition 06 du 18 février 2022','copie locale : H:/TBM 980/TBM 960/TBM projet tempo/refs/tcds/im_e_008.pdf'),
 'h700':('web/tbm700ab.txt','Manuel du pilote TBM 700 A/B','https://www.caijets.com/wp-content/uploads/2022/01/TBM700A-BHandbook.pdf'),
 'pim850':('web/tbm850.txt','Pilot\'s Information Manual TBM 850','https://www.flythetbm.com/pims/pim_850.pdf'),
 'pim900':('web/tbm900.txt','Pilot\'s Information Manual TBM 900','https://www.tbm.aero/documents/file/30'),
 'bea':('web/bea_tbm700.txt','BEA, étude « Pertes de contrôle en approche sur monoturbopropulseur rapide », janvier 2013','https://bea.aero/fileadmin/uploads/tx_scalaetudessecurite/pertes.de.controle.sur.monoturbopropulseur.rapide_02.pdf'),
 'aaib':('web/aaib_n30lt.txt','AAIB Bulletin 5/2005, TBM 700 N30LT','https://assets.publishing.service.gov.uk/media/5422ecdd40f0b6134200012d/N30LT_5-05.pdf'),
 'cfr23':('web/cfr23_2011.txt','14 CFR Part 23, édition du 1er janvier 2011','https://www.govinfo.gov/content/pkg/CFR-2011-title14-vol1/pdf/CFR-2011-title14-vol1-part23.pdf'),
 'part60':('web/part60_appB.txt','14 CFR Part 60, appendice B (simulateurs d\'avion), édition du 1er janvier 2014','https://www.govinfo.gov/content/pkg/CFR-2014-title14-vol2/pdf/CFR-2014-title14-vol2-part60-appB.pdf'),
 'art1':('web/art_1.txt','M. Gerzanics, essai du TBM 940','https://tbm.aero/documents/file/52'),
 'art2':('web/art_2.txt','P. Collins, Flight International, essai du TBM 900 (2014)','https://www.tbm.aero/documents/file/71'),
 'art3':('web/art_3.txt','J. Callies, Flyer, essai du TBM 900','https://www.tbm.aero/documents/file/79'),
 'art4':('web/art_4.txt','F. George, Aviation Week, essai du TBM 900','https://tbm.aero/documents/file/81'),
 'fly2006':('web/doc104.txt','Flying, juin 2006, TBM 850','https://www.tbm.aero/documents/file/104'),
 'aopa2006':('web/doc105.txt','AOPA Pilot, juin 2006, TBM 850','https://www.tbm.aero/documents/file/105'),
 # articles lus en ligne, sans copie locale
 'collins2006':(None,'P. Collins, Flight International, essai du TBM 850 (2006)','https://flightglobal.com/flight-test-eads-tbm850-propelled-to-success/68323.article'),
 'aopa960':(None,'AOPA Pilot, juin 2022, TBM 960','https://www.aopa.org/news-and-media/all-news/2022/june/pilot/tbm-960-takes-off'),
 'aopa2021':(None,'AOPA Pilot, janvier 2021, technique de pilotage du TBM (profil SimCom)','https://www.aopa.org/news-and-media/all-news/2021/january/pilot/turbine-pilot-tbm-technique'),
 'aopa2014':(None,'AOPA Pilot, avril 2014, TBM 900','https://www.aopa.org/news-and-media/all-news/2014/april/pilot/1404p_t_tbm'),
 'aopa2012':(None,'AOPA Pilot, janvier 2012, TBM 850','https://www.aopa.org/news-and-media/all-news/2012/january/pilot/daher-socata-tbm-850-top-of-the-line-t-prop'),
 'pp':(None,'Plane & Pilot, TBM 900','https://planeandpilotmag.com/?p=14151'),
 'sliwa':(None,'S. Sliwa, notes de pilote de TBM','https://www.sliwa.com/?p=941'),
 'ain2006':(None,'AIN, 28 novembre 2006, un pilote d\'Airbus essaie le TBM 850','https://ainonline.com/aviation-news/business-aviation/2006-11-28/airbus-pilot-tests-tbm-850'),
 'aw3':(None,'Aviation Week, « Torque-Induced Stall », 3e partie','https://aviationweek.com/business-aviation/safety-ops-regulation/tbm-700-experiences-torque-induced-stall-part-3'),
 'pc9':(None,'DSTO-TR-0479 (DTIC ADA387483), Pilatus PC-9/A','https://archive.org/download/DTIC_ADA387483/DTIC_ADA387483.pdf'),
 'be99':(None,'NASA TM-72863, Beech 99','https://ntrs.nasa.gov/citations/19790011963'),
 'navion':(None,'NASA CR-96008, Navion','https://jsbsim.sourceforge.net/NASA_CR-96008.pdf'),
 'cr165768':(None,'NASA CR-165768, avion d\'affaires à une turbine PT6A','https://ntrs.nasa.gov/citations/19810022642'),
 'cfr33':(None,'14 CFR 33.73','https://www.law.cornell.edu/cfr/text/14/33.73'),
}
_cache={}
def _pagesdoc(k):
    if k not in _cache:
        t=open(os.path.join(RAC,DOCS[k][0]),encoding='utf8',errors='replace').read(); d={}
        m=list(re.finditer(r'(?m)^=== ?(?:page |p)(\d+).*$',t))
        for i,x in enumerate(m): d[int(x.group(1))]=norm(t[x.end():m[i+1].start() if i+1<len(m) else len(t)])
        _cache[k]=d
    return _cache[k]
ECHECS=[]; COMPTE={'pim':0,'docs':0}
def o(valeur,unite,page,*cherche,note=None,etiquette='O'):
    pages=list(page) if isinstance(page,(list,tuple)) else [page]
    t=' '.join(PIMN[p] for p in pages)
    for c in cherche:
        COMPTE['pim']+=1
        if norm(c) not in t: ECHECS.append(('PIM',pages,c))
    if not cherche: ECHECS.append(('PIM sans contrôle',pages,str(valeur)[:60]))
    d=dict(valeur=valeur,unite=unite,etiquette=etiquette,page_pdf=pages[0] if len(pages)==1 else pages,page_manuel=PM[str(pages[0])]['manuel'],section=PM[str(pages[0])]['section'])
    if note: d['note']=note
    return d
def w(valeur,unite,doc,page,*cherche,note=None,etiquette='O'):
    pages=list(page) if isinstance(page,(list,tuple)) else [page]
    if DOCS[doc][0]:
        P=_pagesdoc(doc); t=' '.join(P.get(p,'') for p in pages if p)
        for c in cherche:
            COMPTE['docs']+=1
            if norm(c) not in t: ECHECS.append((doc,pages,c))
        if not cherche: ECHECS.append((doc+' sans contrôle',pages,str(valeur)[:60]))
    d=dict(valeur=valeur,unite=unite,etiquette=etiquette,source=doc,page_pdf=(pages[0] if len(pages)==1 else pages) if page else None)
    if note: d['note']=note
    return d
def e(valeur,unite,methode): return dict(valeur=valeur,unite=unite,etiquette='E',methode=methode)
def m(valeur,unite,page,methode):
    return dict(valeur=valeur,unite=unite,etiquette='M',page_pdf=page,page_manuel=PM[str(page if not isinstance(page,(list,tuple)) else page[0])]['manuel'],section=PM[str(page if not isinstance(page,(list,tuple)) else page[0])]['section'],methode=methode)

F={}
# ---------------------------------------------------------------- repères
F['reperes']=dict(
 reference_des_bras=o('plan fictif à 3,000 m (118,1 in) en avant de la face avant de la cloison pare-feu','m',48,'118.1 in (3 m) in front of the firewall front face'),
 centrage_en_pourcent=o('CG % = (bras en m - 4,392) / 1,51 x 100','% de corde',590,'4.392','1.51'),
 helice=w(1.095,'m (bras de l\'hélice sur le TBM 900)','pim900',708,'1.095'),
 conversion=e('bras du manuel = distance depuis l\'origine des cfg : longitudinal (pieds) = - bras / 0,3048 ; a (pouces, repère H) = (1,10 - bras) / 0,0254','pied, pouce','le plan des pales (a = 0) est à 1,095 m de la référence du manuel sur le TBM 900 ; le décalage de 1,10 m employé pour accrocher les modèles met donc l\'origine des cfg sur la référence du manuel, à 5 mm près'))
# ---------------------------------------------------------------- masses
F['masses_centrage']=dict(
 masse_a_vide_standard=o([4784,2170],'lb, kg',16,'4,784 lbs (2,170 kg)'),
 charge_utile_maximale=o([2831,1284],'lb, kg',16,'2,831 lbs (1,284 kg)'),
 masse_maximale_au_parking=o('7 430 à 7 650 lb (3 370 à 3 470 kg) selon le centrage','',46,'7,430 lbs to 7,650 lbs','3,370 kg to 3,470 kg'),
 masse_maximale_au_decollage=o('3 354 kg (7 394 lb) à 23,8 % ; croît linéairement jusqu\'à 3 454 kg (7 615 lb) à 34,4 % ; 3 454 kg de 34,4 à 34,7 % ; exemple 3 394 kg à 28 %','',46,'3,454 kg is valid only for C.G. between 34.4% and 34.7%','3,354 kg is valid only for C.G. at 23.8%','MTOW = 3,394 kg for C.G. at 28%'),
 masse_maximale_a_l_atterrissage=o([7110,3225],'lb, kg',46,'7,110 lbs Maximum Landing Weight (MLW) (3,225 kg)'),
 masse_maximale_sans_carburant=o([6252,2836],'lb, kg',46,'6,252 lbs Maximum Zero Fuel Weight (MZFW) (2,836 kg)'),
 charge_alaire=o([39.3,191.9],'lb/ft², kg/m²',17,'39.3 lbs/ft2 (191.9 kg/m2)'),
 charge_au_cheval=o([8.5,3.86],'lb/SHP, kg/SHP',17,'8.5 lbs/SHP (3.86 kg/SHP)'),
 bagages=o('soute avant 50 kg ; arrière 100 kg (6 places) ou 180 kg (4 places)','kg',46,'110 lbs (50 kg)','220 lbs (100 kg)','396 lbs (180 kg)'),
 limite_avant=o([[2000,4.604,14.0],[2835,4.664,18.0],[2984,4.707,20.85],[3186,4.752,23.8],[3354,4.752,23.8],[3454,4.912,34.4]],'[kg, m, % corde], segments de droite',47,'(4.604 m) aft of datum at 4,409 lbs (2,000 kg) or less (14% of MAC)','(4.664 m) aft of datum at 6,250 lbs (2,835 kg) (18% of MAC)','(4.707 m) aft of datum at 6,579 lbs (2,984 kg) (20.85% of MAC)','(4.752 m) aft of datum at 7,024 lbs (3,186 kg) (23.8% of MAC)','(4.752 m) aft of datum at 7,394 lbs (3,354 kg) (23.8% of MAC)','(4.912 m) aft of datum at 7,615 lbs (3,454 kg) (34.4% of MAC)'),
 limite_arriere=o([[3169,4.928,35.5],[3354,4.921,35.0],[3454,4.916,34.7]],'[kg, m, % corde] ; 4,928 m au-dessous de 3 169 kg',47,'(4.916 m) aft of datum at 7,615 lbs (3,454 kg) (34.7% of MAC)','(4.921 m) aft of datum at 7,394 lbs (3,354 kg) (35% of MAC)','(4.928 m) aft of datum at 6,986 lbs (3,169 kg) (35.5% of MAC)'),
 carburant_et_centrage=o('la consommation recule le centre de gravité (à surveiller si centrage de 28 à 34,7 % au décollage)','',49,'between 28% and 34.7% at takeoff, fuel consumption during flight will move the C.G. rearwards'),
 bras_de_chargement=o(dict(soute_avant=3.250,sieges_avant=4.534,sieges_intermediaires=5.710,sieges_ou_fret_arriere=6.785,soute_arriere=7.695,carburant=4.820),'m',591,'< 50 kg) 0 3.250','4.534','5.710','6.785','7.695','915 4.820'),
 exemple_a_vide=o([2170,4.727,22.2],'kg, m, % corde',590,'2,170 kg','4.727 m','22.2%'),
 huile_et_inutilisable=o(dict(huile_kg=11.2,huile_bras_m=2.090,carburant_inutilisable_kg=27.2,carburant_inutilisable_bras_m=4.700),'kg, m',584,'11.2','2.090','27.2','4.700',note='exemple de pesée'),
 bras_roues=w(dict(roue_avant=2.275,roues_principales=5.190),'m','pim900',[692,693],'2.275','5.190',note='liste d\'équipements du TBM 900 ; l\'écart de 2,915 m retrouve l\'empattement du TBM 960 (2,914 m)'),
)
F['carburant']=dict(
 total=o([301,1140],'USG, l',41,'301 USG (1,140 liters)'), utilisable=o([292,1106],'USG, l',41,'292 USG (1,106 liters)'), inutilisable=o([9,34],'USG, l',41,'Unusable fuel: 9 USG (34 liters)'),
 par_reservoir=o([150.5,570],'USG, l',41,'150.5 USG (570 liters) each'), utilisable_par_reservoir=o([146,553],'USG, l',782,'553L','146'),
 desequilibre_maximal=o([15,57],'USG, l',41,'Maximum fuel imbalance: 15 USG (57 liters)'), alarme_bas_niveau=o([9,34],'USG, l, par réservoir',785,'approximately 9 USG (34 liters)'),
 permutation_automatique=o('en vol toutes les 5 min ; au sol, ou quand les deux réservoirs sont bas, toutes les 1 min 15 s','',783,'the tank is changed every 1 minute and 15 seconds','the tank is changed every five minutes'),
 densite=m([0.803,3.04,6.70],'kg/l, kg/USG, lb/USG',587,'rapport des échelles kg, litres, lb et USG de l\'abaque de centrage (figure 6.4.3), mesuré sur les coordonnées des graduations du PDF ; la densité n\'est pas écrite en toutes lettres'))
# ---------------------------------------------------------------- dimensions
F['dimensions_geometrie']=dict(
 longueur=o(10.736,'m',12,'10.736 m'), hauteur=o(4.355,'m',12,'4.355'), envergure=o(12.833,'m, avec winglets',13,'12.833 m'), envergure_empennage=o(4.988,'m',13,'4.988 m'),
 empattement=o(2.914,'m',12,'2.914 m'), voie=o(3.874,'m',12,'3.874 m'), garde_helice_minimale=o([0.207,8.15],'m, in',12,'0.207','8.15'),
 surface_alaire=w(18.00,'m²','tcds',13,'18'),
 voilure=w(dict(corde_emplanture_m=1.765,y_emplanture_m=0.650,corde_extremite_m=1.120,corde_moyenne_m=1.510,y_corde_moyenne_m=2.793,calage_deg=2.0,fleche_au_quart_deg=0.0,diedre_deg=6.5,allongement=8.216,effilement=0.608,vrillage_deg=0.0,profils='RA 16-43 à l\'emplanture, RA 13.3-43 à l\'extrémité'),'','h700',399,'1.765','0.650','1.120','1.510','2.793','6.5','8.216','0.608','ra 16--43','ra 13.3--43',note='TBM 700 A/B ; mêmes nombres dans le manuel du TBM 850 (pages 533 et 536 du PDF). Le TBM 960 garde la surface de 18,00 m²'),
 empennage_horizontal=w(dict(surface_m2=4.879,envergure_m=4.988,corde_emplanture_m=1.186,corde_extremite_m=0.795,corde_moyenne_m=0.995,y_corde_moyenne_m=1.147,diedre_deg=6.5,calage_deg=0.5,allongement=5.034,profondeur_m2=2.022,tab_m2=0.322,profil='NACA 64(2)-A415 modifié'),'','h700',402,'4.879','4.988','1.186','0.795','0.995','1.147','5.034','2.022','0.322'),
 derive=w(dict(surface_m2=3.092,corde_emplanture_m=2.120,corde_extremite_m=0.775,corde_moyenne_m=1.551,allongement=1.481,fleche_bord_attaque_deg=45,direction_m2=1.103,tab_m2=0.126,profil='NACA 63(1)-A012 modifié'),'','h700',402,'3.092','2.120','0.775','1.551','1.481','1.103','0.126',note='TBM 700 ; la dérive du TBM 900 et des suivants a une arête dorsale agrandie, dont la surface n\'est pas publiée'),
 gouvernes_de_voilure=w(dict(ailerons_m2=0.897,tab_aileron_m2=0.072,spoilers_m2=0.167,volets_m2=3.780),'m²','h700',399,'0.897','0.072','0.167','3.780'))
# ---------------------------------------------------------------- vitesses
F['vitesses_limites']=dict(
 VMO=o([271,266],'KCAS, KIAS',38,'Maximum operating speed 271 266'), VA=o([160,158],'KCAS, KIAS',38,'Maneuvering speed 160 158'),
 VFE_LDG=o([120,122],'KCAS, KIAS',38,'Landing configuration 120 122'), VFE_TO=o([180,178],'KCAS, KIAS',38,'Takeoff configuration 180 178'),
 VLO_sortie=o([180,178],'KCAS, KIAS',38,'Extension 180 178'), VLO_rentree=o([151,150],'KCAS, KIAS',38,'Retraction 151 150'), VLO_secours=o([151,150],'KCAS, KIAS',38,'Emergency extension 151 150'), VLE=o([180,178],'KCAS, KIAS',38,'VLE 180 178'),
 arcs_du_badin=o('rouge au-dessous de 65 ; blanc épais 65-81 ; blanc fin et vert fin 81-122 ; vert épais 122-266 ; barre rouge et blanche au-dessus de 266','KIAS',68,'Below 65','65 - 81','81 - 122','122 - 266','Above 266'),
 plafond=o([31000,9449],'ft, m',63,'31,000 ft (9,449 m)'), pression_differentielle=o(6.2,'psi',63,'6.2 psi'),
 facteurs_de_charge=o('volets rentrés -1,5/+3,8 g au-dessous de 6 579 lb, -1,5/+3,5 g au-dessus ; volets sortis 0/+2,0 g ; facteurs de charge négatifs volontaires interdits ; inclinaison 60° au plus ; vrilles interdites','g',50,'-1.5 < n < +3.8 g','-1.5 < n < +3.5 g','< +2.0 g','no more than 60°','spins, are not approved'),
 temperatures=o('démarrage et décollage de -40 °C à ISA+37 °C (0 à 8 000 ft) ; en vol ISA+30 °C au-dessus de 8 000 ft','°C',50,'-40 °C','ISA + 37 °C','ISA + 30 °C'))
F['vitesses_normales']=dict(
 VR=o(90,'KIAS, volets TO, 7 615 lb',284,'Flaps TO 90'), VY=o(124,'KIAS, lisse',284,'Landing gear and flaps UP 124'), VX=o(100,'KIAS, lisse',284,'Landing gear and flaps UP 100'),
 approche=o(85,'KIAS, volets LDG, 7 110 lb',284,'Approach airspeed Flaps LDG 85'), plane=o(120,'KIAS, lisse (finesse maximale)',284,'Glide airspeed (maximum L/D ratio) Landing gear and flaps UP 120'),
 montee=o('124 KIAS, ou 170 KIAS puis M 0,40','KIAS',358,'124 KIAS or 170 KIAS / M 0.40'),
 retrait_des_volets=o('au-dessus de 115 ; pas avant 500 ft sol en montée initiale à VX (100)','KIAS',354,'before 500 ft AGL','above 115 KIAS'),
 panne_moteur_apres_decollage=o('UP 105 à 178 ; TO 100 à 178 ; LDG 85 à 122','KIAS',110,'105 < KIAS < 178','100 < KIAS < 178','85 < KIAS < 122'),
 volets_bloques=o('entre UP et TO : approche 105 KIAS, distance +60 % ; au-delà de TO : 100 KIAS, +50 %','KIAS',208,'105 KIAS of approach airspeed','increased by 60%','100 KIAS of approach airspeed','increased by 50%'),
 sans_profondeur=o('volets LDG, 95 KIAS, pente douce d\'environ 300 ft/min au compensateur manuel','KIAS',218,'Maintain 95 KIAS','300 ft/min'),
 givre_minimales=o('UP 130/135, TO 110/115, LDG 90/95 (au-dessous / au-dessus de 6 579 lb)','KIAS',383,'130 KIAS 135 KIAS','110 KIAS 115 KIAS','90 KIAS 95 KIAS'),
 givre_effets=o('décrochage jusqu\'à +20 (UP), +15 (TO), +10 (LDG) KIAS ; vario -10 % ; croisière -10 % ; atterrissage à 90 KIAS : +20 % de distance','',384,'FLAPS UP 20 KIAS','FLAPS TO 15 KIAS','FLAPS LDG 10 KIAS','decreased by 10%','increases landing distance by 20%'))
VR_MASSE=[(4863,73),(4998,74),(5134,75),(5271,76),(5419,77),(5553,78),(5696,79),(5841,80),(5987,81),(6137,82),(6287,83),(6441,84),(6595,85),(6751,86),(6910,87),(7068,88),(7229,89),(7394,90),(7615,90)]
F['VR_selon_masse']=dict(m(None,'lb, KIAS',351,'graduations de la double échelle du manuel lues sur les coordonnées du dessin vectoriel ; les tableaux de décollage impriment 77, 85, 90 et 90 KIAS pour 5 512, 6 579, 7 394 et 7 615 lb'),colonnes=['masse_lb','vr_kias'],lignes=[list(x) for x in VR_MASSE]); del F['VR_selon_masse']['valeur']
ETAL={'UP':[[125,128],[150,154],[175,179],[200,205],[225,230],[250,255],[266,271]],'TO, train sorti':[[70,69],[80,80],[90,90],[100,101],[120,121],[140,141],[160,162]],'LDG, train sorti':[[60,58],[70,68],[80,78],[90,88],[100,98],[110,108],[120,118]]}
F['etalonnage_badin']=o(ETAL,'[KIAS, KCAS]',416,'125 128 70 69 60 58','150 154 80 80 70 68','175 179 90 90 80 78','200 205 100 101 90 88','225 230 120 121 100 98','250 255 140 141 110 108','266 271 160 162 120 118')
# ---------------------------------------------------------------- décrochage
DEC=[ # masse lb, kg, conf, [KIAS,KCAS] à 0,30,45,60 degrés
 (4850,2200,'UP, train rentré',[65,66,70,71,78,79,91,93]),(4850,2200,'TO, train sorti',[62,63,67,68,73,75,87,89]),(4850,2200,'LDG, train sorti',[53,53,57,57,63,63,75,75]),
 (5512,2500,'UP, train rentré',[70,71,75,76,82,84,98,100]),(5512,2500,'TO, train sorti',[66,67,71,72,78,80,93,95]),(5512,2500,'LDG, train sorti',[57,57,61,61,68,68,81,81]),
 (6579,2984,'UP, train rentré',[75,76,80,82,88,90,105,107]),(6579,2984,'TO, train sorti',[71,72,75,77,84,86,100,102]),(6579,2984,'LDG, train sorti',[61,61,66,66,73,73,86,86]),
 (7394,3354,'UP, train rentré',[81,83,88,89,97,99,117,119]),(7394,3354,'TO, train sorti',[77,77,81,83,91,92,108,109]),(7394,3354,'LDG, train sorti',[65,65,69,70,76,77,92,92])]
_txt=PIMN[422]
for a,b,c,v in DEC: # contrôle : la ligne imprimée intercale les MPH ; on vérifie chaque couple KIAS KCAS dans l'ordre
    COMPTE['pim']+=1
    if not re.search(r' '.join(r'%d %d \d+'%(v[i],v[i+1]) for i in range(0,8,2)),_txt): ECHECS.append(('PIM décrochage',[422],str((a,c,v))))
F['decrochage']=dict(o(None,'KIAS, KCAS',422,'IDLE 0° 30° 45° 60°',note='moteur au ralenti ; mêmes vitesses de 7 394 à 7 615 lb, car le centrage recule en même temps'),colonnes=['masse_lb','masse_kg','volets et train','0° KIAS','0° KCAS','30° KIAS','30° KCAS','45° KIAS','45° KCAS','60° KIAS','60° KCAS'],lignes=[[a,b,c]+v for a,b,c,v in DEC]); del F['decrochage']['valeur']
F['alarme_de_decrochage']=o('voix et vibreur de manche, au plus tard 5 kt au-dessus du décrochage dans toutes les configurations','kt',868,'no later than 5 knots above the stall','vibrates through the stick shaker')
F['vrille_sortie']=o('ralenti, ailerons au neutre, direction à fond contre la vrille, profondeur au neutre, volets UP','',175,'Fully opposed to the spin','Voluntary spins are prohibited')
# ---------------------------------------------------------------- moteur
F['moteur']=dict(
 type=o('Pratt & Whitney Canada PT6E-66XT, turbine libre, 4 étages axiaux + 1 centrifuge, 1 étage de générateur de gaz + 2 étages de puissance, FADEC à deux voies','',14,'PT6E-66XT','four axial stages, one centrifugal stage','one gas generator turbine stage, two power turbine stages','Full Authority Digital Engine'),
 puissance_100pct=o([895,667],'SHP, kW à 1 925 tr/min = 100 % TRQ',14,'895 SHP (667 kW) at 1,925 RPM'),
 couple_100pct=e(3309,'N·m sur l\'arbre d\'hélice','667 kW / (1 925 x 2 pi / 60)'),
 couple_limite=o('103 % à 1 925 tr/min ; de 103 à 118 % pendant 20 s au plus','% TRQ',40,'103% at Np = 1,925 RPM','103% < TRQ ≤ 118% acceptable for maximum 20 seconds'),
 couple_certifie_moteur=w([3417,3890],'N·m (continu, 20 s)','tcds_moteur',12,'3417','3890'),
 regime_generateur=o('104 % ; de 104 à 104,3 % pendant 20 s ; arc vert 90 à 104 % ; chiffres verts dès 50,7 %','% Ng',[40,69,71],'104% ≤ Ng ≤ 104.3% acceptable for maximum 20 seconds','90 to 104%','50.7% ≤ Ng < 104%'),
 regime_100pct_turbines=w('N1 max 39 000 tr/min ; N2 100 % = 2 000 tr/min à l\'hélice (29 843 à la turbine) ; transitoire 2 200','tr/min','tcds_moteur',11,'pt6e-66xt 39,000 39,079 * 2000 (100%) 2200 (110%)','29,843 rpm'),
 itt_en_marche=o('850 °C continu ; 850 à 900 °C pendant 20 s ; en utilisation normale le FADEC reste sous 840 °C','°C',40,'Maximum continuous: 850 °C','850 °C < ITT ≤ 900 °C acceptable for maximum 20 seconds','maintain ITT below 840 °C'),
 itt_au_demarrage=o('850 °C ; 850 à 900 pendant 20 s ; 900 à 1 000 pendant 5 s ; abandon automatique au-dessus de 945 °C','°C',[40,335],'900 °C < ITT ≤ 1,000 °C acceptable for maximum 5 seconds','ITT exceeds 945 °C'),
 huile=o('100 à 135 psi ; minimum 60 (40 pendant 20 s) ; maximum 135 (175 pendant 20 s) ; 60 à 100 psi seulement en secours, à 45 % de couple au plus ; 0 à 104 °C, 110 °C pendant 10 min ; 0 °C au moins pour décoller','psi, °C',41,'Minimum: 60 psi','down to 40 psi','up to 175 psi','not exceeding 45% torque','Maximum oil temperature: 104 °C','up to 110 °C','Minimum oil temperature for takeoff: 0 °C'),
 ralenti_sol=o('Ng ≈ 58,5 % en atmosphère standard au niveau de la mer ; 55 à 63 % selon les conditions','% Ng',336,'Ng ≈ 58.5%','between 55% and 63%'),
 ralentis_sol_et_vol=o('deux ralentis : en vol, Ng et pas d\'hélice propres au ralenti vol ; au sol, Ng réduit ; le passage se fait au toucher des roues','',[745,746,369],'flight IDLE setting with dedicated Ng','ground IDLE setting with reduced Ng','Idle power switches from flight IDLE to ground IDLE',note='valeurs de Ng, de couple et de régime d\'hélice au ralenti vol non publiées'),
 ralenti_et_roulage=o('le ralenti sol ne suffit pas pour rouler : il faut un peu de puissance','',347,'Ground IDLE is not powerful enough to taxi'),
 lois_de_manette=o('réponse linéaire en vol ; non linéaire au sol, plus fine près du ralenti','',745,'in flight, the power response is linear','on ground, the power response to the THROTTLE movement is non-linear'),
 regulation=o('le FADEC tient le couple au régime de référence de l\'hélice ; il tient Ng au ralenti, pendant les accélérations et décélérations, en inversion et en mode dégradé','',741,'engine torque (TRQ) at reference propeller speed','Ng at idle, during engine accelerations/decelerations, in reverse range or in degraded mode'),
 mode_degrade=o('manette : pas plus vite que 10 s entre ralenti et maximum','s',115,'No faster than 10 seconds between IDLE and maximum power positions'),
 np_2000=o('en cas de dépassement de couple ou de panne, hélice à 2 000 tr/min et couple disponible limité à environ 96 %','',[198,745],'at 2,000 RPM and maximum torque is reduced to around 96%','reduced to 96%'),
 arret=o('refroidissement 2 min au ralenti (Ng jamais au-dessus de 70 %, sans inversion)','',374,'two minutes minimum cool down','Ng never exceeds 70% and reverse is not used'),
 demarreur=o('80 s au plus en automatique, 30 s en ventilation manuelle ; attendre 1, 5 puis 30 min entre les essais','',44,'80 seconds','30 seconds','wait for 1 minute','wait for 5 minutes','wait for 30 minutes'),
 separateur=o('volets d\'entrée d\'air : environ 40 s de course ; le couple disponible peut baisser','s',[760,350],'Full deflection takes about 40 seconds','maximum available TRQ being lower than 100%'),
 masse_et_taille=w('sec 241,8 kg ; longueur 1 726,8 mm ; diamètre 481,8 mm','','tcds_moteur',7,'241','1726','481'),
 temps_d_acceleration=dict(valeur='non publié pour le TBM 960',unite='',etiquette='O',voir='comportement_mesure.reprise_moteur (PT6A-64 : 3,0 à 3,9 s de 0 à 100 %) et reglement.acceleration (5 s au plus)'))
F['helice']=dict(
 modele=o('Hartzell 5D31-NK366B1 / 86DB01B, 5 pales, diamètre 91 in (2,311 m), sens horaire vue du pilote','',14,'5D31-NK366B1 / 86DB01B','91 in (2.311 m)'),
 sens=w('sens horaire, vue dans le sens du vol','','tcds',15,'clockwise'),
 calages=o(dict(petit_pas=19.5,drapeau=86.1,inversion=-9.3),'degrés à 30 in du centre',14,'Low pitch: 19.5°','Feathering: 86.1°','Maximum reverse: - 9.3°'),
 regime=o('1 925 tr/min, -20/+30','tr/min',40,'1,925 RPM -20/+30 RPM'),
 couleurs_du_regime=o('blanc < 1 905 ; vert 1 905 à 1 955 ; blanc jusqu\'à 2 030 ; jaune 2 030 à 2 100 (moins de 20 s) ; rouge à partir de 2 100','tr/min',71,'< 1,905 None White','1,905 ≤ Np ≤ 1,955','≥ 2,100 None'),
 loi_de_pas=o('en vol, régime constant ; au sol ou en descente, si la puissance ne suffit pas, le calage suit la position de la manette ; la pression d\'huile pousse vers le petit pas, les masselottes vers le drapeau','',762,'govern propeller at nominal speed','resultant from the THROTTLE position','counterweights drives blades toward high pitch'),
 inversion=o('gâchette levée et manette en arrière ; le FADEC limite la puissance et le régime à 1 900 tr/min ; permise dès le toucher, pas au-dessous de 40 KIAS','',[746,763,369],'pull up the trigger and move the THROTTLE rearward','propeller speed at 1,900 RPM','Do not use reverse below 40 KIAS','as soon as the wheels touch'),
 drapeau=o('hélice en drapeau au démarrage jusqu\'à la pression d\'huile ; drapeau commandé au sol par GND FEATHER (au sol et manette au ralenti depuis 5 s) ; drapeau automatique à l\'arrêt en vol','',[763,764,765],'During engine start, the propeller is feathered until sufficient engine oil pressure','for at least 5 seconds','commands propeller feathering'),
 garde_au_sol=o([0.207,8.15],'m, in au minimum',12,'0.207','8.15'))
# ---------------------------------------------------------------- démarrage
F['demarrage']=dict(conditions=o('frein de parc serré, train DN, volets UP, réservoir le plus plein, batterie au-dessus de 24,5 V (ou groupe à 28 V ± 0,5)','',[330,332],'Check > 24.5 Volts','28 Volts ± 0.5 Volt','Fullest tank','FLAPS lever','PARK BRAKE'),
 etapes=[
  o('SOURCE sur BATT (ou GPU) ; tension au-dessus de 24,5 V ; GENERATOR sur MAIN','',330,'BATT (battery start) or GPU (GPU start)','GENERATOR selector'),
  o('TEST (voyants, son, vibreur) ; DE-ICE SYSTEM AUTO ; INERT SEP OFF ; BLEED OFF ; GND FEATHER OFF ; FUEL SEL sur MAN','',331,'Audio / lights / stick shaker','INERT SEP switch','BLEED switch','GND FEATHER switch','FUEL SEL pushbutton'),
  o('réservoir le plus plein ; volets UP ; frein de parc serré (appuyer sur les pédales, puis tourner le bouton à droite)','',332,'Fullest tank','press on brake pedals before turning brake selector to the right'),
  o('STROBE ON ; DISPLAY BACKUP ; THROTTLE IDLE ; IGNITION AUTO ; ENGINE MODE RUN ; AUX BP AUTO (AUX BP ON s\'affiche, FUEL PRESS s\'éteint) ; dégager l\'hélice','',334,'STROBE switch','DISPLAY BACKUP button','ENGINE MODE switch','AUX BP switch','FUEL PRESS','Propeller area'),
  o('STARTER ON pendant 2 s puis relâcher : la suite est automatique','',334,'2 seconds, then release'),
  o('à Ng > 8 % : allumage, puis carburant ; surveiller ITT, Ng, huile','',335,'When Ng > 8%','introduces fuel following ignitor excitation'),
  o('à Ng > 45 % : démarreur et pompe auxiliaire coupés ; à Ng > 55 % : allumage coupé','',336,'When Ng > 45%','When Ng > 55%'),
  o('ralenti sol établi, Ng ≈ 58,5 % ; garder THROTTLE IDLE pendant 2 minutes','',[336,341],'Ng ≈ 58.5%','For 2 minutes'),
  o('FUEL SEL AUTO ; AP/TRIMS ON ; essai de génératrice ; puis INERT SEP ON, essai des gouvernes et des compensateurs avant de rouler','',[341,344,345],'FUEL SEL pushbutton','AP/TRIMS switch','INERT SEP switch','Flight controls')],
 abandon=o('automatique si pas d\'allumage 13 s après l\'injection, si Ng ne monte pas ou si ITT dépasse 945 °C ; par le pilote (STARTER ABORT 2 s) si ITT dépasse 850 °C ; ventilation automatique de 30 s','',335,'within 13 seconds','ITT exceeds 945 °C','If ITT > 850 °C','dry motoring run for 30 seconds'),
 arret=o('frein de parc ; ralenti 2 min ; ENGINE MODE OFF ; éventuelle ventilation de 15 s ; sélecteur de réservoir OFF ; INERT SEP OFF ; AUX BP OFF ; GENERATOR OFF ; SOURCE OFF','',[375,376],'Verify 2 min cool down','ENGINE MODE switch','15-second dry motoring','FUEL TANK SELECTOR','GENERATOR selector','SOURCE selector'))
# ---------------------------------------------------------------- volets, gouvernes
F['volets']=dict(
 positions=o(dict(UP=0,TO=10,LDG=34),'degrés',612,'(0°, 10°, 34°)'),
 type=o('volets à fente de grande envergure, un seul point de rotation, vérins à vis, un moteur électrique ; arrêt automatique en cas de dissymétrie','',612,'large span slotted flaps with a single rotation point','screw jacks linked to an electric motor','deflection dissymmetry'),
 vitesses=o('TO au-dessous de 178 ; LDG au-dessous de 122','KIAS',[367,368],'Airspeed < 178 KIAS','below 122 KIAS'),
 temps=dict(valeur='non publié',unite='s',etiquette='O',note='le manuel dit seulement que la course est lente (page 405 du PDF, 4.5) ; aucune durée dans les manuels TBM 700, 850 et 900 non plus'),
 lenteur=o('course lente, sans effet notable sur l\'atterrissage si on rentre les volets après le toucher','',405,'Flaps travel is slow'))
F['gouvernes']=dict(
 profondeur=w('30° ±1,5 vers le haut ; 10° ±1 vers le bas','degrés','tcds',18,'nose-up attitude: 30° ± 1.5° nose-down attitude: 10° ± 1°'),
 tab_de_profondeur=w('profondeur à 0° : 15° ±1 à cabrer ; 20° ±1 à piquer','degrés','tcds',18,'nose-up attitude: 15° ± 1° nose-down attitude: 20° ± 1°',note='le tab est aussi un anti-tab automatique, rapport d\'environ 0,3 (manuel, page 701)'),
 ailerons=w('15° ±1 vers le haut ; 20° ±1 vers le bas','degrés','tcds',18,'up 15° ± 1° down 20° ± 1°'),
 spoilers=w('58° +2/-3 vers le haut','degrés','tcds',18,'up 58° + 2° / - 3°',note='la fiche ajoute « Down 20.5° +1/-5 », dont le sens n\'est pas clair : le manuel dit que le spoiler reste dans le profil quand l\'aileron s\'abaisse (page 692)'),
 tab_d_aileron=w('±14° ±1, sur l\'aileron gauche, électrique','degrés','tcds',18,'aileron tab up 14° ± 1° down 14° ± 1°'),
 direction=w('26° ±1 virage à gauche ; 35° ±1,5 virage à droite','degrés','tcds',19,'left turn 26° ± 1° right turn 35° ± 1.5°'),
 tab_de_direction=w('13,5° ±1 à gauche ; 9,5° ±1 à droite','degrés','tcds',19,'left turn 13.5° ± 1° right turn 9.5° ± 1°'),
 liaison_roulis_lacet=o('ressort entre direction et gauchissement : le volant bouge en roulis avec les pédales, et inversement','',[692,347],'spring-type system induces roll deflection at the time of pedals movement and vice versa','control wheel moves (roll) in the same direction as the rudder pedals'),
 spoiler_et_aileron=o('le spoiler monte avec l\'aileron levé, reste dans le profil quand l\'aileron s\'abaisse','',692,'The spoiler rises','remains in wing profile, when the aileron is deflected downwards'),
 anti_tab=o('anti-tab automatique de profondeur, rapport d\'environ 0,3 ; ressort qui pousse à piquer pour la stabilité statique','',701,'automaticity about 0.3','nose-down artificial force'),
 compensateur_de_profondeur=o('réglage de décollage dans la plage verte graduée de 12 à 37 % ; volant manuel à gauche du pupitre plus rapide que l\'électrique','% de corde',[345,373,701],'Graduated from 12 to 37%','faster to use manual elevator trim control than electric one','left side of pedestal console'),
 compensateurs_au_decollage=o('profondeur selon le centrage, lacet dans la plage verte, roulis au neutre','',[345,348,349],'Adjust in green range','Adjust at neutral position','depending on the current balance condition'))
# ---------------------------------------------------------------- train
F['train_freins']=dict(
 commande=o('électro-hydraulique ; secours par pompe à main ; trappes entraînées par le train et maintenues ouvertes train sorti','',722,'electro-hydraulically actuated','hand pump','All doors are mechanically kept in the down position'),
 sens_de_rentree=o('les jambes principales se replient vers l\'axe de l\'avion','',722,'retracts toward airplane centerline'),
 temps=dict(valeur='non publié',unite='s',etiquette='O',note='texte entier du manuel parcouru ; rien non plus dans les manuels TBM 700, 850 et 900'),
 vitesses=o('sortie au-dessous de 178, rentrée au-dessous de 150, secours au-dessous de 150','KIAS',[366,353,211],'below 178 KIAS','Airspeed < 150 KIAS','Maintain below 150 KIAS'),
 voyants=o('trois verts (sorti verrouillé), rouge GEAR UNSAFE, ambre clignotant dans le levier tant que la pompe tourne ; les verts peuvent clignoter inégalement pendant la manœuvre','',[723,353],'The amber light flashes while the hydraulic pump is operating','flash unevenly'),
 alarme=o('« Landing gear » au-dessus de 800 ft sol, « Check gear » au-dessous, si manette près du ralenti ou volets près de LDG train non verrouillé','',727,'above 800 ft AGL','below 800 ft AGL','THROTTLE is close to the IDLE position','flaps are close to the LDG position'),
 secours=o('jusqu\'à 110 coups de pompe ; montée dégradée de 50 % train sorti','',211,'up to 110 cycles','Climb performance will be degraded by 50%'),
 braquage_roue_avant=o([20,28],'degrés (pédales à fond ; avec freinage dissymétrique)',730,'swivels approximately 20°','up to 28°',note='la figure 7.5.3 (page 731) porte 19° pour les pédales seules'),
 liaison_roue_avant=o('tige à ressort depuis les pédales, amortisseur de shimmy, roue débrayée train rentré','',722,'connected to pedals through a spring rod','shimmy damper','automatically disconnected'),
 virage_sans_frein=o(dict(diametre=24.00,rayon_bout_d_aile=12.00,rayon_roue_avant=7.88,rayon_roue_interieure=4.00),'m',731,'24,00 m','12,00','7,88 m','4,00 m'),
 virage_avec_freins=o(dict(diametre=20.50,rayon_bout_d_aile=10.25,rayon_roue_avant=6.13,rayon_roue_interieure=2.55),'m',732,'20,50 m','10,25','6,13 m','2,55 m'),
 freins=o('à disques, hydrauliques, sur les roues principales, pédales aux deux places ; à fond, les roues peuvent se bloquer au-dessus de 40 KIAS','',[733,369],'hydraulically actuated disc braking system','Wheels may lock if applying maximum braking at speeds higher than 40 KIAS',note='aucune vitesse maximale de freinage n\'est publiée'),
 frein_de_parc=o('serrer : appuyer sur les freins au pied puis bouton sur ON ; sans pression aux pédales, les roues ne sont pas freinées ; desserrer : appuyer puis bouton sur OFF','',733,'press on the rudder pedals\' toe brake and set the control knob to ON','will not provide wheel braking','set the control knob to OFF'),
 pneus=o(dict(avant='5.00-5 10 PR, 98 psi (6,7 bar)',principaux='18x5.5 10 PR, 135 psi (9,32 bar)'),'à 21 °C',910,'98 psi (6.7 bars)','135 psi (9.32 bars)'),
 amortisseurs=o(dict(avant_psi=87,principaux_psi=160),'psi d\'azote',910,'87 psi (6 bars)','160 psi (11 bars)'),
 assiette_au_sol=o(2,'degrés à cabrer (affichés), centrage moyen',352,'attitude ≈ +2°'),
 vitesse_sur_neige=o(5,'KIAS au plus (roulage sur neige ou glace)',388,'Max. 5 KIAS'))
F['vent_de_travers']=dict(
 demontre=o(20,'kt',405,'Maximum demonstrated crosswind for landing is 20 kt',note='cas le plus dur : décollage, vent de gauche, piste mouillée, centrage arrière'),
 majoration=o('la plus grande de (vent de face - 10)/2 et de l\'amplitude des rafales','kt',404,'headwind -10','Gust amplitude','headwind = 30 kt i.e. ΔV = 10 kt'),
 technique=o('volets LDG et non TO (arrondi allongé) ; approche en crabe, puis glissade aile basse au moment de l\'arrondi ; glissade de 30 s au plus','',404,'flare phase is lengthened','drift correction','Maximum sideslip duration is 30 seconds'),
 au_sol=o('ne pas pousser sur la profondeur après le toucher ; pas de gauchissement dans le vent au roulage (les spoilers se lèvent)','',405,'Do not try to stabilize the airplane by pushing down the elevator','This will raise spoilers'))
# ---------------------------------------------------------------- procédures
F['procedures']=[
 dict(phase='Roulage',**o('INERT SEP ON ; un peu de puissance pour partir ; essai des freins ; le volant tourne avec les pédales ; éviter l\'inversion','',[344,347],'INERT SEP switch','Ground IDLE is not powerful enough to taxi','Avoid using reverse during taxiing')),
 dict(phase='Avant l\'alignement',**o('compensateurs sur TO, volets TO, gouvernes de butée à butée, INERT SEP selon besoin, VR selon la masse, frein de parc desserré','',[348,349,350,351],'TRIMS','FLAPS lever','from stop to stop','Rotation airspeed (VR)','PARK BRAKE')),
 dict(phase='Décollage normal',**o('sur freins, puissance jusqu\'au régime d\'hélice vert ; lâcher les freins ; manette à fond ; vérifier 100 % ; rotation à VR ; 10° à cabrer ; vario positif : freiner brièvement, train UP au-dessous de 150 KIAS ; volets UP au-dessus de 115 KIAS','',[352,353,354],'To get PROP RPM in green sector','Full forward','Rotate at VR','10° Up','Airspeed < 150 KIAS','above 115 KIAS')),
 dict(phase='Décollage court (celui des tableaux)',**o('couple maximal avant de lâcher les freins ; rotation à VR ; 15° au-dessous de 6 579 lb, 12,5° au-dessus','',[355,356],'maximum torque will be applied before brakes release','15° Up','12.5° Up')),
 dict(phase='Montée',**o('TRQ 100 % au plus ; 124 KIAS, ou 170 KIAS puis M 0,40 ; le FADEC règle seul le couple maximal de montée','',[358,359],'100% max.','124 KIAS or 170 KIAS / M 0.40','automatically adjusts the maximum climb power torque setting')),
 dict(phase='Palier',**o('le FADEC limite seul le couple au maximum de croisière ; changement de réservoir toutes les 5 min','',361,'automatically limits the maximum TRQ available','every 5 minutes')),
 dict(phase='Descente rapide',**o('ralenti, -10 à -20° d\'assiette, VMO en lisse ; si air agité, train DN et volets UP au-dessous de 178 KIAS','',137,'-10° to -20°','VMO= 266 KIAS','Below 178 KIAS')),
 dict(phase='Vent arrière ou longue finale',**o('INERT SEP ON ; train DN au-dessous de 178 KIAS, trois vertes ; volets TO au-dessous de 178 KIAS','',[366,367],'INERT SEP switch','below 178 KIAS','Check three green','Airspeed < 178 KIAS')),
 dict(phase='Finale, vers 500 ft',**o('volets LDG au-dessous de 122 KIAS ; 85 KIAS ; amortisseur de lacet coupé avant 200 ft','',368,'below 122 KIAS','85 KIAS','Before 200 ft')),
 dict(phase='Atterrissage',**o('réduire doucement (couper net pendant l\'arrondi fait tomber l\'avion) ; environ 3° à cabrer, roues principales d\'abord ; inversion dès le toucher, pas au-dessous de 40 KIAS','',369,'Quickly pulling power to idle during the flare will cause sudden deceleration','about 3° nose high with main landing gear first','Do not use reverse below 40 KIAS')),
 dict(phase='Remise de gaz',**o('manette à fond ; 10° à cabrer ; l\'avion part en lacet à gauche : pied droit ; volets TO dès 10° atteints si 85 KIAS et 100 % ; train UP à 90 KIAS et vario positif ; volets UP à 115 KIAS','',370,'tend to yaw to the left','right rudder pressure','select FLAPS to TO position as soon as the 10° Up attitude','at or above 90 KIAS','at or above 115 KIAS')),
 dict(phase='Posé-décollé',**o('volets TO, compensateur dans le vert (volant manuel, plus rapide), attendre que les volets soient sur TO avant de mettre la puissance','',[372,373],'FLAPS lever','Green sector','Confirm that flaps have reached the TO position before increasing power'))]
F['effets_de_configuration']=dict(
 manuel=dict(valeur='le manuel ne chiffre aucune variation de compensateur avec les volets, le train ou la puissance',unite='',etiquette='O'),
 couple_au_sol=o('à très faible vitesse sur la glace, le couple moteur fait tourner l\'avion à gauche','',391,'engine torque tends to make the airplane turn to the left'),
 remise_de_gaz=o('lacet à gauche à la mise de puissance, à contrer au pied droit','',370,'The airplane will tend to yaw to the left when power is applied'))
# ================================================================ hors du manuel
F['comportement_mesure']=dict(
 roulis_bea=w('environ 20 °/s de moyenne, de -30° à +30°, plein débattement, configuration atterrissage, vitesse d\'approche, moteur réduit (30 °/s pour le TB 20)','°/s','bea',19,'proches de 20 °/s pour le tbm 700','- 30° à + 30°'),
 efforts_roulis_bea=w('10 à 14 daN au volant en configuration atterrissage, plein débattement, de -45° à +45°, essais à 150, 100 et 85 kt','daN','bea',19,'efforts compris entre 10 et 14 dan','vitesses 150 kt, 100 kt, 85 kt'),
 couple_helice_bea=w('2 457 N·m à 700 ch, équivalent à environ 80 kg au milieu de l\'aile gauche','','bea',12,'2 457 n.m','environ 80 kg au milieu de l\'aile gauche',note='à 895 ch et 1 925 tr/min le couple est de 3 309 N·m, soit 1,35 fois plus'),
 perte_de_controle_bea=w('les pertes de contrôle réunissent une vitesse sous celle du manuel et une application rapide de la puissance, du ralenti aux pleins gaz','','bea',8,'application rapide de la puissance du ralenti aux pleins gaz','vitesse inférieure à celle spécifiée'),
 reprise_moteur=w([[85,'OFF',3.0],[75,'OFF',3.1],[85,'ON',3.4],[75,'ON',3.9]],'[KIAS, séparateur, s] de 0 à 100 % de couple','aaib',10,'3.0 sec at 85 kt and 3.1 sec at 75 kt','3.4 sec at 85 kt and 3.9 sec at 75 kt',note='PT6A-64 du TBM 700 ; sans le petit retard entre la manette et la première hausse de couple ; manette avancée sans brusquerie'),
 decrochages_aaib=w('lisse, 0 % : 70 à 75 KIAS ; train et volets 10° : 67 à 68 ; train et volets 34° (0 et 20 %) : 55 à 60, assiette jusqu\'à 11° ; toujours un départ en roulis à gauche, rattrapable ; alarme environ 10 kt avant ; pas de vibration naturelle avant le décrochage','KIAS','aaib',[9,10],'stalled between 70 and 75 kias','stalled between 67 and 68 kias','stalled between 55 and 60 kias','always rolled to the left','approximately 10 kt above the stall','no natural buffet prior to the stall',note='vols d\'essai entre les niveaux 100 et 150, TBM 700'),
 remises_de_gaz_aaib=w('depuis 0 ou 20 % de couple, jusqu\'à 70 kt : roulis à gauche facile à contrer, plus fort quand la vitesse est plus basse','','aaib',[9,10],'various airpeeds down to 70 kt','the slower the initial airspeed, the more pronounced was the roll'),
 desequilibre_aaib=w('69 USG d\'écart entre réservoirs : plein gauchissement nécessaire à 70 KIAS pour garder les ailes horizontales','','aaib',9,'full corrective aileron deflection was required at 70 kias','fuel imbalance of 69 us gallons'),
 compensation_aaib=w('un réglage de profondeur en équilibre à 111-114 KIAS en configuration atterrissage (0 à 20 %) demande 11 à 13 lb à tirer à 80 kt','lb','aaib',13,'between 111 and 114 kias','between 11 and 13 lbs of force',note='TBM 700, 2 942 kg, centrage 32,5 % ; soit environ 0,4 lb par nœud'),
 couple_minimal_en_finale=w('garder au moins 10 % jusqu\'à l\'atterrissage assuré','% TRQ','aaib',7,'a minimum of 10% tq be maintained on final approach until the landing was assured'))
F['reglement']=dict(
 vref=w('VREF au moins 1,3 VS0','','cfr23',25,'less than the greater of vmc, determined in § 23.149(c), and 1.3 vso',note='1,3 x 65 KCAS = 84,5 : le manuel donne 85'),
 efforts_maximaux=w('volant à deux mains : profondeur 75 lb, roulis 50 ; à une main 50 et 25 ; pédales 150 ; effort prolongé 10, 5 et 20 lb','lb','cfr23',27,'wheel (two hands on rim) .... 75 50','wheel (one hand on rim) ...... 50 25','rudder pedal ......................... ............ ............ 150','prolonged application .... 10 5 20'),
 effort_au_facteur_de_charge=w('au moins le plus grand de W/100 et 20 lb pour atteindre le facteur de charge limite (au volant), sans devoir dépasser 50 lb','lb','cfr23',30,'w/100 (where w is the maximum weight) or 20 pounds','greater than 50 pounds'),
 roulis_decollage=w('de 30° à 30° opposés en (W + 500)/1 300 s : 5,45 s à 6 579 lb ; 6,07 s à 7 394 lb ; 6,24 s à 7 615 lb','s','cfr23',30,'(w+500)/1,300 seconds'),
 roulis_approche=w('de 30° à 30° opposés en (W + 2 800)/2 200 s : 4,11 s à 6 250 lb ; 4,26 s à 6 579 lb ; 4,50 s à 7 110 lb','s','cfr23',30,'(w+2,800)/2,200 seconds'),
 modes=w('courte période fortement amortie ; roulis hollandais ramené au dixième en 7 cycles au plus (amortissement d\'au moins 0,052)','','cfr23',33,'must be heavily damped','damped to 1/10 amplitude in 7 cycles'),
 alarme=w('au moins 5 kt avant le décrochage','kt','cfr23',35,'not less than 5 knots'),
 decrochage=w('ralentissement de 1 kt/s au plus jusqu\'au décrochage','kt/s','cfr23',34,'will not exceed one knot per second'),
 vent_de_travers=w('au moins 0,2 VS0','','cfr23',36,'must be not less than 0.2 vso'),
 acceleration=dict(valeur='du ralenti vol à 95 % de la puissance de décollage en 5 s au plus, manette avancée en 1 s au plus',unite='s',etiquette='O',source='cfr33',page_pdf=None,note='l\'édition du règlement applicable au moteur n\'a pas été vérifiée'),
 edition=dict(valeur='édition 2011 du Part 23 ; l\'amendement exact applicable au TBM 960 n\'a pas été vérifié',unite='',etiquette='O'))
F['simulateurs_part60']=dict(
 tolerances=w(dict(acceleration_au_sol='±5 % ou ±1 s',effort_profondeur='±10 % ou ±5 lb',effort_roulis='±10 % ou ±3 lb',effort_changement_de_puissance='±5 lb ou ±20 %',alarme_de_decrochage='±3 kt',phugoide='±10 % de la période',courte_periode='±1,5° ou ±2 °/s, ±0,10 g',taux_de_roulis='±10 % ou ±2 °/s, au tiers du débattement'),'','part60',[21,22,23,24,25,26],'±5% time or ±1 sec','±2 lb (0.9 dan) breakout, ±10% or ±5 lb (2.2 dan) force','±10% or ±3 lb (1.3 dan) force','±5 lb (2.2 dan) or, ±20% pitch','±3 kts. airspeed','±10% period','±1.5° pitch angle or ±2°/sec pitch rate','±10% or ±2°/sec roll rate',note='écarts admis entre l\'essai en vol et l\'appareil d\'entraînement (tableau B2A)'),
 monoturbine_generique=w(dict(ralenti_vers_decollage_s=[4,8],decollage_vers_ralenti_s=[3,7],reduction_au_ralenti='de 8 lb à pousser à 8 lb à tirer',pleine_puissance='12 à 22 lb à pousser',volets_a_mi_course='5 à 15 lb à tirer',train_sorti='2 à 12 lb à tirer',phugoide_s=[30,60],taux_de_roulis_au_tiers_deg_s=[4,25],spirale='inclinaison inchangée à ±5° après 20 s',lacet_au_quart_de_pedale_deg_s=[3,6],roulis_hollandais='période 2 à 5 s, amorti en 1/2 à 3 cycles',derapage_a_mi_pedale='4 à 10° de dérapage avec 2 à 10° d\'inclinaison et 2 à 10° d\'aileron'),'','part60',[33,34,35],'4-8 seconds','3-7 seconds','12-22 lbs','5-15 lbs (2.2-6.6 dan) of force (pull)','2-12 lbs (0.88-5.3 dan) of force (pull)','period of 30-60 seconds','4°-25°/second','initial bank angle (±5°) after 20 seconds','3°-6°/second yaw rate','2-5 seconds; and 1⁄2-3 cycles','4°-10° of sideslip',note='plages génériques officielles pour un petit monomoteur à turbine (tableau B2D), pas des mesures du TBM'))
def p(valeur,unite,source,note=None):
    d=dict(valeur=valeur,unite=unite,etiquette='P',source=source)
    if note: d['note']=note
    return d
F['presse']=dict(
 commandes=[p('seuil d\'effort d\'environ 0,5 kg, jeu 1 à 2 mm, retour au neutre franc, harmonie des axes jugée très bonne','','collins2006'),
  p('environ 7 kg en profondeur pour 40 kt d\'écart à la vitesse compensée (140 à 180 kt, 15 000 ft)','','collins2006'),
  p('agréable en profondeur, un peu dur en gauchissement','','ain2006'),
  p('commandes très douces ; les spoilers ne sortent qu\'après quelques degrés d\'aileron','','fly2006'),
  p('vif sur les trois axes à 266 KIAS','','art1')],
 roulis=[p('90° en environ 2,5 s ; environ 60 °/s établis','','collins2006'),p('plus de 60 à 70 °/s volant à fond','','art2'),p('les winglets améliorent le gauchissement à basse vitesse','','aopa2014')],
 stabilite=[p('courte période environ 1 s ; phugoïde environ 30 s ; spirale neutre ; roulis hollandais amorti en 2 à 3 cycles','','collins2006'),
  p('virages serrés à 180 kt jusqu\'à environ 3 g : efforts linéaires, pas de vibration','','collins2006'),
  p('3,8 g à 180 KIAS à 15 000 ft sans vibration ; roulis hollandais vif et à peine convergent sans amortisseur de lacet, amorti aussitôt avec','','art2'),
  p('glissade jusqu\'à 10° au pied à fond, tenue avec environ 10° d\'inclinaison ; lacet inverse faible','','collins2006')],
 decollage=[p('environ 5 kg au pied droit au début du roulage, écart 1 à 2 m, pédales au neutre à 90 kt ; roulage environ 450 m','','collins2006'),
  p('pas d\'embardée ; rotation à 85 KIAS ; train et volets rentrés vers 110 kt avec très peu de compensateur','','art2',note='l\'article annonce 7 à 8 s et environ 500 m : ces deux nombres ne vont pas ensemble (il faudrait plus de 1,2 g)'),
  p('un peu de pied droit, efforts légers, 10° à 85 KIAS ; roulage un peu plus de 700 m à 91 KIAS par temps chaud','','art1'),
  p('compensateur de direction sur TO : axe facile à tenir ; à retoucher à chaque changement de puissance, d\'assiette ou de vitesse','','fly2006'),
  p('rotation vers 85 KIAS à quatre à bord ; manette à fond sur freins sans palier','','aopa960')],
 configuration=[p('train : aucun effet notable à la rentrée, léger balancement en lacet à la sortie ; volets : petites variations ; puissance : négligeable','','collins2006')],
 decrochage=[p('75 / 70 / 60 kt (lisse, TO, LDG), alarme 5 à 10 kt avant, tangage et vibrations, environ 2 000 ft/min de chute, environ 200 ft perdus, pas d\'aile qui tombe ; à 70-80° d\'inclinaison et 40 % de couple, départ brutal','KIAS','collins2006'),
  p('à 15 000 ft : lisse 90 (voix), 87 (tonalité), 80 (décrochage) ; LDG 75, 70, 65','KIAS','art2'),
  p('lisse 78 avec chute d\'aile nette mais contrôlable ; train et volets 63, douce ; 77 % de couple et 31° à cabrer : environ 60 KIAS, roulis brusque jusqu\'à 30°','KIAS','art4'),
  p('ralenti lisse 78, LDG 61 ; puissance de montée et 25° à cabrer : 61','KIAS','art3'),
  p('à 10 500 ft : lisse, frémissement puis piqué ailes horizontales ; TO et LDG, aile gauche, facile à arrêter','','art1')],
 montee=[p('124 KIAS : 2 200 ft/min au début ; 20 000 ft en 10 min 30 s, 30 000 en 17 min 15 s, 31 000 en 18 min','','art2'),
  p('depuis 1 260 ft : niveau 70 en 3 min, 100 en 4 min 30 s, 200 en 9 min 15 s, 310 en 15 min 45 s','','art3'),
  p('170 KIAS puis M 0,40 : niveau 310 en 20 min avec paliers et temps chaud','','art4')],
 palier=[p('niveau 280, ISA+9 : 311 KTAS, 193 KIAS, 90 %, 62 USG/h ; niveau 310, ISA+8 : 316 KTAS, 56 USG/h','','aopa960'),
  p('niveau 310, 6 940 lb, ISA-1 : 325 KTAS, 400 lb/h (TBM 900)','','art4'),
  p('niveau 310 : 91 % 325 KTAS 58,3 USG/h ; 85 % 316 et 56 ; 50 % 260 et 38 (TBM 900)','','art3')],
 approche=[p('profil SimCom : 35 % donne environ 150 KIAS ; train à deux points, volets TO à un point au-dessus du plan ; sur le plan 22 %, volets LDG, 85 KIAS (-5/+10), avion compensé ; au moins 10 % à 50 ft','','aopa2021',note='100 % = 850 ch : multiplier par 0,95 pour le TBM 960'),
  p('45 % : palier à 170 KIAS ; 20 à 25 % sur le plan de descente','','art2'), p('25 %, train et volets LDG, 85 kt très stable ; nez bas en courte finale ; arrondi dans les 20 derniers pieds','','aopa2014'),
  p('18 % constants donnent 85 à 90 KIAS en finale','','art3'), p('30 % à 90 kt avec train et volets LDG ; vent arrière 1 000 ft à 120 kt ; finale sans volets 100 kt','','collins2006'),
  p('environ 85 kt, avion à compenser contre une tendance à piquer ; environ 10 % jusqu\'au toucher','','aopa960')],
 arrondi=[p('puissance au-dessus du ralenti vol ou vitesse excessive : l\'avion flotte ; arrondi trop vif : la portance tombe vite','','aopa2012'),
  p('ne flotte pas à 90 kt ou moins','','pp'), p('nez très bas en approche : tendance à arrondir trop haut ; réponse de la puissance linéaire jusqu\'au toucher','','fly2006'),
  p('toucher idéal 4 à 7° à cabrer, jamais au-dessous de 3° (hélice à environ 2°)','','aopa2021'),
  p('toucher vers 75 kt, inversion, freins vers 40 kt, arrêt en 350 m au plus','','collins2006'), p('jambes droites et raides : atterrissages secs si l\'arrondi est insuffisant','','aopa960')],
 basse_vitesse=[p('au-dessous d\'environ 85 kt, plein gaz depuis le ralenti : roulis à gauche difficile à tenir ; garder au moins 20 % jusqu\'à 500 ft, et avancer d\'abord à 80 %','','sliwa')],
 panne_simulee=[p('plané 110 kt lisse, puis 105 kt train sorti et volets TO','','collins2006'), p('hélice en drapeau simulée par environ 7 % de couple ; plané à 120 KIAS','','art1')],
 descente_rapide=[p('266 KIAS, environ 7 000 ft/min','','collins2006'), p('70° d\'inclinaison puis 15 à 20° à piquer, de 31 000 à 15 000 ft en 2 min 12 s','','art2')])
F['avions_comparables']=dict(
 PC9A=dict(etiquette='O',source='pc9',avion='Pilatus PC-9/A (monomoteur PT6A, aile basse), essais en vol australiens',b_m=10.124,S_m2=16.29,c_m=1.65,
  inerties_kg_m2=dict(page_pdf=54,Ixx='2505,9 + 6,177 (M - 1866,1)',Iyy='6622,2 + 0,033 (M - 1866,1)',Izz='8467,1 + 6,188 (M - 1866,1)',Ixz='environ 197',train_sorti=[249.7,266.7,263.8]),
  lisse=dict(page_pdf=27,par_degre=dict(CN_alpha=0.0853,Cm_alpha=-0.00653,Cm_delta_profondeur=-0.0193,CY_beta=-0.0132,Cn_beta=0.00144,Cl_beta=-0.00140,CY_delta_direction=0.00338,Cn_delta_direction=-0.00190,Cl_delta_aileron=-0.00173),par_radian=dict(Cmq=-15.3,Cnr=-0.211,Clr=0.137,Cnp=-0.0556,Clp=-0.475)),
  volets_atterrissage=dict(page_pdf=[29,30],par_degre=dict(CN_alpha=0.0940,Cm_alpha=-0.0100,Cm_delta_profondeur=-0.0236,CY_beta=-0.0229,Cn_beta=0.00218,Cl_beta=-0.00117,Cn_delta_direction=-0.00199,Cl_delta_aileron=-0.00190),par_radian=dict(Cmq=-14.9,Cnr=-0.139,Clr=0.105,Cnp=-0.0427,Clp=-0.454)),note='centrage d\'essai 24,2 à 25,6 % ; braquage d\'aileron = gauche moins droit'),
 Beech_99=dict(etiquette='O',source='be99',avion='Beech 99 (deux PT6A, 4 036 kg)',b_m=13.98,S_m2=26.01,c_m=1.98,allongement=7.54,inerties_kg_m2=dict(page_pdf=18,Ixx=16900,Iyy=23900,Izz=38900,Ixz=3520,masse_kg=4036.15),
  constructeur=dict(page_pdf=[13,14,15],par_degre=dict(CL_alpha=0.096,Cl_beta=-0.0023,CY_beta=-0.010,Cn_beta=0.0014,Cn_delta_direction=-0.0014,Cl_delta_aileron=0.0027,Cm_delta_profondeur=-0.034,Cm_alpha=-0.0289),par_radian=dict(Clp=-0.515,Cnr=-0.20,Cmq=-43)),
  essais_en_vol=dict(page_pdf=[30,31,32,33,34,35],lecture='points de figure lus à l\'œil',par_degre=dict(Cn_beta=0.0020,Cl_beta=-0.0022,Cl_delta_aileron='0,0022 à 0,0024',Cn_delta_direction=-0.0015),par_radian=dict(Clp='-0,45 à -0,50',Cnr=-0.18,Cmq='-40 à -55')),polaire='CD = 0,0275 + 0,0625 CL² (facteur d\'Oswald environ 0,675)'),
 Navion=dict(etiquette='O',source='navion',avion='Navion (1 247 kg)',page_pdf=[106,107,108,109],S_ft2=180,b_ft=33.4,c_ft=5.7,inerties_slug_ft2=dict(Ixx=1048,Iyy=3000,Izz=3530),par_radian=dict(CL_alpha=4.44,Cm_alpha=-0.683,Cm_alpha_point=-4.36,Cmq=-9.96,CY_beta=-0.564,Cl_beta=-0.074,Clp=-0.410,Clr=0.107,Cl_delta_aileron=0.1342,Cn_beta=0.0701,Cnp=-0.0575,Cnr=-0.125,Cn_delta_direction=-0.0717),modes=dict(courte_periode_rad_s=3.608,phugoide_amortissement=0.080,phugoide_rad_s=0.2137,roulis_hollandais_amortissement=0.204,roulis_hollandais_rad_s=2.385,roulis_1_sur_T=8.435)),
 helice_NASA=dict(etiquette='O',source='cr165768',page_pdf=[8,23,27,29],texte='étude d\'un avion d\'affaires à une turbine PT6A, allongement 8 : rendement d\'hélice en croisière environ 0,85 ; Cx0 environ 0,025 ; finesse maximale environ 15,6 vers CL 0,72 ; rendement lu à l\'œil au niveau de la mer : 0,56 à 50 m/s, 0,71 à 75, 0,80 à 100, 0,835 à 125, 0,85 à 150'))
