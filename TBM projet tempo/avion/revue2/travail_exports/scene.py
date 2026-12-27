import sys,re
from gl import *;from rast import *
TAB=np.array([[1000,0,0],[2500,.7,1.0],[5000,1.4,2.0],[30000,8.5,12],[60000,17,24],[150000,42.4,60],[250000,70.7,100],[500000,100,141.4],[1000000,141.2,199.7],[2000000,199.6,282.2]])
XMLS={m:[float(x) for x in re.findall(r'minSize="([\d.]+)"',open(M+'TBM960_%s.xml'%m,encoding='utf8').read())] for m in LODS}
SOM={'HELICE':[92675,47222,12957,3189,288],'CAPOT':[114220,43355,13478,1884,610],'MOTEUR':[628854,171246,88063,31165,8131,146],'TRAIN':[226705,67049,18089,5135,2203],'FUSELAGE':[571917,143729,35196,13194,5025]}
SPH={}
for m in LODS:
    P=np.concatenate([p['P'] for p in G(m,LODS[m]-1).prims()]) if m!='FUSELAGE' else np.concatenate([p['P'] for p in G(m,2).prims()])
    a,b=P.min(0),P.max(0);SPH[m]=((a+b)/2,np.linalg.norm(b-a))   # sphere de la boite : diametre = diagonale
def eff(m,colonne=2):
    r=[]
    for k,x in enumerate(XMLS[m]):
        t=np.interp(SOM[m][k],TAB[:,0],TAB[:,colonne]);r.append(max(x,t) if k<len(XMLS[m])-1 else 0.1)
    return r
def niveau(m,oeil,foc_rel,colonne=2):
    """foc_rel = 1/(2 tan(fov/2)) ; taille en % de la hauteur"""
    c,D=SPH[m];d=np.linalg.norm(np.asarray(oeil)-c);t=100*D*foc_rel/d
    e=eff(m,colonne)
    for k,x in enumerate(e):
        if t>=x: return k,t
    return len(e)-1,t
if __name__=='__main__':
    for m in LODS: print(m,'sphere centre',SPH[m][0].round(2),'diam %.2f m'%SPH[m][1],'XML',XMLS[m],'effectif High',np.round(eff(m,2),1),'Ultra',np.round(eff(m,1),1))
    fr=1/(2*np.tan(np.radians(45)/2))
    for d in (2,3,4,5,6,8,10,12,15,20,25,30,40,60,80,100,130,200,280,400):
        o=np.array([0.62,0.18,0.0]);o/=np.linalg.norm(o);e=np.array([0,0,-5.0])+d*np.array([0.75,0.2,0.6])/np.linalg.norm([0.75,0.2,0.6])
        print(d,{m:niveau(m,e,fr) and (niveau(m,e,fr)[0],round(niveau(m,e,fr)[1],1)) for m in LODS})
