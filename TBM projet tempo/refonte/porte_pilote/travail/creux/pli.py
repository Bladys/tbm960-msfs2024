exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
o=np.array([18.47,24.48,-131.72]); r=REL(o[None])[:,0]; print("voyant haut u a d e w",r[:5].round(2),"s",round(abs_ex(o),2)); t2b,t2=P._REL[0].t2b,P._REL[0]
# coupes en travers, au droit du voyant et 1,2 in plus haut : profondeur de la face, sa pente et sa courbure
for s in (74.0,75,76,77):
    q,w,_=au([s]); e=np.arange(-3.2,.31,.1); X=q+e[:,None]*w; D=t2.lit2(t2b,X).astype(float)  # colonnes : e w ec ef pc pf pw D db dl li le pl kl tl
    full=np.zeros((18,len(e))); full[3]=D[:,0]; full[10]=D[:,7]; full[14]=D[:,11]; full[15]=D[:,12]; full[16]=D[:,13]; full[17]=D[:,14]; z,m=face_c(full)
    print("s",s,"e | D | face | pente*100 | courbure"); p=np.gradient(z,.1); c=np.gradient(p,.1)
    print(" ".join("%.1f:%.2f/%.2f/%d/%.1f"%(a,b,c_,d*100,k) for a,b,c_,d,k in zip(e,D[:,7],z,p,c)))
