import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, csv
from table_finale import *
g=np.radians(INC)
def H(y,X,Z): C=c(y)/.0254; return y/.0254,YQ(y)+C*(-(X-.25)*np.sin(g)+Z*np.cos(g)),AQ-C*((X-.25)*np.cos(g)+Z*np.sin(g))
print('axe de rotation des volets en H (x,y,a) :')
for y in (.82,.88,2.84,5.05,5.114): print('  |y| %.3f  (%.1f, %.2f, %.2f)  bras %.3f'%(y,*H(y,.780,-.217),(43.25-H(y,.780,-.217)[2])*.0254))
P=np.array([.780,-.217])
def tourne(q,d): t=np.radians(-d); return P+np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])@(np.array(q)-P)
print('bord de fuite volet en H'); 
for y in (.85,5.114):
    for d in (0,10,34): q=tourne((1,0),d); print('  |y| %.3f %2d deg (%.1f, %.2f, %.2f)'%(y,d,*H(y,*q)))
# winglet
W=[(0,6.417,6.385,5.550,5.793),(-.05,6.408,6.375,5.499,5.783),(-.10,6.399,6.361,5.449,5.765),(-.15,6.387,6.350,5.397,5.747),(-.20,6.378,6.341,5.349,5.728),(-.25,6.366,6.323,5.299,5.709),(-.30,6.353,6.310,5.250,5.692),(-.35,6.343,6.282,5.190,5.672),(-.40,6.325,6.240,5.135,5.650),(-.45,6.301,None,4.980,5.630),(-.47,6.289,None,4.900,5.622),(-.49,6.275,None,4.755,5.614)]
f=open(OUT+'table_winglet_960.csv','w',newline=''); w=csv.writer(f); w.writerow(['h_sous_sommet_m','y_ext_m','y_int_m','bras_BA','bras_BF','corde_m','H_x_ext','H_x_int','H_y','H_a_BA','H_a_BF'])
print('winglet : h | ext | int | BA | BF | corde | H x ext, x int, y, aBA, aBF')
for h,e,i,b,k in W:
    r=[h,e,i,b,k,round(k-b,3),round(e/.0254,1),None if i is None else round(i/.0254,1),round(23.5+h/.0254,1),round(float(aH(b)),1),round(float(aH(k)),1)]; w.writerow(r); print('  ',r)
f.close()
S=np.trapezoid([k-b for h,e,i,b,k in W if h>=-.41],[-h for h,*_ in W if h>=-.41]); print('surface laterale du winglet au dessus de l aile (h 0 a -.40) %.3f m2 ; /cos14 %.3f'%(S,S/np.cos(np.radians(13.9))))
print('fleche BA winglet %.1f deg, BF %.1f deg (dans le plan du winglet)'%(np.degrees(np.arctan((5.550-5.250)/(.30/np.cos(np.radians(13.9))))),np.degrees(np.arctan((5.793-5.692)/(.30/np.cos(np.radians(13.9)))))))
