import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_meubles/src")
from mesure import *
def dit(t,dec,pts,nom="CABINE_MUR_BAS_D"):
    print("==",t)
    for n,uv in pts.items():
        q=sur(dec,uv,nom); print("  %-26s %s"%(n,None if q is None else q.round(2)))
dit("M4 face","mr_face",{"creux av hg":(180,312),"creux av bg":(215,402),"creux av b":(240,415),"creux av bd":(415,415),"creux av hd":(440,320),"cloison h":(240,312),"cloison b":(280,405),"prise":(228,378),"arc1":(385,190),"arc2":(455,235),"arc3":(440,300),"ledge g":(130,290),"ledge d":(430,300),"couture joint d":(1290,300),"ar creux g h":(975,330),"ar creux g b":(990,380),"rect hg":(1050,325),"rect bg":(1050,398),"rect hd":(1165,325),"rect bd":(1165,400),"etiq":(1155,355),"ar creux bd":(1195,420),"ar creux hd":(1250,330),"acc ar g":(1000,300),"acc ar d":(1290,315),"plinthe haut":(700,582),"plinthe bas":(700,612),"panneau bas couture":(640,405),"poche hg":(525,408),"poche bg":(530,490),"poche bd":(742,488),"quart h":(755,378),"quart":(820,395),"quart b":(858,465)})
dit("M3 oblique","mr_table",{"acc pointe":(718,408),"acc b1":(765,465),"acc bout":(1180,575),"acc bas":(1150,598),"creux hg":(765,475),"creux bg":(772,555),"rect hg":(880,520),"rect bg":(855,590),"rect hd":(1022,580),"rect bd":(985,690),"bas coin":(1030,715),"bord d":(1130,640),"quart h":(525,450),"quart 2":(575,490),"quart b":(578,525),"plinthe hg":(200,580),"plinthe hd":(420,660),"latch":(820,308),"latch2":(855,318),"seuil":(180,600)})
G="CABINE_MUR_BAS_G"
for dec in ("london_gauche","atacama_gauche"):
    print("==",dec)
    P={"london_gauche":{"joint porte h":(552,330),"joint porte m":(572,570),"couture1":(585,590),"couture2":(760,690),"couture3":(1020,770),"couture4":(1175,855),"acc bout":(765,705),"acc lip1":(830,800),"acc lip2":(1060,915),"volet hg":(620,355),"volet bg":(612,488),"volet bd":(822,555),"volet hd":(828,400),"volet arc":(720,405),"niche h":(690,345),"niche hd":(822,378),"fumer":(1108,542),"jonc h1":(700,275),"jonc b1":(720,330),"jonc h2":(1275,485),"jonc b2":(1265,520)},
       "atacama_gauche":{"volet hg":(620,368),"volet bg":(612,510),"volet bd":(825,578),"volet hd":(826,425),"couture2":(760,712),"couture3":(1020,790),"couture4":(1190,890),"acc lip1":(850,830),"acc lip2":(1030,945),"fumer":(1113,558)}}[dec]
    for n,uv in P.items():
        q=sur(dec,uv,G); print("  %-26s %s"%(n,None if q is None else q.round(2)))
for dec in ("london_droite","atacama_droite"):
    print("==",dec)
    P={"london_droite":{"joint1 h":(405,310),"joint1 b":(430,770),"couture bout":(385,575),"couture g":(95,735),"lip1":(330,660),"lip2":(150,805),"table av":(570,255),"table bout":(1335,125)},
       "atacama_droite":{"joint1 h":(495,385),"joint1 m":(508,650),"joint1 b":(520,950),"joint2 h":(855,280),"joint2 m":(850,445),"joint2 b":(848,680),"couture g":(0,905),"couture 1":(500,655),"couture 2":(845,452),"couture 3":(1040,350),"acc bout h":(415,710),"acc bout b":(405,755),"lip mid":(290,870),"lip bas":(150,985),"creux noir":(230,970),"poch h av":(430,1040),"poch h ar":(850,690),"poch filet":(590,940),"poch filet2":(905,660),"poch bout h":(960,635),"poch bout":(1040,790),"creux ar hg":(1025,370),"creux ar g2":(1045,410),"creux ar bg":(1075,500),"acc ar pointe":(1030,365),"acc ar lip":(1090,355),"acc ar lip2":(1260,260),"cadre prise h":(1120,385),"cadre prise b":(1185,415),"plinthe":(1110,850),"bas":(995,1005)}}[dec]
    for n,uv in P.items():
        q=sur(dec,uv); print("  %-26s %s"%(n,None if q is None else q.round(2)))
