from ang import *
for x0,d0 in ((3.365,.06),(3.365,.16),(3.45,.16),(3.52,.22),(3.60,.30)):
    best=[]
    for deg in np.arange(86,90.6,.5):
        al=[]; sg=[]
        for im in ims:
            e0,_=mesure(im,deg,x0,d0,E0,30); e1,_=mesure(im,deg,x0,d0,E1,30); e=np.where(np.abs(e0)<np.abs(e1),e0,e1); al.append(float(np.nanmean(np.abs(e)))); sg.append(round(float(np.nanmedian(e)),1))
        best.append((round(float(np.mean(al)),2),float(deg),sg))
    print(x0,d0,sorted(best)[:3])
