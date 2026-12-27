import sys; sys.path.insert(0,r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction")
import numpy as np, math
from scipy.optimize import least_squares
from homo import homographie, ap, RING
np.set_printoptions(precision=3,suppress=True,linewidth=160)
img=dict(h1=(298.7,413.3),h2=(331.5,453.7),h4=(615.7,420.5),h3=(512.5,222.7))
ext=np.array([(320,241),(330,231),(340,222.5),(350,215),(360,208),(370,202),(380,197),(390,192.5),(400,189),(420,183.5),(440,180),(460,178.5),(480,179.5),(500,182.5),(520,187),(540,194),(560,204),(580,216),(600,232),(610,242),(620,253),(630,267)],float)
inn=np.array([(372,297),(380,287.5),(390,278),(400,271),(410,265),(420,260.5),(430,257.5),(440,255),(460,253.5),(470,253.5),(480,254.5),(500,258),(520,266),(540,277.5),(560,295),(570,307.5)],float)
k=list(img); I=np.array([img[i] for i in k]); R=np.array([RING[i] for i in k]); H0=homographie(I,R); H0/=H0[2,2]
def res(p):
    H=np.r_[p[:8],1].reshape(3,3); a=(ap(H,I)-R).ravel()/.006; e=np.hypot(*ap(H,ext).T)-p[8]; i=np.hypot(*ap(H,inn).T)-p[9]; return np.r_[a,e/.012,i/.012,(p[8]-2.12)/.03,(p[9]-1.38)/.03]
s=least_squares(res,np.r_[H0.ravel()[:8],2.12,1.38],x_scale=np.r_[np.abs(H0.ravel()[:8])+1e-6,1,1]); H=np.r_[s.x[:8],1].reshape(3,3)
print("Ro,Ri",s.x[8:],"residus trous",ap(H,I)-R); print("ext",np.hypot(*ap(H,ext).T)); print("int",np.hypot(*ap(H,inn).T))
gauche_ar=[(20,259.5),(60,266),(100,270.5),(150,282.5),(200,293),(230,297),(245,298.5),(260,296),(270,292),(280,286),(290,278),(300,268),(310,256.5),(320,245)]
droite_ar=[(640,287),(650,318),(660,335),(670,346),(680,353),(690,358),(700,360.5),(720,364),(740,369),(760,372.5),(780,376.5),(820,384),(860,390.5),(900,397),(910,399)]
droite_bout=[(911,400),(904,434)]
droite_av=[(904,434),(890,443.5),(870,454),(850,464),(830,472),(800,482),(780,487),(760,490.5),(745,490.5),(740,489),(720,480.5),(700,472.5),(680,464),(670,460),(660,455.5),(650,452),(640,451),(630,452.5),(620,455.5),(612,456),(600,453.5),(590,448),(582,440),(578,430),(577,420),(578,410),(581,400),(584,390),(585.5,375),(585,360),(584,345)]
gauche_int=[(344,350),(343,360),(344,380),(347,395),(351,410),(357,423),(362,433),(366,443),(368,455),(366,465),(361,474),(353,482),(343,487.5),(333,490),(322,488.5),(312,484),(305,477),(300,471),(290,458.5),(280,446),(270,434),(260,421),(250,409.5),(240,397.5),(235,392),(228,386.5),(220,384),(210,382.5),(200,382.5),(180,382.5),(160,381.5),(150,380.5)]
gauche_av=[(150,380.5),(140,377),(130,373.5),(120,369.5),(110,363.5),(100,358),(90,351),(80,342.5),(70,334),(60,325),(50,316),(40,305),(30,292.5),(20,278.5),(18,272),(19,260)]
# angle du bord arriere : droite commune aux deux bras
A=np.array([(60,266),(100,270.5),(150,282.5),(200,293),(720,364),(780,376.5),(820,384),(860,390.5),(900,397)]); q=ap(H,A); c=q.mean(0); d=np.linalg.svd(q-c)[2][0]; print("direction commune",math.degrees(math.atan2(d[1],d[0])), "ecarts",(q-c)@np.array([-d[1],d[0]]))
def cadre(H,ang):                                   # ang : angle de l'arriere de l'avion dans le repere de la bague
    a=math.radians(ang); ar=np.array([math.cos(a),math.sin(a)]); g=np.array([math.sin(a),-math.cos(a)])      # arriere ; gauche de l'avion = a droite de l'arriere vu de dessus
    return lambda P:(lambda q:np.c_[q@g,-(q@ar)])(ap(H,P))
ang=math.degrees(math.atan2(d[1],d[0])); ang=(ang+90) if math.cos(math.radians(ang+90))>0 else ang-90; print("arriere a",ang)
f=cadre(H,ang)
if __name__=="__main__":
    print("trous X,Z",dict(zip(k,f(I).tolist())))
    for n in "gauche_ar droite_ar droite_bout droite_av gauche_int gauche_av".split(): print(n); print(np.c_[np.array(globals()[n]),f(globals()[n])])
