# points de l'aileron et du spoiler (aile gauche, repere projet) : table CSV + plan cote
import csv
from PIL import Image, ImageDraw, ImageFont
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/ailerons/"
te=lambda x:-182.0+3.5*(x-5.10)
A=lambda x,mm:te(x)+mm/25.4           # mm devant le bord de fuite
P=[ # groupe, point, |x| m, a pouces, erreur x mm, erreur a pouces, face, versions, source
("aileron","coin bord de fuite interieur",5.10,-182.0,13,0.5,"-","900-980","plan d'usine TBM 900"),
("aileron","coin bord de fuite exterieur",6.10,-178.5,13,0.5,"-","900-980","plan d'usine TBM 900"),
("aileron","fente avant extrados, bout interieur",5.10,-167.1,13,0.5,"dessus","900-980","plan d'usine TBM 900"),
("aileron","fente avant extrados, bout exterieur",6.10,-165.0,13,0.5,"dessus","900-980","plan d'usine TBM 900"),
("aileron","fente avant intrados, bout interieur",5.10,-163.3,13,0.5,"dessous","toutes","RIAT 2019 + N850BN, parallaxe corrigee"),
("aileron","fente avant intrados, bout exterieur",6.10,-161.9,13,0.5,"dessous","toutes","RIAT 2019 + N850BN, parallaxe corrigee"),
("charniere","roulement interieur dans le bras de rail externe T700A5755054001",5.085,-168.1,10,0.5,"0 a 15 mm au-dessus de la peau inferieure","toutes (piece de TBM 700, photo TBM 900)","BAS 2150904 + usine 2CCA7TG"),
("charniere","alesage exterieur de la ferrure de saumon",6.09,-165.8,20,0.5,"au niveau de la peau inferieure +-8 mm","700 (N101NX), schema identique 960","BAS 2066682, 2066622, 2066629"),
("nervures de levre","nervure intermediaire 1",5.36,-163.2,30,0.6,"baie","700","BAS N101NX"),
("nervures de levre","nervure intermediaire 2",5.70,-162.9,30,0.6,"baie","700","BAS N101NX"),
("compensateur G","ligne dessous, bout interieur",5.10,A(5.10,84),13,0.3,"dessous","toutes","RIAT 2019 + N850BN"),
("compensateur G","ligne dessous, milieu",5.60,A(5.60,74),13,0.3,"dessous","toutes","RIAT 2019 + N850BN"),
("compensateur G","ligne dessous, bout exterieur",6.10,A(6.10,73),13,0.3,"dessous","toutes","RIAT 2019 + N850BN"),
("compensateur G","axe charniere dessus, bout interieur",5.10,A(5.10,83),13,0.3,"dessus","940","DGA 1372"),
("compensateur G","axe charniere dessus, bout exterieur",6.10,A(6.10,67),13,0.3,"dessus","940","DGA 1372"),
("carenage biellettes G","vis A (avant)",5.160,A(5.160,188),10,0.4,"dessous","700A, 850, 900","3 photos"),
("carenage biellettes G","vis B (arriere exterieure)",5.204,A(5.204,126),10,0.4,"dessous","700A, 850, 900","3 photos"),
("carenage biellettes G","vis C (arriere interieure)",5.119,A(5.119,126),10,0.4,"dessous","850, 900","2 photos"),
("carenage biellettes G","pointe avant de l'ouverture",5.177,A(5.177,168),12,0.3,"dessous","900","usine 2CCA7TG"),
("carenage biellettes G","coin exterieur de l'ouverture",5.179,A(5.179,105),12,0.3,"dessous","900","usine 2CCA7TG"),
("carenage biellettes G","coin arriere exterieur de l'ouverture",5.156,A(5.156,103),12,0.3,"dessous","900","usine 2CCA7TG"),
("carenage biellettes G","coin arriere interieur de l'ouverture",5.133,A(5.133,128),12,0.3,"dessous","900","usine 2CCA7TG"),
("carenage biellettes G","coin interieur de l'ouverture",5.143,A(5.143,163),12,0.3,"dessous","900","usine 2CCA7TG"),
("guignol compensateur G","axe exterieur (14,5 mm sous la peau)",5.170,A(5.170,86),10,0.3,"dessous","900","usine 2CCA7TG"),
("guignol compensateur G","axe interieur (14,5 mm sous la peau)",5.149,A(5.149,86),10,0.3,"dessous","900","usine 2CCA7TG"),
("guignol compensateur G","bout arriere",5.160,A(5.160,13.5),10,0.2,"dessous","900","usine 2CCA7TG"),
("plaque verin G","coin avant interieur",5.13,-164.4,15,0.5,"dessous","toutes","RIAT 2019 + usine 2CCA7TG"),
("plaque verin G","coin avant exterieur",5.265,-164.4,15,0.5,"dessous","toutes","RIAT 2019 + usine 2CCA7TG"),
("plaque verin G","coin arriere exterieur",5.255,-170.3,15,0.4,"dessous","toutes","RIAT 2019 + usine 2CCA7TG"),
("plaque verin G","coin arriere interieur",5.12,-170.3,15,0.4,"dessous","toutes","RIAT 2019 + usine 2CCA7TG"),
("plaque verin G","vis 1",5.254,-164.2,16,0.4,"dessous","900","usine 2CCA7TG"),("plaque verin G","vis 2",5.260,-166.9,16,0.4,"dessous","900","usine 2CCA7TG"),
("plaque verin G","vis 3",5.251,-169.3,16,0.4,"dessous","900","usine 2CCA7TG"),("plaque verin G","vis 4",5.187,-169.8,12,0.4,"dessous","900","usine 2CCA7TG"),
("plaque verin G","vis 5",5.135,-169.8,8,0.4,"dessous","900","usine 2CCA7TG"),("plaque verin G","vis 6",5.120,-167.1,8,0.4,"dessous","900","usine 2CCA7TG"),
("plaque verin G","vis 7",5.139,-164.2,8,0.4,"dessous","900","usine 2CCA7TG"),
("verin compensateur G","bras officiel 5,400 m (seule la station a est officielle)",5.19,-169.35,60,0.05,"interieur","700-940","listes d'equipement 27-10"),
("deperditeur","base",5.78,A(5.78,10),10,0.2,"dessous","850-960","N2PD, N850BN, OE-EKZ, N132"),
("bande fixe D","bout interieur",5.496,te(5.496),10,0.3,"aileron droit","930, 940","N2PD, D-FBNV, DGA 1372"),
("bande fixe D","bout exterieur",5.705,te(5.705),10,0.3,"aileron droit","930, 940","N2PD, D-FBNV, DGA 1372"),
("spoiler","coin avant interieur",3.776,-167.6,13,0.5,"dessus","900-980","plan d'usine TBM 900"),
("spoiler","coin avant exterieur",4.989,-165.5,13,0.5,"dessus","900-980","plan d'usine TBM 900"),
("spoiler","coin arriere exterieur",4.989,-168.6,13,0.5,"dessus","900-980","plan d'usine TBM 900"),
("spoiler","coin arriere interieur",3.776,-170.7,13,0.5,"dessus","900-980","plan d'usine TBM 900"),
("spoiler","encoche de la ferrure menee, milieu du bord avant (largeur 46-50 mm, 20 mm devant le bord avant du spoiler)",4.045,-166.35,10,0.4,"dessus","700-980","DGA 1372, N694PB, N101NX"),
("spoiler","charniere exterieure (griffes 47-50 mm)",4.73,-165.9,25,0.5,"dessus","900-940","N2PD, N910ZB"),
("spoiler","nervure au milieu du logement",4.367,-168.2,20,0.6,"logement","700","BAS 2066678"),
("cables","tambours de la commande de spoiler",4.065,-162.5,100,2.5,"interieur","960 (schema a l'echelle)","PIM 960 fig 7.4.1"),
("cables","poulie brin superieur 1",4.27,-163.0,100,2.5,"interieur","960 (schema a l'echelle)","PIM 960 fig 7.4.1"),
("cables","poulie brin superieur 2",5.00,-162.4,100,2.5,"interieur","960 (schema a l'echelle)","PIM 960 fig 7.4.1"),
("cables","tambour de la commande d'aileron",5.93,-158.5,125,2.5,"interieur","960 (schema a l'echelle)","PIM 960 fig 7.4.1"),
("cables","renvoi d'angle",6.06,-155.0,125,2.5,"interieur","960 (schema a l'echelle)","PIM 960 fig 7.4.1"),
("cables","bielle longitudinale, avant",6.2,-152.0,125,2.5,"interieur","960 (schema a l'echelle)","PIM 960 fig 7.4.1"),
("cables","bielle longitudinale, arriere",6.2,-164.6,125,2.5,"interieur","960 (schema a l'echelle)","PIM 960 fig 7.4.1"),
]
with open(D+"points_aileron_spoiler_repere_projet.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["groupe","point","|x| m","|x| pouces","a pouces","erreur |x| mm","erreur a pouces","face","versions","source"])
    for g,n,x,a,ex,ea,fc,v,s in P: w.writerow([g,n,"%.3f"%x,"%.1f"%(x/0.0254),"%.2f"%a,ex,ea,fc,v,s])
print(len(P),"points")
W,H=2000,1150; k=720; x0=3.70; a0=-150.0
X=lambda x:60+(x-x0)*k; Y=lambda a:70+(a0-a)*25.4/1000*k*1.35
im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im); F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",17); f2=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",14)
for i in range(37,64):
    x=i/10; d.line([X(x),60,X(x),H-60],fill=(232,232,232)); d.text((X(x)-12,H-55),"%.1f"%x,font=f2,fill="gray")
