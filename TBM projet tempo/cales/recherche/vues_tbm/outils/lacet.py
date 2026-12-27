import sys,numpy as np; sys.path.insert(0,sys.path[0])
from cam import *
def dirpx(ph,x0,x1,y,a,lac):
    L=x1-x0; P=proj(ph,[[x0,y,a+0],[x1,y,a+np.tan(np.radians(lac))*L]]); d=P[1]-P[0]; return d,np.degrees(np.arctan2(d[1],d[0])),np.hypot(*d)
# direction des bandes / nervures dans l'image selon le lacet du bloc
for nom,ph,x0,x1,y,a in (("D avant","fhahf651",-82.2,-70.4,-49.,-151.45),("D avant","fhahf554",-82.2,-70.4,-49.,-151.45),("D arriere","fhahf651",-82.2,-70.4,-49.,-170.5),("G avant","fhahf651",68.4,80.2,-50.5,-146.6),("G avant","fhahf554",68.4,80.2,-50.5,-146.6)):
    print(nom,ph,{l:tuple(np.round([*dirpx(ph,x0,x1,y,a,l)[0],dirpx(ph,x0,x1,y,a,l)[1],dirpx(ph,x0,x1,y,a,l)[2]],1)) for l in (-10,-5,0,5,10)})
X=coupe("fhahf651",[(1749.4,1499.2)],[1,0,0],-70.4); print("disque arriere droit",X.round(2))
print("bande D avant 651 : pente mesuree", np.degrees(np.arctan2(1497.7-1489.2,1613.5-1600.5)), " 554 :",np.degrees(np.arctan2(1470.5-1464,1590.5-1583.8)))
