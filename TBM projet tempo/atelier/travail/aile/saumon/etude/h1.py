import sys; exec(open(sys.argv[2]+"/hcam.py",encoding="utf-8").read())
for n,sg in (("n960dh",1),("fhahf651",1),("fhahf554",1),("n961pg",-1),("oeemh",1)):
    C=Cam(n); X=np.array([[230.7,2.5,-133.2],[242,3.7,-142],[252.6,23.5,-175],[252.6,23.5,-184.8],[240,1.3,-177.6]]); print(n,pj(C,X,sg).round(0).tolist())
