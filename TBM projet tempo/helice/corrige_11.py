import os
p='helice/poser_marche.py'; s=open(p,encoding='utf-8').read(); a='''with open(sys.argv[2] + ".neuf", "wb") as f:'''; assert s.count(a)==1
s=s.replace(a,'''r(\'\'\'b > 80 ? "drapeau" : b >= B.petit + .3 ? "en vol" :\'\'\', \'\'\'b > 80 ? "drapeau" : b >= B.petit + .3 ? MO.etat === "marche" && !MO.drapeau && b < 41 ? "puissance" : MO.etat !== "arret" ? "en route" : "en vol" :\'\'\')
'''+a)
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
