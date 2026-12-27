import os,re
f="cockpit_d/integration/ESSAI_COPIE_4.md"; t=open(f,encoding="utf-8").read()
def apres(debut,plus):
    global t
    L=t.split("\n"); i=[k for k,l in enumerate(L) if l.startswith(debut)]; assert len(i)==1,(debut,len(i)); L[i[0]+1:i[0]+1]=plus; t="\n".join(L)
def change(a,b):
    global t; assert t.count(a)==1,(a[:60],t.count(a)); t=t.replace(a,b)
change("| 13 ■ | Survoler STARTER, un disjoncteur, ALT SEL | `vue PILOTE_VFR` | une bulle en français, avec la valeur |",
"| 13 ■ | Survoler STARTER, un disjoncteur, ALT SEL, puis le cache rouge, la manette, les volets | `vue PILOTE_VFR` | une bulle en français, avec la valeur ; la **pièce entière** s'éclaire, pas un petit pavé |")
change("| 16 | Masque du plafond : clic sur le bord de la coupelle, puis dessous le masque |","| 16 | Masque du pilote (paroi de droite, `SIE_023_01`) : clic, puis clic sur la coupelle vide |")
change("| il se décroche, puis se range |","| le masque disparaît de sa coupelle, puis revient |")
apres("| 18 |",[
"| + | Chapeau du volant (`VOL_002`) : clic tenu, glisser vers le haut, relâcher | `pose 0.32 0.45 -4.55 0.32 0.21 -4.15 45` | l'avion pique ; relâché, le chapeau revient au milieu |",
"| + | Pare-soleil et poignées de siège, à la souris | `vue PILOTE_VFR`, puis la pose du n° 10 | le mouvement suit la souris |",
"| + | Accoudoirs relevés : un disjoncteur juste derrière (`DIS_038`, `DIS_047` ou `DIS_056`) | `pose 0.32 0.566 -4.72 -0.40 -0.10 -4.50 55` | le disjoncteur sort ; l'accoudoir ne bouge pas. Remettre le disjoncteur |"])
apres("| 20 |",[
"| + ■ | **Panneau gauche, porte pilote fermée.** Un par un, survoler puis cliquer : DISPLAY BACKUP `GAU_001`, BARO `GAU_002`, SEATS HTRS `GAU_003`, CB LIGHT `GAU_012`, HOURMETER `GAU_014`, MICRO/MASK `GAU_016`, ICE LIGHT `GAU_018`, DE ICE `GAU_019`, INERT SEP `GAU_020`, AIRFRAME `GAU_021`, PROP `GAU_022`, WINDSHIELD `GAU_023`, PITOT `GAU_024`, bouche d'air `GAU_034`, ANCILL. `GAU_038` et son cache `GAU_039` | `pose 0.28 0.48 -4.65 0.55 0.18 -4.05 55`, puis `vue PILOTE_VFR` | chacune donne **sa** bulle et répond ; **la porte ne s'ouvre jamais**. Le calcul dit que la boîte de clic de la porte couvre 16 commandes (comportements) ; j'en retrouve 14 depuis l'œil du pilote : toutes celles de la liste sauf `GAU_016` et `GAU_024`. Sept avaient pourtant répondu le 24/12. Noter lesquelles échouent, et depuis quelle vue |",
"| + | Batterie seule : SOURCE sur OFF, puis BATT | `vue INSTRUMENT_PLAFOND_MOTEUR` | un cran par clic ; les écrans s'éteignent, puis reviennent |",
"| + | Batterie seule : cache levé, ESS BUS TIE (`DIS_001`) sur EMER, puis NORM | `vue INSTRUMENT_DISJONCTEURS` | il ne reste que les équipements essentiels ; tout revient |"])
apres("| 22 ■ |",[
"| + | **Réservoir automatique** : moteur tournant au sol, au moins 5 gallons de chaque côté, FUEL SEL (`SUP_018`) sur MAN puis sur AUTO, chronomètre au dernier clic, ne plus rien toucher | `vue INSTRUMENT_PLAFOND_MOTEUR`, puis `vue INSTRUMENT_ECRAN_CENTRAL` | AUTO en bleu ; le sélecteur change de côté après **75 secondes**, puis encore 75 secondes plus tard. À lire aussi : `L:1:TBM960_SELECTEUR` (0 ou 1) et `L:1:TBM960_FUEL_T` (compte de 0 à 75). En vol, c'est 5 minutes |"])
change("| 23 | Cache rouge levé (son bord), ENGINE MODE sur OFF, puis refaire le départ | la même | le cache ne bloque plus le sélecteur ; le moteur s'arrête |",
"| 23 | Cache rouge levé (son bord), ENGINE MODE sur OFF ; cache toujours levé, IGNITION sur ON puis AUTO | `vue INSTRUMENT_PLAFOND_MOTEUR` | l'interrupteur bouge, pas le cache ; le moteur s'arrête ; l'inscription d'IGNITION change |\n| + | Moteur arrêté : TO/GA (`CON_003`), puis AT DISC (`CON_004`) | `vue INSTRUMENT_PYLONE` | chaque bouton s'enfonce et revient ; TO/GA doit appeler le mode décollage (jamais vu en jeu) |\n| + | Barre de coupure baissée, puis levée ; remettre SOURCE et GENERATOR, refaire le départ | `vue INSTRUMENT_PLAFOND_MOTEUR` | tout s'éteint ; SOURCE et GENERATOR reviennent sur OFF et se remettent |")
change("| 24 | GENERATOR sur OFF, puis MAIN | la même | MAIN GEN, puis LOW VOLTAGE, tension B sous 26 V ; tout revient |",
"| 24 | GENERATOR sur OFF, puis MAIN ; ensuite SOURCE sur OFF, puis BATT | la même | un cran par clic, la barre de coupure ne bouge pas ; OFF : MAIN GEN, puis LOW VOLTAGE, tension B sous 26 V ; tout revient. SOURCE : les écrans restent allumés |")
change("| 25 | TO/GA, AT DISC, puis glisser la manette, les volets et le volant de profondeur | `vue INSTRUMENT_PYLONE` | chaque pièce suit la souris ; aucune n'en couvre une autre |",
"| 25 | Volets : roulette, puis glisser | `vue INSTRUMENT_PYLONE` | UP, TO, LDG, un cran à la fois ; le levier suit la souris, dans le même sens |\n| + | Manette : roulette, puis glisser du ralenti vers l'avant ; relâcher, reprendre pour l'inversion | la même | elle suit sans sauter et s'arrête au cran du ralenti |\n| + | Roue de profondeur : roulette, puis glisser | la même | la roue tourne dans le sens du geste, l'index du trim suit. Si seule la roulette marche ici ou aux deux lignes d'avant, le défaut vient des prises, pas des commandes |")
apres("| 30 |",["| + | HOMESAFE (`CEN_001`) tenu une seconde, puis débranché | `vue PILOTE_VFR` | un seul déclenchement |",
"| + | Tirer un par un PFD 1, PFD 2, MFD, TOUCH CTRL 1, TOUCH CTRL 2, en remettant chacun | `vue INSTRUMENT_DISJONCTEURS`, puis `vue PILOTE_VFR` | l'écran nommé devient noir, et lui seul |"])
apres("| 41 |",["| + | **Gardé d'un vol à l'autre** : PANEL à mi-course, TEMP tourné vers CHAUD, finir le vol normalement, en recharger un autre | `vue PILOTE_VFR` | PANEL et TEMP sont où on les a laissés. Vaut aussi pour l'oxygène dépensé et la pile de l'instrument de secours (`L:1:TBM960_OXY_CONSO`, `L:1:TBM960_MD302_PILE`). Un plantage du jeu ne garde rien |"])
apres("| 44 |",["| + | Nuage, moins de 0 °C, DE ICE sur AUTO | `vue PILOTE_VFR` | ICE DETECTED, puis tout se met en marche en bleu |",
"| + | Vol commencé en croisière, pilote automatique engagé | `vue PILOTE_VFR` | il reste engagé |"])
L=t.split("\n"); n=0
for i,l in enumerate(L):
    m=re.match(r"\| (\d+|\+)( ■)? \|",l)
    if m: n+=1; L[i]="| %d%s |"%(n,m.group(2) or "")+l[m.end():]
t="\n".join(L)
change("Préparée le 25/12 à 9 h 10, **avant** la pose de la copie 4","Préparée le 25/12 à 9 h 10, complétée à 9 h 22 avec les 15 gestes de comportements, **avant** la pose de la copie 4")
open(f+".neuf","w",encoding="utf-8",newline="\n").write(t); os.replace(f+".neuf",f); print(n,"gestes")
