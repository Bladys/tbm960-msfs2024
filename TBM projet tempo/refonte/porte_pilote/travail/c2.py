exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
B=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json")); A=np.array(B["arete"]); pa=np.array(B["prof_arete"]); r=REL(A); s=LS[((r[:2].T[:,None]-CF)**2).sum(2).argmin(1)]
print("arete:  y  s  e  d  prof | face D, chant actuel e a d=-prof, profil")
ee=np.arange(-3.,1.2,.02)
for i in range(0,len(A),14):
    q,w,_=au([s[i]]); out=[]
    for d in (-pa[i],-pa[i]-.2,-pa[i]+.2):
        g=f_haut(K.point(q+ee[:,None]*w,d),2); k=np.nonzero(g<=0)[0]; out.append("%.2f"%ee[k.max()] if len(k) else "-")
    # profondeur de la face a quelques e
    fd=[]
    for e in (-.3,-.6,-.9,-1.2,-1.6,-2.0,-2.5):
        rr=REL(K.point(q+e*w,-3.0)); fd.append("%.2f"%rr[10,0])
    # largeur jusqu'a la levre de glace
    print("%5.2f s%6.2f e%5.2f d%5.2f p%4.2f | chant %s | D(e=-.3,-.6,-.9,-1.2,-1.6,-2,-2.5) %s | w %.2f"%(A[i,1],s[i],r[3,i],r[2,i],pa[i]," ".join(out)," ".join(fd),r[4,i]))
