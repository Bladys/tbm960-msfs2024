# rayons inverses des deux photos calees : point de la photo -> point (u, d, h) dans un plan u = a + b d, h = cste ou d = cste
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile','C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe']
import redresse as rd, cotes_aile as G
np.set_printoptions(suppress=True,precision=2,linewidth=170)
f,n,A,s,O=rd.CB; Rb=np.stack([n,A,s]); cb=-Rb@O-np.array([0,0,rd.H0B])
cg=rd.cg; V=rd.V; Rm=cg.base(V[:3]); cgx=(-V[3:6])@Rm-np.array([0,0,rd.H0G])
def rayon(vue,p):
    if vue=='b': return cb,Rb@np.array([(p[0]-750)/f,-(p[1]-500.5)/f,1.0])
    c=np.array([(p[0]-cg.CX)/(V[6]*1000),(p[1]-cg.CY)/(V[6]*1000),1.0]); return cgx,c@Rm
def pu(vue,p,a,b=0,c=0):
    """plan u = a + b d + c h"""
    o,v=rayon(vue,p); t=(a+b*o[1]+c*o[2]-o[0])/(v[0]-b*v[1]-c*v[2]); return o+t*v
def ph(vue,p,h): o,v=rayon(vue,p); return o+(h-o[2])/v[2]*v
def pd(vue,p,d): o,v=rayon(vue,p); return o+(d-o[1])/v[1]*v
def axe(vue,p):
    """distance du rayon a l'axe du fut et hauteur"""
    o,v=rayon(vue,p); w=v[:2]; t=-(o[:2]@w)/(w@w); q=o+t*v; return np.hypot(*q[:2]),q[2]
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); AV=(G.ROTULE_AV-BASE)[[0,2,1]]; AR=(G.ROTULE_AR-BASE)[[0,2,1]]; KU=(AV[0]-AR[0])/(AV[1]-AR[1]); U0=AV[0]-KU*AV[1]
if __name__=='__main__':
    print('camera g',cgx,'camera b',cb,'AV',AV,'AR',AR,'U0 %.3f KU %.4f'%(U0,KU))
    ch=[(900,350),(920,331.5),(940,312),(960,294),(980,276),(1000,258),(1020,237.5),(1040,219),(1060,200),(1080,180.5),(1100,161.5),(1120,141.5),(1130,132)]
    for du in (.85,.70): 
        Q=np.array([pu('g',p,U0+du,KU) for p in ch]); k=np.polyfit(Q[:,1],Q[:,2],1); print('chant avant C-GOWX, bord ext mid+%.2f : pente %.3f h(6) %.2f h(14) %.2f'%(du,k[0],np.polyval(k,6),np.polyval(k,14))); print(Q[::3])
    for nom,L,du in (('ame, dessus',[(816,336),(820,334),(830,335.5),(838,338.5),(845,345),(850,352),(860,355),(870,358.3),(880,359),(890,357)],0.0),
      ('rainure',[(890,380),(1000,273),(1020,254),(1050,226),(1098,180)],.85),
      ('fenetre bord ext',[(920,420),(920,400),(925,391),(935,381),(960,356.5),(980,338),(1000,319.5),(1020,301),(1040,280.5),(1055,265),(1060,261),(1070,253.5),(1080,253),(1090,259),(1095,269),(1096,274),(1094,287),(1090,300),(1083,325)],.80),
      ('fenetre bord int',[(1060,261),(1070,258.5),(1080,260),(1090,271),(1091,282),(1087,305)],-.80),
      ('gorge gauche',[(1114,235),(1108,259),(1100,299),(1093,325)],.80),('gorge droite',[(1146,205),(1135,245),(1125,283),(1115,325)],.80),('bord haut',[(1157.5,205),(1150,230),(1140,273),(1130,313),(1127,327)],.80),
      ('bout de gorge',[(1098,188),(1098,180),(1110,164),(1120,158),(1128,156),(1140,158.5),(1148,167),(1151,175),(1151,184)],.80),
      ('col, dessus',[(1140,126.5),(1150,122.5),(1165,120.5),(1180,118),(1200,118.5),(1220,120.5),(1235,126),(1240,129.5)],.60),('col, dessous',[(1151,184),(1160,170),(1180,158),(1185,150)],.60),('tete, bout',[(1240,129.5),(1239,145),(1236,160),(1231,175),(1228,179)],.60),('pivot',[(1207,119),(1216,120)],0),('plaque',[(1104,194),(1096,233),(1117,236),(1123,195)],.35)):
        print(nom,'plan milieu %+.2f'%du); print(np.array([pu('g',p,U0+du,KU) for p in L]).round(2).tolist())
