from repere import *
sg=lambda x,y:(1820.5+x/4,3174.2+y/4); inv=lambda q:((q[0]-1820.5)*4,(q[1]-3174.2)*4); isd=lambda q:((q[0]-1960.5)*4.5,(q[1]-3214.2)*4.5)
def ou(nom,P): print("%-40s zg (%.0f, %.0f)  zd (%.0f, %.0f)"%(nom,*inv(pxL0(P)),*isd(pxL0(P))))
def pxL0(P): return px(np.array(P,float))[0]
for z in (2.45,2.60,2.72):
    for y in (17.92,16.40):
        for x in (-.23,-.5,.62): ou("boulon X %.2f Y %.2f Z %.2f"%(x,y,z),(x,y,z))
ech=np.linalg.norm(pxL0((0,17,2.7))-pxL0((0,18,2.7))); print("px par pouce, vertical :",ech,"horizontal :",np.linalg.norm(pxL0((0,17,2.7))-pxL0((1,17,2.7))),"en Z :",pxL0((0,17,2.7))-pxL0((0,17,1.7)))
for X,q,nom in ((-.23,(235,325),"rondelle haute, centre"),(-.23,(233,1125),"rondelle basse, centre"),(.62,(640,1117),"rondelle de tete basse"),(.62,(690,1115),"tete basse"),(-.5,(90,320),"bout haut"),(-.55,(75,1118),"bout bas")):
    o,dd=rayon([sg(*q)]); s=(np.array([2.45,2.6,2.72])-o[2])/dd[0,2]; P=o+dd[0]*s[:,None]; print(nom,"pour Z = 2.45, 2.60, 2.72 :",np.round(P,3).tolist())
