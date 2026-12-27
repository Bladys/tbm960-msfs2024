import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_meubles/src")
from mesure import *
def dit(t,dec,pts,nom="CABINE_MUR_BAS_D"):
    print("==",t)
    for n,uv in pts.items():
        q=sur(dec,uv,nom); print("  %-26s %s"%(n,None if q is None else q.round(2)))
dit("652 avant","fhahf_droite_av",{"joint av haut":(697,98),"joint av bas":(680,445),"joint ar haut":(1072,115),"joint ar bas":(1058,490),"couture av1":(100,232),"couture av2":(690,272),"couture tab1":(695,268),"couture tab2":(1063,290),"couture ar1":(1078,302),"couture ar2":(1222,312),"PUSH":(1040,152),"poch h1":(605,448),"poch h2":(655,450),"poch h3":(1040,490),"poch h4":(1110,500),"poch bout":(1188,540),"poch b1":(575,650),"poch b2":(632,660),"poch b3":(855,690),"filet2 bas":(1025,622),
 "joint extr av haut":(80,85),"joint extr av bas":(78,220),"creux av coin":(205,300),"creux av bas":(207,400),"creux montant1":(355,330),"creux montant2":(357,440),"creux2 g h":(420,325),"creux2 g b":(395,430),"creux d":(585,320),"creux d bas":(525,430),"acc bout":(625,285),"acc bas d":(575,320),"acc bas g":(200,300),"acc haut g":(150,245),"bosse1":(510,90),"bosse2":(580,140),"bosse3":(612,200)})
dit("652 arriere","fhahf_droite_ar",{"couture ar1":(318,255),"couture ar2":(610,275),"acc pointe h":(612,277),"acc pointe b":(625,290),"acc h2":(900,300),"acc h3":(1290,325),"acc b1":(690,345),"acc b2":(980,370),"acc b3":(1270,398),"trap hg":(690,348),"trap bg":(715,440),"creux hg":(872,382),"creux bg":(862,470),"creux hd":(1097,404),"creux bd":(1090,440),"creux coin int":(885,390),"trap d":(1240,480),"trap hd":(1262,400)})
H="CABINE_GARNI_HAUT_D"
dit("jonc","fhahf_droite_ar",{"jonc h1":(10,70),"jonc b1":(10,90),"jonc h2":(310,72),"jonc b2":(310,95),"filet chrome 1a":(335,75),"filet chrome 1b":(400,92),"jonc h3":(700,82),"jonc b3":(700,100),"jonc h4":(1400,98),"jonc b4":(1400,118)})
dit("jonc sur le haut","fhahf_droite_ar",{"jonc h1":(10,70),"jonc h2":(310,72),"jonc h3":(700,82),"jonc h4":(1400,98)},H)
