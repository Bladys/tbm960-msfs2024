exec(open("refonte/retours_copie8/rebord/croise.py",encoding="utf-8").read().split('res={}')[0]); from PIL import Image; from scipy.ndimage import gaussian_filter
def bord(ph,G_,s,r):                                          # accroche le trait au vrai changement de ton, a r px pres
    im=gaussian_filter(np.asarray(Image.open(ph).convert("L"),float),s); O=[]
    X=np.array(G_,float)
    for x in np.linspace(X[0,0],X[-1,0],22):
        y=np.interp(x,X[:,0],X[:,1]); yy=np.arange(y-r,y+r,.25); from scipy.ndimage import map_coordinates as mc; v_=mc(im,[yy,np.full(len(yy),x)],order=1); g=np.gradient(v_); O.append((x,yy[np.argmin(g)],-g.min()*4))
    return np.array(O)
T14=[(59,1457),(90,1448),(146,1425),(224,1400),(285,1395),(340,1392),(424,1387),(480,1381),(515,1375),(600,1361),(680,1352)]; T96=[(682,624),(755,585),(845,537),(936,487),(1005,453),(1073,417),(1160,371)]
def sur_peau(w,p):                                            # rayon de la photo coupe avec la peau
    from scipy.optimize import least_squares
    f=lambda z: (proj(w,K.point(K.flanc(np.array([z[1]]),np.array([z[0]]),1)))[0]-p)
    s=least_squares(f,[-130.,9.5],bounds=([-146,3],[-112,14])); return s.x if s.cost<.5 else [np.nan]*2
for nom,w,ph,t,s,r in (("p14",w1,"refonte/retours_copie8/photos/p14.jpg",T14,1.2,9),("N964BL",w2,"refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg",T96,1.5,9)):
    B=bord(ph,t,s,r); Q=np.array([sur_peau(w,b[:2]) for b in B]); o=np.argsort(Q[:,0]); print(nom,"a, y vrai, y nous, ecart mm, force"); print(np.c_[Q[o],K._y_ceinture(Q[o,0]),(Q[o,1]-K._y_ceinture(Q[o,0]))*25.4,B[o,2]][::1])
