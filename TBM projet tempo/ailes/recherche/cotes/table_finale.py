"""tables finales de l'aile TBM 960 : plan tous les 0.25 m, vue de face, winglet, axe de volet ; repere bras officiel (m) et repere H (pouces)"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, csv
from naca5 import naca430
import aile_off as A
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
aH=lambda b:43.25-np.asarray(b,float)/.0254
c=lambda y:1.842105-.1187583*y; LE=lambda y:4.308974+.0296896*y; TE=lambda y:6.151079-.0890687*y
L=dict(boudin_sup=lambda y:4.4435+.0209*y, boudin_inf=lambda y:4.366+.0268*y, volet_sup=lambda y:5.8674-.06927*y, levre_inf=lambda y:np.where(y<2.85,5.6047-.0550*y,5.5930-.0505*y), volet_peau_inf=lambda y:np.where(y<2.85,5.6864-.0596*y,5.6638-.0570*y),
 ail_sup=lambda y:5.5698-.0482*y, ail_inf_av=lambda y:5.4087-.0354*y, ail_inf_ar=lambda y:5.4425-.0386*y, tab=lambda y:6.0381-.08217*y, sp_av=lambda y:5.5229-.05105*y, sp_ar=lambda y:5.5991-.04963*y, axe=lambda y:5.7339-.0630*y)
def tc(y): 
    e=.16*c(.65)+(.133*c(6.0805)-.16*c(.65))*(y-.65)/(6.0805-.65); return e/c(y)
INC=2.65; YQ=lambda y:-21.4+np.tan(np.radians(6.5))/.0254*(y-.752); AQ=float(aH(4.7695))
XN=(1-np.cos(np.linspace(0,np.pi,401)))/2
def section(y):      # contour en H (a,y) : quart de corde sur la droite de reference, calage INC dans H
    xu,zu,xl,zl,_=naca430(tc(y),XN); g=np.radians(INC); C=c(y)/.0254
    f=lambda X,Z:(AQ-C*((X-.25)*np.cos(g)+Z*np.sin(g)),YQ(y)+C*(-(X-.25)*np.sin(g)+Z*np.cos(g)))
    return f(xu,zu),f(xl,zl)
Y=np.r_[.65,.752,np.arange(1.0,6.01,.25),6.0805]
if __name__=='__main__':
    print('controle emplanture |y| .752 : attendu projet haut -13.3 @ -142, bas -25.55 @ -168, BF -23.96'); (au,yu),(al,yl)=section(.752); i,j=yu.argmax(),yl.argmin(); print('   obtenu haut %.2f @ %.1f ; bas %.2f @ %.1f ; BF %.2f @ %.1f ; BA a %.1f'%(yu[i],au[i],yl[j],al[j],yu[-1],au[-1],max(au.max(),al.max())))
    F=open(OUT+'table_aile_960_pas_0p25m.csv','w',newline=''); w=csv.writer(F); H=['y_m','x_in','corde_m','t_sur_c','epaisseur_mm','bras_BA','bras_BF','a_BA_in','a_BF_in','boudin_sup_bras','boudin_inf_bras','volet_ligne_sup','volet_levre_inf','volet_peau_inf_av','spoiler_av','spoiler_ar','aileron_sup','aileron_inf_av','aileron_inf_ar','tab_av_gauche','H_haut_max_y','H_haut_a','H_bas_min_y','H_bas_a','H_quart_corde_y','H_BA_y','H_BF_y']; w.writerow(H)
    print('y | x_in | c | t/c | t mm | LE arm/a | TE arm/a | boot up | boot lo | flap up | lip lo | flap lo skin | sp f | sp r | ail up | ail lo f/r | tab | H: top y@a | bottom y@a | qc y')
    for y in Y:
        (au,yu),(al,yl)=section(y); i,j=yu.argmax(),yl.argmin(); v=lambda n,a,b:(float(L[n](y)) if a<=y<=b else None); f=lambda q:'  -  ' if q is None else '%.3f'%q
        r=dict(bs=v('boudin_sup',.8,5.87),bi=v('boudin_inf',.8,5.87),vs=v('volet_sup',.85,5.114),lv=v('levre_inf',.85,5.114),vp=v('volet_peau_inf',.85,5.114),sa=v('sp_av',3.784,4.999),sr=v('sp_ar',3.784,4.999),xs=v('ail_sup',5.114,6.095),xa=v('ail_inf_av',5.114,6.095),xb=v('ail_inf_ar',5.114,6.095),tb=v('tab',5.114,6.095))
        if y in (.65,): r={k:None for k in r}
        w.writerow([round(y,4),round(y/.0254,2),round(c(y),4),round(tc(y),4),round(1000*tc(y)*c(y),1),round(LE(y),4),round(TE(y),4),round(float(aH(LE(y))),2),round(float(aH(TE(y))),2)]+[None if q is None else round(q,4) for q in r.values()]+[round(float(q),2) for q in (yu[i],au[i],yl[j],al[j],YQ(y),yu[0],yu[-1])])
        print('%.3f|%.1f|%.3f|%.4f|%.0f|%.3f/%.1f|%.3f/%.1f|%s|%s|%s|%s|%s|%s|%s|%s|%s/%s|%s|%.1f@%.1f|%.1f@%.1f|%.1f'%(y,y/.0254,c(y),tc(y),1000*tc(y)*c(y),LE(y),aH(LE(y)),TE(y),aH(TE(y)),f(r['bs']),f(r['bi']),f(r['vs']),f(r['lv']),f(r['vp']),f(r['sa']),f(r['sr']),f(r['xs']),f(r['xa']),f(r['xb']),f(r['tb']),yu[i],au[i],yl[j],al[j],YQ(y)))
    F.close()
    S=lambda f,a,b:np.trapezoid([f(y) for y in np.linspace(a,b,500)],np.linspace(a,b,500))
    print('surfaces : aile %.3f m2 ; corde moyenne aerodynamique %.4f m a y %.3f'%(2*S(c,0,6.0805),2*S(lambda y:c(y)**2,0,6.0805)/(2*S(c,0,6.0805)),2*S(lambda y:c(y)*y,0,6.0805)/(2*S(c,0,6.0805))))
    print('volet 2 cotes, du nez .705c au BF, |y| .82-5.114 : %.3f m2 (officiel 3.780) ; nez qui donne 3.780 : %.4fc'%(2*S(lambda y:.295*c(y),.82,5.114),1-3.780/(2*S(c,.82,5.114))))
    print('aileron de la ligne basse ar .64c au BF, |y| 5.114-6.095 : %.3f m2 par cote x2 = %.3f (officiel .897)'%(S(lambda y:TE(y)-L['ail_inf_ar'](y),5.114,6.0805),2*S(lambda y:TE(y)-L['ail_inf_ar'](y),5.114,6.0805)),' tab %.3f (officiel .072)'%S(lambda y:TE(y)-L['tab'](y),5.114,6.095),' spoiler 2 cotes %.3f (officiel .167)'%(2*S(lambda y:L['sp_ar'](y)-L['sp_av'](y),3.784,4.999)))
    # cinematique volet dans les axes de corde
    P=np.array([.780,-.217]); print('axe virtuel (x/c,z/c)',P)
    for n,q in dict(BF=(1.,0.),nez=(.708,-.004),peau_inf_av=(.745,-.0315),chant_bas_carenage_av=(.775,-.085)).items():
        for d in (10,34):
            t=np.radians(-d); R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); print('  %-22s %2d deg : (%.3f,%.3f)c -> (%.3f,%.3f)c'%(n,d,*q,*(P+R@(np.array(q)-P))))
