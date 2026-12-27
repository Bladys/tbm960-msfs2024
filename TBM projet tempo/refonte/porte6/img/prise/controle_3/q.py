exec(open("sec.py").read().split("def dessine")[0])
ss=coupe(Gm["v"],Gm["tv"],lc)
S=[s for s in ss if s[0][0]>8 and s[0][1]<2]
print(len(S))
for a,b,i in S[::max(1,len(S)//6)]:
    X=Gm["v"][Gm["tv"][i]]; q,e=K.vers_carte(X); _,d=vit.proche(q)
    print("tri",i,"mat",Gm["m"][i],"comp",L[i],"seg",np.round(a,1),np.round(b,1),"H",X.mean(0).round(2),"e(S) mm",e.round(1),"dist vitre",d.round(1))
