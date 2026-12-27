exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
B=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json")); A=np.array(B["arete"]); pa=np.array(B["prof_arete"]); ba=np.array(B["prof_bande_actuelle"]); bv=np.array(B["prof_bande_voulue"]); r=REL(A); s=LS[((r[:2].T[:,None]-CF)**2).sum(2).argmin(1)]
for i in range(0,len(A),28):
    h=retour(habit(np.array([s[i]])),A[i:i+1,1]); h[...,1]=repli_(np.array([[s[i]]]),h[...,1]); h=h[0]
    print("y %5.2f s %5.2f e %.2f arete %.2f bande %.2f voulue %.2f  db %.2f  habillage a e : %.2f  HA %s"%(A[i,1],s[i],r[3,i],pa[i],ba[i],bv[i],r[11,i],np.interp(r[3,i],h[:9,0],h[:9,1]),np.round(h[3:9],2).tolist()))
# marchepied
g=[]
for y in np.arange(-3.4,.6,.5):
    row=[]
    for a in np.arange(-125,-118.9,1.0):
        x=np.linspace(21.5,26,200); rr=REL(np.stack([x,np.full(200,y),np.full(200,a)],1)); f=f_bas(np.stack([x,np.full(200,y),np.full(200,a)],1)); i=np.nonzero(rr[2]>rr[11])[0]
        row.append("%.2f/%.2f"%(x[i[0]] if len(i) else 99, x[np.nonzero(f<=0)[0][0]] if (f<=0).any() else 99))
    print("y %.1f dos/1re matiere"%y,row)
print("F",F.Y_TABLETTE,F.X_BAS)
p=levier_int()
for o in p:
    q=o["p"]
    if hasattr(q,"v"): v=np.array(q.v); print(o["nom"],v.min(0),v.max(0))
