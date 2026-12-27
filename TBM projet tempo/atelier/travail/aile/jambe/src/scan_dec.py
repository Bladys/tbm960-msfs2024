exec(open('decor_jeu.py',encoding='utf-8').read().split('K = dict')[0])
d0=next(d for d in FA.DECORS if d["nom"]=="plaque_verin"); t=T[d0["sur"]]; M0=repere(d0["o"],d0["n"],d0["x"]); R=[]
o0=np.array(d0["o"]); x0,y0,z0=M0[:3,0],M0[:3,1],M0[:3,2]
# axe du cylindre : meme direction que x0 ; rayon au point d'origine
print('hauteur du corps sous l origine', [round(2.5-t.ray_cast(Vector((o0+z0*2.5+dy*y0)),Vector(-z0),6.0)[3],3) for dy in (-.6,-.4,-.2,0,.2,.4,.6)])
Rc=1.07+0; o_ax=o0-z0*np.hypot(1.07*.35,1.07*.94)
for ph in np.arange(-14,14.1,1):
    c,s=math.cos(math.radians(ph)),math.sin(math.radians(ph)); n=c*z0+s*y0; y=c*y0-s*z0; o=o_ax+n*1.07
    for h in (1.28,1.32,1.36,1.40,1.44,1.48,1.52):
        g=pose(t,dict(d0,h=h),repere(o,n,x0)); R.append((g[0],g[2],ph,h,g[3],g[1]))
R.sort(key=lambda r:-r[0])
for r in R[:10]: print("jeu %+.4f mange %.3f phase %+d h %.2f grille %s pire en %s"%r)
# facettes du corps
me=bpy.data.objects[d0["sur"]].data
z=lambda x,y:2.5-t.ray_cast(Vector(o0+x*x0+y*y0+2.5*z0),Vector(-z0),6.0)[3]
print('profil a x=-.16 :',' '.join('%.3f'%(z(-.16,y)) for y in np.arange(-.66,.67,.06)))
print('cercle        :',' '.join('%.3f'%(math.sqrt(max(1.142**2-y*y,0))-1.142) for y in np.arange(-.66,.67,.06)))
