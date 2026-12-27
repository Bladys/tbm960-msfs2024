import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from riatfin import *
print('camera RIAT : direction de visee par rapport a la normale de l aile gauche')
for n,a,b,dz in (('ext fixe',(2345,1738),(2345,1776),-.045),('ext mobile',(2375,1738.5),(2375,1777),-.045),('mil fixe',(2650,2242),(2650,2285),-.05),('mil mobile',(2690,2240),(2690,2284.5),-.05),('int fixe',(2938,2692),(2938,2733),-.05),('int mobile',(2985,2693),(2985,2734),-.05)):
    p,q=S(a,dz),S(b,dz); C,d=rayon(a); d=d/np.linalg.norm(d); m=(p+q)/2; print('  %-11s ext |y| %.3f int |y| %.3f largeur %.3f centre %.3f bras %.3f ; pente laterale du rayon dy/dz %.2f'%(n,abs(p[1]),abs(q[1]),abs(p[1])-abs(q[1]),abs(m[1]),m[0],d[1]/d[2]))
