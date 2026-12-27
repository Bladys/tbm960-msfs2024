# -*- coding: utf-8 -*-
"""La vignette de remorquage (rapport du manuel : 1262 x 948 au filet, texte a 0,455) sert de mire : la camera de 3l95vt est-elle compatible avec elle ?"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from m_cam import *
xr=np.array(json.load(open(W+"travail/trappes/cam3l.json")))
LF,HF=1262.,948.                                                      # filet exterieur du dessin du manuel
MAR=30.                                                               # marge blanche autour du filet
VIG={"hav":((-MAR,-MAR),(166,440),1.5),"bav":((-MAR,HF+MAR),(194,578),1.5),"bar":((LF+MAR,HF+MAR),(223,625),3),
     "t1d":((.455*LF,.289*HF),(188.5,505),2),"t1f":((.868*LF,.289*HF),(199,527),3),"t5d":((.455*LF,.668*HF),(199,555),2),"t5f":((.908*LF,.668*HF),(211,575),2.5),
     "28g":(((258-38)/1.,(138-28)/1.),(172.5,458),2.5),"28d":(((410-38)/1.,(138-28)/1.),(178,468),2.5)}
def res2(z,sig,rap,detail=False,poids=1.0):
    """z : 9 parametres de camera/portes, puis u0, b0 (coin avant haut du filet), e (pouces par unite), v plateau"""
    x=z[:9]; u0,b0,e,v=z[9:13]; g=res(x,True,0.0); s=sig
    g["reg"]=np.r_[x[:3]/s[0],x[3:6]/s[1],x[6]/s[2],(x[7]-86.6)/3,(x[8]-75.7)/3]
    for k,((X,Y),p,sg) in VIG.items(): g["v_"+k]=poids*(pjc(pt3(-1,u0+Y*e,v,b0+X*e*rap,x[8]),x)[0]-np.array(p,float))/sg
    g["v"]=np.array([(v-.72)/.05]); return g if detail else np.concatenate(list(g.values()))
if __name__=="__main__":
    for nom,sig,rap in (("a priori serres, vignette libre",(1.,1.,.03),None),("a priori serres, rapport 1,33",(1.,1.,.03),1.),("larges, rapport 1,33",(5.,8.,.25),1.),("larges, rapport libre",(5.,8.,.25),None),("tres larges, 1,33",(15.,30.,.6),1.)):
        lib=rap is None; z0=np.r_[xr,2.1,2.0,.0022,.72]; 
        if lib: f=lambda q: res2(q[:13],sig,q[13]); s=least_squares(f,np.r_[z0,.8],x_scale=np.r_[1,1,1,1,1,1,.05,1,1,.1,.2,.0003,.03,.2],diff_step=1e-4,loss="soft_l1",max_nfev=300)
        else: f=lambda q: res2(q,sig,rap); s=least_squares(f,z0,x_scale=np.r_[1,1,1,1,1,1,.05,1,1,.1,.2,.0003,.03],diff_step=1e-4,loss="soft_l1",max_nfev=300)
        q=s.x; r=res2(q[:13],sig,q[13] if lib else rap,True); x=q[:9]
        print("== %s : cout %.1f rapport %.2f | rot %s trans %s focale %+.2f portes %.1f %.1f | vignette haut u %.2f avant b %.2f, hauteur totale %.2f, largeur totale %.2f, v %.2f"%(nom,s.cost,(q[13] if lib else rap)*(LF+2*MAR)/(HF+2*MAR),np.round(x[:3],1),np.round(x[3:6],1),x[6],x[7],x[8],q[9]-MAR*q[11],q[10]-MAR*q[11]*(q[13] if lib else rap),(HF+2*MAR)*q[11],(LF+2*MAR)*q[11]*(q[13] if lib else rap),q[12]))
        print("    ","  ".join("%s %s"%(k,np.round(w_,1)) for k,w_ in r.items() if not k.startswith("reg")))
