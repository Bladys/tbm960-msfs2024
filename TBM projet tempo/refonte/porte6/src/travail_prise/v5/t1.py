# coupes de la glace, du joint, de l'ebrasement et du support de tablette aux stations des languettes
import pickle,sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/"; sys.dont_write_bytecode=True; sys.path.insert(0,T)
import peau as K, pieces6_porte as M; from PIL import Image,ImageDraw; IN=25.4
g_=open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/gl.py",encoding="utf-8").read(); exec(g_)
SUP=[(n,t) for n,m,t in Doc("TBM960_TABLETTE_LOD0.gltf").mailles({"TAB_PORTE":0,"TAB_CORPS":1.0,"TAB_GRIFFES":1.0}) if "ZONE" not in n]; print([(n,len(t),t.reshape(-1,3).min(0).round(2),t.reshape(-1,3).max(0).round(2)) for n,t in SUP])
V=[a for a in pickle.load(open(T+"travail_porte/voisins.pkl","rb")) if a[1]=="TABLETTE" and a[2] in("TAB_SUPPORT","TAB_GRIFFES")]
R=[r for r in pickle.load(open(T+"travail_prise/v4/blend.pkl","rb"))[0] if r[0] in("PP_GARNITURE_HAUT","PP_JOINT_GLACE")]
v=K.verre("vitre_porte"); L=[1335,1345,1355,1365,1375,1420,1433,1446,1459,1466]; E=12; w=44*E;h=40*E; im=Image.new("RGB",(w*5,h*2),"white"); D=ImageDraw.Draw(im)
def carte(P): q,p=K.vers_carte(P,"X"); l,d=v.proche(q); return l,d,p
pm=M.PATTES; M.PATTES=((1.,0.,0.),); jn=M.joint_glace("vitre_porte",12.0,9.2); M.PATTES=pm
BIG=im
for k,l0 in enumerate(L):
    im=Image.new('RGB',(w,h),'white'); D=ImageDraw.Draw(im)
    ox,oy=26*E,6*E; q=v.a([l0]); n=v.normale([l0]); O=K.exterieur(q,9.2)[0]; W=K.exterieur(q+n/IN,9.2)[0]-O; W/=np.linalg.norm(W); X=-K.normale(q,K._CX)[0]; T_=np.cross(W,X); T_/=np.linalg.norm(T_); X=np.cross(T_,W); X*=np.sign(X@-K.normale(q,K._CX)[0])
    for P,t,c,ep in [(t.reshape(-1,3),np.arange(len(t)*3).reshape(-1,3),(200,0,0),2) for n,t in SUP]+[(r[2],r[5],(0,0,0) if "JOINT" in r[0] else (0,140,0),2) for r in R]+[(jn.V,jn.triangles(),(0,0,255),1)]:
        Y=(P-O)[t]*IN; g=np.linalg.norm(Y,axis=2).min(1)<60; Y=Y[g]; s=Y@T_
        for a,b in zip(Y,s):
            e=[a[i]+(a[(i+1)%3]-a[i])*(b[i]/(b[i]-b[(i+1)%3])) for i in range(3) if (b[i]<0)!=(b[(i+1)%3]<0)]
            if len(e)==2: D.line([(ox+e[0]@W*E,oy-e[0]@X*E),(ox+e[1]@W*E,oy-e[1]@X*E)],fill=c,width=ep)
    D.text((5,5),"l %d"%l0,fill=(0,0,0)); D.rectangle([0,0,w-1,h-1],outline=(180,180,180)); BIG.paste(im,((k%5)*w,(k//5)*h))
BIG.save(T+"travail_prise/v5/t1.png")
