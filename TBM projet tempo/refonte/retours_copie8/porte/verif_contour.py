import sys; sys.path[:0]=["refonte/porte6/src"]; import numpy as np, peau as K, pieces6_prise as PR, pieces6_porte as M
c=PR.contour(); R=K.C("porte_pilote"); l=c.stations(6); d=-R.proche(c.a(l))[1]; print("contour long %.0f, bord de porte mini %.1f mm"%(c.longueur_mm,d.min()))
q=c.a(l); n=c.normale(l); a=np.arctan2(n[:,1],n[:,0]); da=np.abs((np.diff(a)+np.pi)%(2*np.pi)-np.pi); print("coude maxi par 6 mm (deg) %.1f"%np.degrees(da.max()))
for i,(q0,r) in enumerate(M.places_voyants()[:3]): print("voyant",i,"au pli %.1f"%np.atleast_1d(c.proche(np.atleast_2d(q0))[1])[0],"au bord %.1f"%-np.atleast_1d(R.proche(np.atleast_2d(q0))[1])[0],"r",r)
m,l2,x,n2=PR._ordinaire(1); G=m.V.reshape(12,n2+1,3); s=np.linalg.norm(np.diff(G,axis=0),axis=2).sum(0)*25.4
for v in range(-50,900,75): k=np.abs(x-v).argmin(); print("x",v,"largeur ebrasement %.0f"%s[k],end=" | ")
