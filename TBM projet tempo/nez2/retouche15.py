import ast
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
def R(p,L,py=True):
    t=open(S+p,encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in t else "\n"; t=t.replace("\r\n","\n")
    for a,b in L:
        assert t.count(a)==1,(p,t.count(a),a[:110]); t=t.replace(a,b)
    if py: ast.parse(t)
    open(S+p,"w",encoding="utf-8",newline="").write(t.replace("\n",nl)); print("ok",p,len(L))
# 1. le mecanisme reste affiche train rentre ; la commande des phares d'atterrissage allume le meme phare
R("nez2/src/comportements.py",[('''		<!-- Train rentre et trappes fermees : le mecanisme est cache, il ne coute rien.
		     Mettre L:1:TBM960_TRAIN_TOUJOURS_VISIBLE a 1 pour le montrer quand meme. -->
		<Component ID="VISIBILITE_TRAIN">
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>TRAIN_MECANISME</NODE_ID>
				<COMPONENT_ID>VISIBILITE_MECANISME_TRAIN</COMPONENT_ID>
				<VISIBILITY_CODE>(A:GEAR CENTER POSITION, percent) 0.1 &gt; (L:1:TBM960_TRAIN_TOUJOURS_VISIBLE) or</VISIBILITY_CODE>
			</UseTemplate>
		</Component>
''','''		<!-- Train rentre, le mecanisme reste affiche : derriere les trappes fermees, le logement est ouvert et laisse voir la roue -->
		<!-- Phare : sur l'avion, un seul inverseur (OFF, TAXI, LDG) commande tout. Ici, la commande des phares d'atterrissage allume ou eteint aussi ce phare,
		     qui depend du circuit CircuitPhareTrain. Les deux circuits sont dans common/config/systems.cfg -->
		<Component ID="TRAIN_AVANT_PHARE">
			<UseTemplate Name="ASOBO_Update_Template">
				<UPDATE_FREQUENCY>4</UPDATE_FREQUENCY>
				<UPDATE_CODE>(A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool) (L:1:TBM960_PHARE_ATTERRISSAGE) != if{ (A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool) (&gt;L:1:TBM960_PHARE_ATTERRISSAGE) 'CircuitPhareTrain'_n (A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool) (&gt;K:2:TAXI_LIGHTS_SET) }</UPDATE_CODE>
			</UseTemplate>
		</Component>
''')])
# 2. occlusion : une tige qui sort de son fourreau ne garde pas l'ombre du fourreau
R("nez2/src/cuire_train.py",[('''qui se touchent. L'occlusion se cuit par ensemble qui bouge d'un bloc : une piece mobile ne garde pas l'ombre d'une voisine qu'elle quitte."""''','''qui se touchent. L'occlusion se cuit par ensemble qui bouge d'un bloc : une piece mobile ne garde pas l'ombre d'une voisine qu'elle quitte. Une tige qui sort de son
fourreau est cuite seule ; le fourreau, lui, garde l'ombre de sa tige."""'''),
('''JAMBE = {"JAMBE", "TOURNANT", "COULISSANT", "COMPAS_HAUT", "COMPAS_BAS"}
''','''JAMBE = {"JAMBE", "TOURNANT", "COMPAS_HAUT"}; SEULS = {"COULISSANT": "JAMBE", "COMPAS_BAS": "JAMBE", "VERIN_TIGE": "VERIN", "AMORT_TIGE": "FIXE"}        # groupe coulissant ou articule : ensemble qui le voit quand meme
'''),
('''    """Pieces cuites ensemble : la jambe entiere, la roue seule, chaque trappe, le reste avec le puits."""
    g = o["os"]; return "JAMBE"''','''    """Pieces cuites ensemble : la jambe, chaque tige coulissante seule, la roue seule, chaque trappe, le reste avec le puits."""
    g = o["os"]; return g if g in SEULS else "JAMBE"'''),
('''[o for o in TOUT if ensemble(o) == e and not o.name.startswith("PHARE_GLACE")]))''','''[o for o in TOUT if e in (ensemble(o), SEULS.get(ensemble(o))) and not o.name.startswith("PHARE_GLACE")]))''')])
# 3. paquet
R("train/patch_paquet.py",[('''circuit.7 = Name:CircuitPhareTrain #Type:CIRCUIT_LIGHT_TAXI #ConsumerCfg:ConsoPhare\\n"),''','''circuit.7 = Name:CircuitPhareTrain #Type:CIRCUIT_LIGHT_TAXI #ConsumerCfg:ConsoPhare\\n; commande des phares d'atterrissage : le module TBM960_Train la recopie sur le circuit du phare, car l'avion n'a qu'un inverseur OFF, TAXI, LDG\\ncircuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoLegere\\n"),'''),
('''line.9 = Name:LignePhareTrain #Connection:BusPrincipal,CircuitPhareTrain\\n")])''','''line.9 = Name:LignePhareTrain #Connection:BusPrincipal,CircuitPhareTrain\\nline.10 = Name:LigneAtterrissage #Connection:BusPrincipal,CircuitAtterrissage\\n")])'''),
('''("; braquage 28 degres [O PIM 7.5] ; 150 et 178 KIAS [O PIM 2.2] ; 7 s, aucune duree publiee [E]","; braquage 28 degres [O PIM 7.5] ; 150 et 178 KIAS [O PIM 2.2] ; sortie 5.4 s, rentree 5.6 s [chronometre sur une video de TBM 850]")''',
 '''("; braquage 28 degres [O PIM 7.5] ; 150 et 178 KIAS [O PIM 2.2] ; 7 s, aucune duree publiee [E]","; braquage 20 degres au palonnier ; 28 au plus avec le freinage differentiel ou au tractage [O PIM 7.5] ; 150 et 178 KIAS [O PIM 2.2]\\n; sortie 5.4 s, rentree 5.6 s [chronometre sur une video de TBM 850] ; pour les changer : 12e et 13e valeurs des trois points")'''),
('''-4.917, 2000, 0, 0.59, 28, 0.4167,''','''-4.917, 2000, 0, 0.59, 20, 0.4167,'''),
('''Type:6 roulage, Index:1 premier circuit CIRCUIT_LIGHT_TAXI de common/config/systems.cfg (CircuitPhareTrain)''','''Type:6 roulage, Index:1 premier circuit CIRCUIT_LIGHT_TAXI de common/config/systems.cfg (CircuitPhareTrain) ; les phares d'atterrissage l'allument aussi (comportement TRAIN_AVANT_PHARE)''')])
R("fuselage/patch_paquet_fus.py",[('''"circuit.%d = Name:%s #Type:%s #ConsumerCfg:%s\\n" % (8 + k,''','''"circuit.%d = Name:%s #Type:%s #ConsumerCfg:%s\\n" % (9 + k,'''),
('''"line.%d = Name:Ligne%s #Connection:BusPrincipal,%s\\n" % (11 + k,''','''"line.%d = Name:Ligne%s #Connection:BusPrincipal,%s\\n" % (12 + k,'''),
('''    ("circuit.7 = Name:CircuitPhareTrain #Type:CIRCUIT_LIGHT_TAXI #ConsumerCfg:ConsoPhare\\n", "circuit.7 = Name:CircuitPhareTrain #Type:CIRCUIT_LIGHT_TAXI #ConsumerCfg:ConsoPhare\\n; premier''','''    ("circuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoLegere\\n", "circuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoLegere\\n; premier'''),
('''    ("line.9 = Name:LignePhareTrain #Connection:BusPrincipal,CircuitPhareTrain\\n", "line.9 = Name:LignePhareTrain #Connection:BusPrincipal,CircuitPhareTrain\\nline.10 = Name:LigneGroupeParc''','''    ("line.10 = Name:LigneAtterrissage #Connection:BusPrincipal,CircuitAtterrissage\\n", "line.10 = Name:LigneAtterrissage #Connection:BusPrincipal,CircuitAtterrissage\\nline.11 = Name:LigneGroupeParc''')])
