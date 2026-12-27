"""axe de rotation du volet : droite unique ajustee aux trois carenages, puis verification sur le bord de fuite du volet sorti (N755JG)"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from jgvolet2 import *
Y=np.array([.82,2.84,5.05]); PX=[]; FX=[]; DEC=[]
for k in ('int','mil','ext'): d,p,F0,dec=un(k,0,34.); PX.append(F0+p); FX.append(F0); DEC.append(dec)
PX=np.array(PX); FX=np.array(FX); DEC=np.array(DEC); w=1/np.array([.023,.011,.010])
fa=np.polyfit(Y,PX[:,0],1,w=w); fz=np.polyfit(Y,PX[:,1],1,w=w)
print('axe : bras = %.4f %+.4f |y| ; z = %.4f %+.4f |y|'%(fa[1],fa[0],fz[1],fz[0]),' residus m',np.round(PX[:,0]-np.polyval(fa,Y),3),np.round(PX[:,1]-np.polyval(fz,Y),3))
print('coin bas arriere carenage fixe : bras',np.round(FX[:,0],3),'z',np.round(FX[:,1],3))
for y in (.82,.88,2.84,5.05,5.10): print('  |y| %.2f axe bras %.3f (%.3fc) z %.3f  a %.1f x %.1f'%(y,np.polyval(fa,y),(np.polyval(fa,y)-A.LE(y))/A.c(y),np.polyval(fz,y),43.25-np.polyval(fa,y)/.0254,y/.0254))
# bord de fuite du volet rentre : F-HAHF, au bout de la ligne de joint des carenages (BF du volet au flanc du carenage)
BF={'ext':((2232.8,1264.5),(2808.7,2046.6)),'mil':((2111,1313),(2631.6,2132.7))}
for i,k in ((1,'mil'),(2,'ext')):
    y=Y[i]; R0=hf(BF[k][0],y); R1=jg(BF[k][1],y)-DEC[i]; P=np.array([np.polyval(fa,y),np.polyval(fz,y)])
    for ang in (30.2 if k=='ext' else 31.6,34.): c,s=np.cos(np.radians(-ang)),np.sin(np.radians(-ang)); q=P+np.array([[c,-s],[s,c]])@(R0-P); print('  BF volet %s rentre %s -> predit a %.1f deg %s ; mesure %s ; ecart %s m'%(k,np.round(R0,3),ang,np.round(q,3),np.round(R1,3),np.round(q-R1,3)))
# recouvrement et fente : positions du bord de fuite officiel et du nez de volet a 10 et 34 deg, repere corde locale (origine BA, x vers l arriere, z vers le haut), par station
print('deplacements calcules (axe ci-dessus, corde officielle, calage 2 deg, z0 et diedre lus sur F-HAHF)')
for i,y in enumerate(Y):
    cc=float(A.c(y)); P=np.array([np.polyval(fa,y),np.polyval(fz,y)]); (xu,zu),(xl,zl)=A.section(y,6.5,2.,0.)
    fr=(FX[i,0]-A.LE(y))/cc; zlp=np.interp(FX[i,0],xl[np.argsort(xl)],zl[np.argsort(xl)]); print('  |y| %.2f intrados officiel au joint (z0=0) %.3f ; coin fixe z %.3f'%(y,zlp,FX[i,1]))
