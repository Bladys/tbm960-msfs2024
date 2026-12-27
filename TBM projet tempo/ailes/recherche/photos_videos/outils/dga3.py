"""measures on the solved pair (variant A) : flap plane, rail slots, spoiler height, small fin, tip screws"""
import dga as D; from dga import *
import sys
V=np.load('dga_A.npz',allow_pickle=True); x=V['x']; R={5:V['R5'],6:V['R6']}; N=[str(n) for n in V['N']]; nc=10; c={5:x[:nc],6:x[nc:2*nc]}; z0,fg,fd=x[20:23]; X=dict(zip(N,x[23:].reshape(-1,3)))
def ray(k,uv):
    q=c[k]; w,h=WH[k]; F=np.exp(q[6]); a=(uv[0]-w/2-q[7])/F; b=-(uv[1]-h/2-q[8])/F; r2=a*a+b*b
    for _ in range(5): g=1+q[9]*r2; r2=(a*a+b*b)/g/g
    M=Ro.from_rotvec(q[3:6]).as_matrix()@R[k]; return q[:3],np.array([a/g,b/g,1.])@M
def skin(k,uv,dz=0):
    o,d=ray(k,uv); z=1.4
    for _ in range(300):
        p=o+(z-o[2])/d[2]*d; z=.6*z+.4*(float(surf(p[0],abs(p[1]),z0,fg if p[1]<0 else fd))+dz)
    return p
def plan(P0,n): return lambda k,uv:(lambda o,d:o+((P0-o)@n)/(d@n)*d)(*ray(k,uv))
def tri2(a,b):  # two rays -> closest point
    (o1,d1),(o2,d2)=a,b; d1=d1/np.linalg.norm(d1); d2=d2/np.linalg.norm(d2); M=np.array([d1,-d2]).T; s,_,_,_=np.linalg.lstsq(M,o2-o1,rcond=None); p,q=o1+s[0]*d1,o2+s[1]*d2; return (p+q)/2,np.linalg.norm(p-q)
fr=lambda p:'x %+.1f a %.1f'%(-p[1]/.0254,43.25-p[0]/.0254)
if __name__=='__main__':
    P=np.array([X[n] for n in ('bfExtG','bfIntG','railExtG','railIntG')]); C=P.mean(0); n=np.linalg.svd(P-C)[2][2]; n*=np.sign(n[2]); print('left flap upper plane normal',np.round(n,3),'residuals mm',np.round(1000*(P-C)@n,1))
    # slope of the plane in the chordwise (arm) direction
    print('slope aft of the upper flap surface %.1f deg ; dihedral part %.1f deg'%(np.degrees(np.arctan(n[0]/n[2])),np.degrees(np.arctan(-n[1]/n[2]))))
    G=plan(C,n)
    print('--- left flap, photo 5, on that plane')
    for nm,uv in (('slot ext front outer',(721.1,1530)),('slot ext front inner',(736,1536)),('slot ext rear inner',(753.8,1567.8)),('slot ext rear outer',(744.4,1572.9)),('flap end top front',(737.1,1571.1)),('flap end TE',(757.1,1637.3)),('panel line a',(760,1582.2)),('panel line b',(772.2,1608.9)),
                  ('slot int front',(1684.4,1192.1)),('slot int rear outer',(1713.5,1236.3)),('slot int inner a',(1671.6,1194.4)),('TE int corner',(1754.2,1308.4)),('TE near int',(1729.8,1315.3)),('TE a',(1657.7,1337.9)),('TE mid',(1287,1462)),('nose edge a',(1637,1213)),('nose edge b',(1506.5,1258)),('nose edge c',(1360,1312))):
        p=G(5,uv); print('  %-22s arm %.3f Y %+.3f z %.3f   %s'%(nm,*p,fr(p)))
    print('--- left flap, photo 6')
    for nm,uv in (('slot ext rear outer',(868.5,289)),('slot ext rear inner',(872,289.5)),('slot ext front outer',(875.8,276.7)),('slot ext front inner',(879.3,278.5)),('TE ext',(858.3,301.3)),('slot int rear',(1168,510)),('slot int rear b',(1171.5,511.5)),('slot int front a',(1177.5,496)),('slot int front b',(1183,497)),('TE int',(1158.3,533))):
        p=G(6,uv); print('  %-22s arm %.3f Y %+.3f z %.3f   %s'%(nm,*p,fr(p)))
    print('--- raised left spoiler : height of the rear edge above the skin model'); 
    for m in ('spoArExtG','spoArIntG','spoArExtD','spoArIntD','spoAvExtG','spoAvExtD','spoAvIntD'):
        q=X[m]; print('  %-10s arm %.3f |Y| %.3f dz %+.3f m'%(m,q[0],abs(q[1]),q[2]-float(surf(q[0],abs(q[1]),z0,fg if q[1]<0 else fd))))
    print('--- small fin, left (photo 5 + 6)')
    for m in ('ailettAvG','ailettArG'): q=X[m]; print('  ',m,np.round(q,3),'dz %.3f'%(q[2]-float(surf(q[0],abs(q[1]),z0,fg))))
    b=skin(5,(606.7,1412.9)); print('  front base on the skin (photo 5)',np.round(b,3)); 
    # vertical scale at this point
    e=pj(c[5],R[5],b+np.array([[0,0,0],[0,0,.05]]),5); print('  5 cm vertical = %.1f px'%np.hypot(*(e[1]-e[0])),' fin front edge height px 9.3 -> %.3f m'%(9.3/np.hypot(*(e[1]-e[0]))*.05))
    e=pj(c[5],R[5],b+np.array([[0,0,0],[.05,0,0]]),5); print('  5 cm aft = %.1f px'%np.hypot(*(e[1]-e[0])))
    p=skin(6,(1716.7,0) if 0 else (1699.5,674)); print('  right fin front (photo 6)',np.round(p,3)); p=skin(6,(1690,680.8)); print('  right fin shadow rear inner corner',np.round(p,3))
    print('--- wing tip screws, left, photo 5 (skin)')
    for uv in ((286.6,1503),(298.8,1502.2),(303.1,1517.2),(316.6,1531.2),(330.5,1545.8),(344.3,1561.1),(350,1567.4),(355.8,1574.3),(372.8,1593.2),(322.3,1485.1),(312,1475.8)):
        p=skin(5,uv); print('   px',uv,'arm %.3f Y %.3f  %s'%(p[0],p[1],fr(p)))
    print('--- others')
    for nm,k,uv in (('cap centre L 5',5,(585.3,1427.1)),('red cap edge',5,(569.7,1427)),('red cap edge2',5,(600.9,1427)),('white ring edge',5,(562.4,1427)),('white ring edge2',5,(608.6,1427)),('tab line L in',5,(729.5,1552.9)),('tab line L out',5,(428.5,1656.9)),('fence fastener 1 L',5,(983.7,1300.5)),('fence fastener 2 L',5,(1070.5,1380)),('fixed tab R in',6,(1702.5,763.3)),('fixed tab R out',6,(1720.8,771.7)),('pod nose L',6,(982.5,195.3)),
                    ('placard/text L a',5,(526,1444)),('placard/text L b',5,(556,1434)),('roundel L centre',6,(965,278)),('roundel R centre',6,(1620.3,648.7)),('boot end L',6,(864.2,171.7)),('boot end R',6,(1780.8,688.3)),('boot int R',6,(1363.3,462.5)),('boot int L',6,(1244.2,395))):
        p=skin(k,uv); print('  %-22s arm %.3f Y %+.3f z %.3f  %s'%(nm,*p,fr(p)))
