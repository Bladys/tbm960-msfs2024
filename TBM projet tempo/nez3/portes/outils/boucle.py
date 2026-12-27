from tri import *
f865=lambda x,y:(1237+(x-1285)/1.547,575.6+(y-815)/1.547); f874=lambda x,y:(1013.4+(x-262)/2.355,400.7+(y-925)/2.355)
for n,a,b in (('manchon debut',(1330,635),(268,800)),('manchon fin',(1385,655),(300,802)),('haut boucle',(1470,700),(345,835)),('extreme droit',(1545,830),(374,920)),('descente',(1530,920),(368,985)),('bas',(1480,985),(345,1035)),('epingle',(1400,1030),(320,1058)),('anneaux',(1325,1030),(305,1062)),('pointe epingle',(1475,1075),(408,1062)),('tige dessous bas',(1430,1045),(372,1072))):
    X,e=tri({'865':f865(*a),'874':f874(*b)}); print('%-18s'%n,np.round(X,2),'s %.2f'%(-3.85-X[2]),e)
h=PA.K.hauteur
for s in (33,40,50,60,69): print('s',s,'dessus %.3f'%h(s),'peau en x=0/2.45/2.8/3.3/3.45',[round(float(PC.pt(s,PC.abscisse(s,x=x),1,0)[1]),3) for x in (0.01,2.45,2.8,3.3,3.45)])
print('l en x=3.45',PC.abscisse(50,x=3.45),'x=4.25',PC.abscisse(50,x=4.25),'l bas porte',PC.abscisse(35,y=PC.yd(35)),PC.abscisse(68,y=PC.yd(68)))
