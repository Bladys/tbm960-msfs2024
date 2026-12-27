# trou, hauteur de l'ame et bords de la tole, d'apres les cameras recalees (cale_gp2.json) ; repere MT du modele : x vers l'interieur depuis X 6,70 ; z vers l'avant depuis Z 3,37 ; h vers le bas
from repere_anneau import *
D=json.load(open(W+"/train/travail/verin/cale_gp2.json")); G={v:np.array(q) for v,q in D["G"].items()}; n_=lambda v: v/np.linalg.norm(v)
def und(xd,yd,k):
    rd=math.hypot(xd,yd); r=rd
    for _ in range(20): r=rd/(1+k*r*r)
    return xd*r/rd,yd*r/rd
def ray(v,p):
    if v[:2]=="gp": q=G[v[3:]]; a,b=und((p[0]-475)/q[6],(p[1]-356)/q[6],q[7]); R=Rot.from_rotvec(q[:3]).as_matrix(); return -R.T@q[3:6],n_(R.T@np.array([a,b,1.]))
    u=(950-p[0]) if v.startswith("lh") else p[0]; a,b=und((u-475)/F_,(p[1]-356)/F_,K1); R,tt=cam(v); return loc(-R.T@tt),L@n_(R.T@np.array([a,b,1.]))
def croise(rays): A=sum(np.eye(3)-np.outer(d,d) for c,d in rays); b=sum((np.eye(3)-np.outer(d,d))@c for c,d in rays); p=np.linalg.solve(A,b); return p,[np.linalg.norm((np.eye(3)-np.outer(d,d))@(p-c)) for c,d in rays]
mt=lambda p: np.round([.02-p[0],p[2]-1.62,-p[1]],2)          # x_MT, z_MT, h
o=dict(lh4=(679.2,371.8),lh3=(690.6,198.1),lh1=(742.5,404.9)); p,e=croise([ray(v,q) for v,q in o.items()]); print("trou : anneau",np.round(p,2),"ecarts",np.round(e,2)," -> x,z,h MT",mt(p))
p,e=croise([ray(v,o[v]) for v in ("lh4","lh3")]); print("   lh3+lh4",np.round(p,2),np.round(e,2),mt(p))
def plan(v,q,P,N): c,d=ray(v,q); s=((P-c)@N)/(d@N); return c+s*d
Ra,Er,Ef,Rf=[np.array(z) for z in ((.78,.11,1.99),(-3.43,.02,1.67),(-3.48,-.05,3.06),(.2,.17,3.23))]
NA=n_(np.cross(Er-Ra,(0,1.,0))); print("ame (bord libre) :")
for v,Q in (("rh4",((850.8,419.3),(886,393.8),(922.8,367.1))),("gp_rh",((603,505),(660,522),(690,540),(712,553))),("gp_lh",((602,532),(645.6,511.5),(675,497.8)))):
    for q in Q: print("   ",v,q,mt(plan(v,q,Ra,NA)))
print("arete arriere du dessus (x, z MT) lue sur le plan de la tole :"); NT=n_(np.cross(Rf-Ra,Er-Ra))
for v,Q in (("gp_rh",((620,433),(660,475),(700,517),(712,548),(607,415),(650,430),(705,448),(720,450),(732,460),(745,477),(790,523),(840,573),(860,592))),("rh1",((714,477.3),(747.7,515.6),(742.3,453.1),(760,474),(780.5,500),(706.3,462.9),(725,457.8))),("lh4",((662.5,372.9),(690.5,318.7),(688.2,389.6),(717.5,330.5))),("lh3",((662.4,203.9),(709.8,158.1),(691.5,213.7),(740.5,167.1),(668.1,216.1)))):
    for q in Q: print("   ",v,q,mt(plan(v,q,Ra,NT)))
print("trace en J :"); 
for v,Q in (("lh3",((722.9,162.2),(703.2,172),(699.2,176),(700.8,178.5))),("lh4",((700.2,326),(690.7,332.9),(683.6,339.4),(684.9,345.2)))): print("   ",v,[mt(plan(v,q,Ra,NT))[:2].tolist() for q in Q])
o=np.array([6.68,27.30,1.75]); S={}
for v,q in G.items(): R=Rot.from_rotvec(q[:3]).as_matrix(); S[v]=dict(R=R.tolist(),t=(q[3:6]-R@o).tolist(),f=float(q[6]),k1=float(q[7]))
json.dump(S,open(W+"/train/travail/verin/cale_gp.json","w")); print("cameras des gros plans ecrites dans le repere T")
