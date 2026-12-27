import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from face960 import *
S={}
S['Gsup']=np.vstack([affine('face',[(3700,2432.5),(3850,2424.5)],pas=5,h=4),affine('face',[(3850,2425),(4300,2383.5),(4440,2374)],pas=5,h=5),affine('face',[(4440,2374),(4590,2361.5)],pas=5,h=4),affine('face',[(4720,2349.5),(5035,2324.5)],pas=5,h=5)])
S['Dsup']=np.vstack([affine('face',[(1640,2279),(1900,2306),(2200,2340),(2500,2374),(2800,2408),(3000,2432)],pas=5,h=5)])
S['Ginf']=np.vstack([affine('face',p,pas=5,h=5) for p in ([(3590,2535),(3740,2518)],[(3960,2493),(4130,2474.5)],[(4185,2468),(4420,2441.5)],[(4450,2438),(4590,2423)],[(4875,2393),(5095,2369)])])
S['Dinf']=np.vstack([affine('face',p,pas=5,h=5) for p in ([(1560,2317),(1700,2333),(1780,2344)],[(1900,2365),(2200,2407)],[(2240,2412),(2480,2445)],[(2530,2452),(2690,2476)],[(2900,2505),(3060,2527)])])
sT=12.833/np.hypot(5194.5-1468.5,2199-2149); fi=np.arctan2(50,3726); cx,cy=(5194.5+1468.5)/2,(2199+2149)/2
def av(P): P=np.asarray(P,float); u=P[:,0]-cx; v=P[:,1]-cy; return np.c_[(u*np.cos(fi)+v*np.sin(fi))*sT,(-v*np.cos(fi)+u*np.sin(fi))*sT]
if __name__=='__main__':
    print('echelle mm/px',1000*sT,'roulis deg',np.degrees(fi))
    F={}
    for k,v in S.items():
        A=av(v[:,:2]); A[:,0]=abs(A[:,0]); p,s,m=droite(A); F[k]=(A,m); print('%-5s pente %.3f deg, Y(0)=%.4f m, Y(6.08)=%.4f, sd %.1f mm, %d/%d'%(k,np.degrees(np.arctan(p[0])),p[1],np.polyval(p,6.08),1000*s,m.sum(),len(m)))
    # courbure : ajustements par troncons
    for k in F:
        A,m=F[k]; 
        for a0,a1 in ((.8,2.0),(2.0,3.5),(3.5,5.0),(5.0,6.05)):
            q=m&(A[:,0]>=a0)&(A[:,0]<a1)
            if q.sum()>6: p=np.polyfit(A[q,0],A[q,1],1); print('   ',k,a0,a1,'pente %.2f deg  Y(mil)=%.4f n %d'%(np.degrees(np.arctan(p[0])),np.polyval(p,(a0+a1)/2),q.sum()))
    ext=np.vstack([F['Gsup'][0][F['Gsup'][1]],F['Dsup'][0][F['Dsup'][1]]]); inf=np.vstack([F['Ginf'][0][F['Ginf'][1]],F['Dinf'][0][F['Dinf'][1]]])
    pe=np.polyfit(ext[:,0],ext[:,1],1); pi=np.polyfit(inf[:,0],inf[:,1],1); print('moyennes : sup',pe,np.degrees(np.arctan(pe[0])),' inf',pi,np.degrees(np.arctan(pi[0])),' epaisseur a 0, .65, 3, 6.08 :',[round(float(np.polyval(pe,y)-np.polyval(pi,y)),4) for y in (0,.65,3,6.08)])
    print('moyenne des deux cotes : medianes, inclinaison mediane %.2f deg'%np.degrees(np.arctan((pe[0]+pi[0])/2)))
    np.save(OUT+'face960_droites.npy',np.array([pe,pi]))
    # ponctuels : roue, nacelles, pod
    for n,P in dict(roue_G=(3885,2690),roue_D=(2763,2690),caren_int_G=(3567,2550),caren_int_D=(3090,2540),caren_mil_G=(4152,2490),caren_mil_D=(2503,2465),caren_ext_G=(4795,2420),caren_ext_D=(1863,2385),pod=(4652,2400),pitot_G=(4435,2450),pitot_D=(2221,2420),detect_D=(2030,2360)).items(): print('  %-12s'%n,np.round(av([P])[0],3))
