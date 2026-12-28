f="refonte/retours_copie8/plafond/vue_plafond.py"; L=open(f,encoding="utf-8").read().split("\n"); t="\n".join(L[:5])+'''
SU=[i for i,n in enumerate(nm) if n.startswith("SUP_") and not n.startswith("SUP_03")]; X=S.P[np.isin(S.M,SU)].reshape(-1,3); print("sup",X.min(0).round(3),X.max(0).round(3))
QUI=dict(tout=((0,.36,-3.95),(0,.77,-3.39),.42),gauche=((.17,.50,-3.72),(.175,.765,-3.39),.27),milieu=((0,.50,-3.74),(0,.78,-3.39),.27),droite=((-.17,.50,-3.72),(-.175,.765,-3.39),.27))
for n in A:
    o,t,f=QUI[n]; o,t=np.array(o,float),np.array(t,float); a=(t-o)/np.linalg.norm(t-o); r=np.array([-1.,0,0]); r-=a*(a@r); r/=np.linalg.norm(r); rend(S,camera(o,a,r,f),1300,760,T+"refonte/retours_copie8/plafond/%s_%s.jpg"%(SUF,n),soleil=(.2,-.9,-.4),mode="jeu",ombres=False); print(n,flush=True)
'''; t=t.replace('A=sys.argv[1:]; sys.argv','A=sys.argv[2:]; SUF=sys.argv[1]; sys.argv').replace('PR=T+"cockpit_d/integration/final/projet/"','PR=T+("cockpit_d/integration/final/projet/" if SUF=="apres" else "refonte/retours_copie8/plafond/avant_projet/")') if False else t.replace('A=sys.argv[1:]; sys.argv','SUF=sys.argv[1]; A=sys.argv[2:]; sys.argv')
open(f,"w",encoding="utf-8",newline="\n").write(t)
