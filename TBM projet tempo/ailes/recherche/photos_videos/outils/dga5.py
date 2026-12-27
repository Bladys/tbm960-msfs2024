"""wing fence of TBM 940 MSN 1372 : height, end shapes, the two bright dots (holes or fasteners ?), sun direction from the shadows"""
from dga3 import *
def mur(Y0,pent):  # fence plane through (Y0, skin) leaning by the local dihedral or vertical
    s=np.sign(Y0); a=np.radians(pent); z=float(surf(5.1,abs(Y0),z0,fg if s<0 else fd)); return np.array([5.1,Y0,z]),np.array([0,np.cos(a)*s,np.sin(a)])
def h(p): return p[2]-float(surf(p[0],abs(p[1]),z0,fg if p[1]<0 else fd))
Q={'G':{'base':[(1000,1326.5),(1025,1349),(1050,1371)],'top':[(925,1251.5),(932,1255),(950,1267),(975,1286.5),(1000,1308.2),(1025,1330.8),(1050,1354),(1075,1379.5),(1085.3,1390.2)],'arr_bas':[(1083,1399.2)],'nez':[(916.3,1255)],'points':[(983.9,1300.7),(1070.7,1380.3)],'tache':[(983.6,1319)],'ombre':[(921,1267),(930,1281.5),(950,1301),(975,1324),(1000,1349),(1009.5,1359)]},
   'D':{'base':[(2150,686),(2175,697.5),(2200,710),(2225,722.5),(2250,736.5),(2275,751)],'top':[(2145,674),(2160,680.2),(2175,687.5),(2200,701),(2225,714.5),(2250,728.5),(2275,743.5),(2290,752.7),(2294.6,755.5)],'arr_bas':[(2293,761.3)],'nez':[(2131.5,676.5)],'points':[(2197.6,701.6),(2281.5,749.6)],'tache':[(2202.5,720)],'ombre':[(2145,692),(2157,702),(2175,713),(2200,730),(2225,747),(2250,764),(2262,773)]}}
for s,sg in (('G',-1),('D',1)):
    b=[skin(5,u) for u in Q[s]['base']]; Yb=np.mean([p[1] for p in b]); print('== fence',s,': base line on the skin, photo 5 : |Y|',np.round([abs(p[1]) for p in b],3),'arm',np.round([p[0] for p in b],3))
    for nm,pent in (('vertical',0.),('square to the skin',6.5)):
        P0,n=mur(Yb,pent*1.0); G=plan(P0,n if pent==0 else np.array([0,sg*np.cos(np.radians(pent)),np.sin(np.radians(pent))])); print('  plane',nm)
        for t in ('nez','top','arr_bas','points'):
            r=[G(5,u) for u in Q[s][t]]; print('    %-8s'%t,' '.join('(%.3f h%+.3f)'%(p[0],h(p)) for p in r))
    o=[skin(5,u) for u in Q[s]['ombre']]; print('  shadow edge on the skin (arm,|Y|)',' '.join('(%.3f %.3f)'%(p[0],abs(p[1])) for p in o))
    t=skin(5,Q[s]['tache'][0]); d=plan(*mur(Yb,0.))(5,Q[s]['points'][0]); v=t-d; print('  bright spot in the shadow arm %.3f |Y| %.3f ; vector dot -> spot per metre of drop : arm %+.3f  Y %+.3f'%(t[0],abs(t[1]),v[0]/-v[2],v[1]/-v[2]))
# photo 6 : shadow edges and spots
print('== photo 6')
for s,uv in (('spot L',(996.5,307.6)),('spot R',(1562.6,632.6)),('shadow L',(1008,285)),('shadow L',(1000,295.5)),('shadow L',(990,311)),('shadow L',(982,322)),('shadow L',(968.5,340.5)),('line L',(1010,293)),('line L',(990,325)),('line L',(975,346.5)),('shadow R',(1580,604)),('shadow R',(1569,611)),('shadow R',(1558,625)),('shadow R',(1545,642)),('shadow R',(1530,662)),('line R',(1580,613)),('line R',(1565,641)),('line R',(1549,671))):
    p=skin(6,uv); print('  %-9s arm %.3f |Y| %.3f'%(s,p[0],abs(p[1])))