for a in range(-150,-186,-5): d.line([40,Y(a),W-20,Y(a)],fill=(232,232,232)); d.text((4,Y(a)-8),str(a),font=f2,fill="gray")
def poly(L,c,w=3): d.line([(X(x),Y(a)) for x,a in L],fill=c,width=w)
G=lambda g:[(n,x,a) for gg,n,x,a,*_ in P if gg==g]
poly([(5.10,-182),(6.10,-178.5),(6.10,-165.0),(5.10,-167.1),(5.10,-182)],"black"); poly([(5.10,-163.3),(6.10,-161.9)],(120,120,120),2)
poly([(5.085,-168.1),(6.09,-165.8)],(200,0,0),2)
poly([(x,a) for n,x,a in G("compensateur G") if "dessous" in n],(0,110,200),2)
poly([(x,a) for n,x,a in G("plaque verin G")[:4]]+[(5.13,-164.4)],(0,140,60),2)
poly([(x,a) for n,x,a in G("spoiler")[:4]]+[(3.776,-167.6)],"black")
d.rectangle([X(4.021),Y(-166.35),X(4.069),Y(-167.13)],outline="black",width=2)
poly([(5.496,te(5.496)),(5.496,te(5.496)-1.4),(5.705,te(5.705)-1.4),(5.705,te(5.705))],(200,120,0),2)
C=G("cables"); poly([(4.065,-162.5),(5.93,-158.5)],(150,0,150),1); poly([(4.065,-162.5),(4.27,-163.0),(5.0,-162.4),(5.93,-158.5)],(150,0,150),1); poly([(5.93,-158.5),(6.06,-155.0),(6.2,-152.0),(6.2,-164.6)],(150,0,150),2)
for g,n,x,a,*_ in P:
    c={"charniere":(200,0,0),"cables":(150,0,150),"plaque verin G":(0,140,60),"verin compensateur G":(0,140,60)}.get(g,(0,0,0)); d.ellipse([X(x)-4,Y(a)-4,X(x)+4,Y(a)+4],outline=c,width=2)
L=[((4.15,-171.9),"spoiler 1,213 m x 78-80 mm","black"),((3.80,-164.0),"encoche 46-50 mm, |x| 4,045","black"),((4.60,-164.6),"charniere ext. 4,73","black"),((5.33,-183.6),"bande fixe, aileron DROIT seul","chocolate"),((5.45,-166.0),"axe de charniere","red"),((5.45,-162.0),"fente avant intrados","gray"),((5.30,-168.6),"plaque du verin (G)","green"),((5.50,-177.6),"compensateur (G)","blue"),((4.35,-159.6),"cables et renvois : fig 7.4.1, +-0,1 m","purple"),((5.80,-180.9),"deperditeur 5,78","black")]
for (x,a),t,c in L: d.text((X(x),Y(a)),t,font=F,fill=c)
d.text((60,12),"Aile gauche vue de dessus, repere projet : |x| en metres (exterieur a droite), a en pouces (arriere en bas). Echelle en a dilatee x1,35. Estimations, voir la table CSV.",font=F,fill="black")
im.save(D+"plan_points_aileron_spoiler_repere_projet.png"); print(im.size)
