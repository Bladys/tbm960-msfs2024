# largeur du cable et ellipse du tambour sur la photo BAS 2148706 (pixels d'origine)
from PIL import Image
import numpy as np
im=np.asarray(Image.open(r"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/bas_N101NX/commande_spoiler_LH_2148706.jpg").convert("L")).astype(float)
from scipy.ndimage import map_coordinates
def travers(p,q,larg=22,n=9):
    # profil moyen perpendiculaire au segment p->q
    p=np.array(p,float); q=np.array(q,float); d=(q-p)/np.linalg.norm(q-p); nrm=np.array([-d[1],d[0]])
    s=np.arange(-larg,larg+.01,.25); acc=[]
    for t in np.linspace(0,1,n):
        c=p+t*(q-p); pts=c[:,None]+nrm[:,None]*s
        acc.append(map_coordinates(im,[pts[1],pts[0]],order=1))
    m=np.mean(acc,axis=0); lo=np.percentile(m,10); hi=m.max(); th=(lo+hi)/2
    k=np.where(m>th)[0]; 
    # plus long bloc
    bl=np.split(k,np.where(np.diff(k)>1)[0]+1); b=max(bl,key=len)
    return (b[-1]-b[0])*.25, lo, hi
for nm,p,q in (("brin droit",(648,508),(690,545)),("brin gauche",(383,415),(400,350)),("boucle droite bas",(790,600),(830,612)),("boucle gauche, brin seul",(258,300),(300,325)),("brin haut droit",(440,380),(420,350))):
    print(nm, "largeur %.1f px  fond %.0f  haut %.0f"%travers(p,q))
# points du contour avant du tambour releves sur la grille (bord exterieur de la jante)
P=np.array([(332,540),(336,505),(352,470),(380,437),(420,416),(455,409),(480,407),(520,410),(560,424),(600,452),(625,485),(637,520),(640,550),(633,590),(620,620),(598,652),(440,698),(470,704),(500,704),(520,701),(400,678),(365,645),(345,610),(334,575)],float)
x,y=P[:,0]-485,P[:,1]-555
A=np.c_[x*x,x*y,y*y,x,y]; c=np.linalg.lstsq(A,np.ones(len(x)),rcond=None)[0]
M=np.array([[c[0],c[1]/2],[c[1]/2,c[2]]]); b=c[3:5]; ctr=-np.linalg.solve(2*M,b); k=1+ctr@M@ctr
w,v=np.linalg.eigh(M/k); ax=1/np.sqrt(w); print("ellipse centre",ctr+[485,555],"demi-axes",ax,"direction grand axe",v[:,np.argmax(ax)])
