# rend le module avec les cameras que j'ai calees : lh1..4, rh1..4 (attache gauche ; photos lh retournees) et hl (image du fabricant)
# blender --background --python voir_cale.py -- <blend> <dossier> vues=lh1,rh2 [options de voir_train : seul, cache, gris, ech]
import sys, json, math, os
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; A=sys.argv[sys.argv.index("--")+1:]; mes=dict(a.split("=",1) for a in A[2:]); VUES=mes.pop("vues").split(","); K2=int(mes.pop("ech2","2")); CALE=mes.pop("cale","")  # cale=mes.pop : "platine" pose la platine du modele sur celle des photos
sys.argv=["x","--",A[0],A[1]]+["%s=%s"%k for k in mes.items()]; __file__=W+"/train/src/voir_train.py"; exec(compile(open(__file__,encoding="utf-8").read(),__file__,"exec"))
def rv(w):
    w=np.array(w,float); a=np.linalg.norm(w); k=w/a; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(a)*X+(1-math.cos(a))*X@X
def pose_cam(R,t,f,w,h,cx,cy,centre):
    R,t=Matrix(np.asarray(R).tolist()),Vector(np.asarray(t).tolist()); pos=-(R.transposed()@t); M=(VB3@R.transposed()@Matrix(((1,0,0),(0,-1,0),(0,0,-1)))).to_4x4(); M.translation=(VB3@pos)*IN; cam.matrix_world=M
    cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=f/w*36; cam.data.shift_x=.5-cx/w; cam.data.shift_y=(cy-h/2)/w; ce=Vector(centre); lumiere(centre,(pos-ce).normalized(),18)
J=json.load(open(W+"/train/travail/verin/faisceau_att3.json")); L=json.load(open(W+"/train/travail/verin/repere_anneau.json")); Lm,C0=np.array(L["L"]),np.array(L["C0"]); H2T=np.array(K.H2T); cT=np.array([6.9,K.PIVOT_T[1],K.PIVOT_T[2]])
SC.render.film_transparent=bool(mes.get("alpha"))
if CALE=="platine":
    import pieces_train_verin as PV; q=json.load(open(W+"/train/travail/verin/repere_platine.json")); G=np.array(q["axes"]).T; oG=np.array(q["o"]); MPr,MPo=PV.MP[:3,:3],PV.MP[:3,3]; S_=G@MPr.T
for v in VUES:
    if v=="hl":
        h=json.load(open(W+"/train/travail/verin/cale_hl.json"))["cam"]; V0=np.array(K.VERIN_AR); ax=np.array(K.AXE_VERIN)-V0; ax/=np.linalg.norm(ax); x=np.array([0,1.,0])-ax[1]*ax; x/=np.linalg.norm(x); MV=np.stack([x,np.cross(ax,x),ax],1); D=2*K.R_VERIN
        R=rv(h[1:4])@MV.T; t=np.array(h[4:7])*D-R@V0; pose_cam(R,t,1000*h[0],2560,1280,1280,640,V0+ax*9); rend(os.path.join(OUT,"c_hl.png"),2560,1280); continue
    if v.startswith("gp_"):                                                    # gros plans du noeud (cale_gp.py), repere T
        g=json.load(open(W+"/train/travail/verin/cale_gp.json"))[v[3:]]; Rg=np.array(g["R"]); pose_cam(Rg@H2T[:3,:3],Rg@H2T[:3,3]+np.array(g["t"]),g["f"]*K2,950*K2,712*K2,475*K2,356*K2,[6.9,-20,-52]); rend(os.path.join(OUT,"c_%s.png"%v),950*K2,712*K2); continue
    p=J["poses"][v]; R0=rv(p[:3]); t0=np.array(p[3:6]); Rq=R0@Lm.T; tq=R0@C0+t0; R=Rq@H2T[:3,:3]; t=Rq@(H2T[:3,3]-cT)+tq; ce=[6.9,-19,-58]
    if CALE=="platine": R=R0@S_; t=R0@(oG-S_@MPo)+t0; ce=list(MPo)
    nom="c_%s%s.png"%(v,"_pl" if CALE else ""); pose_cam(R,t,J["f"]*K2,950*K2,712*K2,475*K2,356*K2,ce); rend(os.path.join(OUT,nom),950*K2,712*K2)
