# cotes u des empilages des compas sur la photo b : cercles d'axe u, de rayon donne, cales sur les points releves
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import cotes_aile as G, inv
from scipy.optimize import minimize_scalar, least_squares
from anneau_fit import proj
np.set_printoptions(suppress=True,precision=3,linewidth=170)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); H0=G.COMPAS_H0-BASE; B0=G.COMPAS_B0-BASE; B=B0+np.array([0,6.5*.64,0]); S=G._coude(H0,B,G.L_COMPAS,(0,0,1)); t=np.linspace(0,2*np.pi,361)
def cercle(A,u,r): return np.column_stack([np.full(361,u),A[1]+r*np.cos(t),A[2]+r*np.sin(t)])
def cale(nom,A,r,pts,lib_r=False):
    pts=np.array(pts,float)
    if lib_r:
        f=lambda q: np.linalg.norm(proj(cercle(A,q[0],q[1]))[:,None]-pts[None],axis=2).min(0); b=min((least_squares(f,[u0,r]) for u0 in (-2.3,-1.2,-.5,0,.5,1.2,2)),key=lambda q:q.cost); print('%-34s u %+.2f  r %.2f  ecart %.2f px'%(nom,b.x[0],b.x[1],np.abs(b.fun).mean())); return b.x
    f=lambda u: np.linalg.norm(proj(cercle(A,u,r))[:,None]-pts[None],axis=2).min(0).mean(); us=np.linspace(-3,3,241); u=us[np.argmin([f(u) for u in us])]; b=minimize_scalar(f,bounds=(u-.05,u+.05),method='bounded'); print('%-34s u %+.2f  (r %.2f)  ecart %.2f px'%(nom,b.x,r,b.fun)); return b.x
print('S',S,'projection des axes',proj(np.array([[0,H0[1],H0[2]],[0,S[1],S[2]],[0,B[1],B[2]]])))
cale('haut, joint noir gauche',H0,.63,[(864,347),(868,352),(870,358),(871.5,364)],False); cale('haut, joint noir gauche, r libre',H0,.63,[(860,345.8),(864,347),(868,352),(870,358),(871.5,364)],True)
cale('haut, joint noir droit',H0,.63,[(914.5,345),(917,349),(919,355),(919.5,360),(918.5,365),(917,368)]); cale('haut, joint noir droit, r libre',H0,.63,[(914.5,345),(917,349),(919,355),(919.5,360),(918.5,365),(917,368)],True)
cale('haut, bout du pied droit',H0,.60,[(935.5,350),(936.5,355),(936.5,361)])
print('--- bas'); cale('bas, joint noir gauche',B,.63,[(871,503),(869.8,509),(868,514),(865,518.5)],True); cale('bas, joint noir gauche',B,.63,[(871,503),(869.8,509),(868,514),(865,518.5)])
cale('bas, joint noir droit',B,.63,[(920.8,496),(920.3,503),(919.5,508),(918,511.5)],True); cale('bas, joint noir droit',B,.63,[(920.8,496),(920.3,503),(919.5,508),(918,511.5)])
g=[(846.5+5.6*np.cos(a),504+12.6*np.sin(a)) for a in np.linspace(0,2*np.pi,12,endpoint=False)]; cale('bas, bout gauche (bague)',B,.58,g,True); g=[(846.0+2.4*np.cos(a),504+5.6*np.sin(a)) for a in np.linspace(0,2*np.pi,12,endpoint=False)]; cale('bas, alesage',B,.27,g,True)
cale('bas, bout du pied droit',B,.60,[(935.6,497),(936,501),(936.6,504)])
print('--- sommet'); g=[(925.5+7.2*np.cos(a),443.5+13.5*np.sin(a)) for a in np.linspace(.6*np.pi,1.4*np.pi,8)]
cale('bague acier, face',S,.45,[(919,436),(918,441),(918.5,447),(920.5,452)],True); cale('trou',S,.17,[(921,443),(922.5,438.8),(924.5,443),(923,447.2)],True)
cale('bague/oreille interieure',S,.55,[(932,431),(934.5,437),(935,444),(933.5,451)],True); cale('oreille/collier sombre',S,.6,[(938,429),(942,434),(943.5,441),(943,448),(941,453)],True)
cale('collier sombre/oreille exterieure',S,.62,[(945,427),(949,433),(950.3,441),(950,448),(948.5,452)],True); cale('oreille/chapeau',S,.55,[(957.5,429),(960,435),(961,442),(960,449),(958.5,452)],True)
for u in (1.2,1.3,1.4,1.5,1.6): print('bout du chapeau u',u,proj(np.array([[u,S[1],S[2]]])))
# l'axe haut est-il plus en avant ? joints symetriques -> d libre
gd=[(860,345.8),(864,347),(868,352),(870,358),(871.5,364)],[(914.5,345),(917,349),(919,355),(919.5,360),(918.5,365),(917,368)]
def f(q):
    A=np.array([0,q[3],q[2]]); return np.r_[np.linalg.norm(proj(cercle(A,q[0]-1.215,q[1]))[:,None]-np.array(gd[0])[None],axis=2).min(0),np.linalg.norm(proj(cercle(A,q[0]+1.215,q[1]))[:,None]-np.array(gd[1])[None],axis=2).min(0)]
for fixe in ('milieu libre, d fixe','milieu 0, d libre','tout libre'):
    if fixe[0:6]=='milieu' and 'd fixe' in fixe: b=least_squares(lambda x:f([x[0],x[1],H0[2],H0[1]]),[-.3,.6]); print(fixe,'milieu %.2f r %.2f'%tuple(b.x),'ecart %.2f'%np.abs(b.fun).mean())
    elif 'milieu 0' in fixe: b=least_squares(lambda x:f([0,x[0],x[1],x[2]]),[.6,3.9,1.35]); print(fixe,'r %.2f d %.2f h %.2f'%tuple(b.x),'ecart %.2f'%np.abs(b.fun).mean())
    else: b=least_squares(lambda x:np.r_[f(x),.3*(x[2]-H0[2]),.3*(x[3]-H0[1])],[-.3,.6,3.45,1.35]); print(fixe,'milieu %.2f r %.2f d %.2f h %.2f'%tuple(b.x),'ecart %.2f'%np.abs(b.fun[:-2]).mean())
print('graisseur (895.5,360) : u a d=H0d+.58 :',inv.pd('b',(895.5,360),H0[2]+.58)); print('bouchon noir (877,341.5) milieu, sur le dessus de la patte h=H0h+.6',inv.ph('b',(877,341.5),H0[1]+.6))
print('bouchon du bas (881,528)',inv.pd('b',(881,528),2.6),inv.pd('b',(881,528),2.9)); print('vis laiton du compas haut (930.5,397)',[inv.pu('b',(930.5,397),u) for u in (0,.1,.2)])
