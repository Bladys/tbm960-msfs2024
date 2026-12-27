import json, numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_ouvrants/"
A={"PORTE_CABINE":"PORTE_CABINE","PORTE_PILOTE":"PORTE_PILOTE","PORTE_COFFRE":"COFFRE_AVANT","TRAPPE_GPU":"PRISE_DE_PARC","ISSUE_SECOURS":"ISSUE_SECOURS","TRAPPE_OXYGENE":"PORTE_OXYGENE"}
V=[("q07_porte_cab_dedans",(36,42,-218),(.45,-.86,.24),62,.8,1000,dict(PORTE_CABINE=1),70),
("q12_soute_ouverte",(27,-3,-81),(.80,.10,.55),50,.85,1000,dict(PORTE_COFFRE=1,TRAPPE_GPU=1),70),
("q13_gpu",(23,-24,-67),(.80,.05,.60),30,.9,1000,dict(PORTE_COFFRE=1,TRAPPE_GPU=1),70),
("q10_montant_pil",(23.5,16,-143),(.70,.05,.72),34,.9,1000,dict(PORTE_PILOTE=1),70),
("q23_levier_ferme",(22,10,-219),(-1,.25,.10),16,.85,1100,{},40),
("q24_poignee_pil",(26,5.5,-129.5),(1,.10,.25),14,.7,1100,{},70),
("q25_phare",(26,-5,-127.5),(1,.05,.2),9,.8,1100,{},70),
("q30_embrasure",(38,21,-117.5),(.30,-.12,-.95),20,.6,1200,dict(PORTE_PILOTE=1),70),
("q31_accoudoir",(41,2,-117.5),(.30,.25,-.95),18,.6,1200,dict(PORTE_PILOTE=1),70),
("q28_oxy",(-26,-16,-207),(-.95,.05,-.25),26,.8,1100,dict(TRAPPE_OXYGENE=1),70),
("q16_issue_dedans",(-14,6,-189),(.9,.3,.1),50,.8,1000,dict(ISSUE_SECOURS=1),24)]
R=[]
for n,c,d,l,r,L,e,fo in V:
    im=np.asarray(Image.open(T+n+".png").convert("RGB")).astype(int); m=(im[:,:,0]>240)&(im[:,:,1]<8)&(im[:,:,2]>240); lb,k=nd.label(nd.binary_dilation(m,iterations=2)); 
    if not k: continue
    t=nd.sum(m,lb,range(1,k+1)); o=np.argsort(-t)[:7]; px=[]
    for i in o:
        if t[i]<18: continue
        ys,xs=np.where((lb==i+1)&m); j=np.argmin((xs-np.median(xs))**2+(ys-np.median(ys))**2); px.append("%d:%d"%(xs[j],ys[j])); print(n,"tache %d px"%t[i],"en",xs[j],ys[j])
    if px: R.append(dict(nom=n+"_quoi",centre=c,d=d,large=l,ratio=r,L=L,focale=fo,etat={A[a]:100*b for a,b in e.items()},quoi=",".join(px)))
open(T+"demandes4.jsonl","w",encoding="utf-8").write("\n".join(json.dumps(x) for x in R)+"\n")
open(T+"demandes3.jsonl","a",encoding="utf-8").write("\n".join(json.dumps(x) for x in R)+"\n")
