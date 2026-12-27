f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail/cab_mouv.py"; s=open(f,encoding="utf-8").read()
a=s.index("        if n==\"ISSUE_REBORD\":\n            fx"); b=s.index("continue",a)
s=s[:a]+'''        if n=="ISSUE_REBORD":
            CH=np.array([(-193.15,19.40),(-192.33,19.45)]); ME=C._meubles(); CH=np.array(sorted([(-192.33,19.45)]+list(ME.CH_D))); Q=np.concatenate([Q*(1-w)+np.roll(Q,1,0)*w for w in (0,.5)]) if False else Q
            y=np.array([K._y_ceinture(v)-.02 for v in Q[:,2]]); av=(Q[:,2]>-172.568)&(Q[:,0]<-21.35); ar=(Q[:,2]<-192.339)&(-Q[:,0]>np.interp(Q[:,2],CH[:,0],CH[:,1])); g=(av|ar)&(Q[:,1]<y)&(Q[:,1]>y-.70)
            if g.any(): R.append((round(float(x),3),round(float(np.where(av,Q[:,2]+172.568,-192.339-Q[:,2])[g].max()*25.4),1),Q[g][0].round(2).tolist()))
            '''+s[b:]
open(f,"w",encoding="utf-8").write(s)
