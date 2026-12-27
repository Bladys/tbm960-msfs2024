import sys, os
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[1],A[2]]; sys.dont_write_bytecode=True
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
O,n=G.plan_bout("saumon"); n=np.asarray(n,float)/np.linalg.norm(n); X=np.cross(n,[0,1.0,0]); X/=np.linalg.norm(X); Y=np.cross(n,X); Y=Y if Y[1]>0 else -Y; X=np.cross(Y,n); O=np.asarray(O,float); print("RES O",O.round(3).tolist(),"n",n.round(4).tolist(),"X",X.round(4).tolist(),"Y",Y.round(4).tolist(),"ail_E",G.AILERON_E)
for nom in ("AILERON_BRAS","AILERON_BRAS_VIS","AILERON_TRESSE","AILERON_GUIGNOL","AILERON_GUIGNOL_VIS","COMMANDE_BIELLE_POUSSANTE","COMMANDE_RENVOI_EXT","AILERON_CORPS_G","AILE_LONGERON_AR","AILE_LONGERON_SEMELLES"):
    o=bpy.data.objects.get(nom)
    if o is None: print("RES absent",nom); continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; g=o["os"] if o["os"] in K.GROUPES else FA.RACINE; lo=np.full(3,1e9); hi=-lo; loz=np.full(3,1e9); hiz=-loz
    for e,et in FA.JEUX["aileron"]+[("neutre",{})]:
        M=K.etat(**et).get(g); d=c if M is None else c@np.array(M)[:3,:3].T+np.array(M)[:3,3]; l=(d-O)@np.stack([X,Y,n],1); lo=np.minimum(lo,l.min(0)); hi=np.maximum(hi,l.max(0)); m=l[:,2]>.05
        if m.any(): loz=np.minimum(loz,l[m].min(0)); hiz=np.maximum(hiz,l[m].max(0))
    print("RES",nom,"tout",lo.round(2).tolist(),hi.round(2).tolist(),"dehors",loz.round(2).tolist(),hiz.round(2).tolist())
def loc(x,y,a): return ((np.array([x,y,a])-O)@np.stack([X,Y,n],1)).round(2).tolist()
for a in (-159.7,-161,-162.8,-165,-167.8,-168.2): 
    xb,xh=float(np.ravel(G.x_bout("saumon",np.array([a]),"b"))[0]),float(np.ravel(G.x_bout("saumon",np.array([a]),"h"))[0]); print("RES a",a,"local bas",loc(xb,float(np.ravel(G.y_bas(xb,np.array([a])))[0]),a),"haut",loc(xh,float(np.ravel(G.y_haut(xh,np.array([a])))[0]),a))
sys.path.insert(0,A[2]); import pieces_aile_saumon as Z
for q in (239.5,240.5,241.5,242.5):
    v=np.linspace(-17,17,201); P=Z.pt(np.full(201,q),v); l=(P-O)@np.stack([X,Y,n],1); 
    for sgn,nm in ((v>0,"dessous"),(v<0,"dessus")):
        s=l[sgn]; i=[int(np.argmin(np.abs(P[sgn][:,2]-a))) for a in (-160,-162.8,-165,-168)]; print("RES q",q,nm,[s[j].round(2).tolist() for j in i])
