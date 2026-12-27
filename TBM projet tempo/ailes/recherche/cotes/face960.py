import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from bords import *
import bords
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
a=np.asarray(Image.open(OUT+'aopa_24_TBM_960_02_face.jpg').convert('RGB'),float); bords._M['face']=np.stack([gaussian_filter(a[...,i],1.0) for i in range(3)],-1); del a
def droite(P,rob=2.5,n=6):
    P=np.asarray(P); m=np.ones(len(P),bool)
    for _ in range(n):
        p=np.polyfit(P[m,0],P[m,1],1); r=P[:,1]-np.polyval(p,P[:,0]); s=max(r[m].std(),.25); m=abs(r)<rob*s
    return p,r[m].std(),m
if __name__=='__main__':
    S={}
    # aile gauche avion (droite image) : extrados puis intrados, polylignes de depart lues sur v_face_G (grille)
    S['G_ext']=affine('face',[(3700,2444),(4000,2410),(4300,2377),(4550,2355)],pas=6,h=8)
    S['G_ext2']=affine('face',[(4720,2348),(4900,2335),(5050,2324)],pas=6,h=8)
    S['G_int_a']=affine('face',[(3590,2530),(3700,2520),(3860,2503)],pas=6,h=8)
    S['G_int_b']=affine('face',[(3950,2494),(4060,2482),(4130,2474)],pas=6,h=8)
    S['G_int_c']=affine('face',[(4180,2468),(4300,2453),(4420,2437)],pas=6,h=8)
    S['G_int_d']=affine('face',[(4450,2435),(4590,2422)],pas=6,h=8)
    S['G_int_e']=affine('face',[(4870,2394),(5000,2378),(5090,2370)],pas=6,h=8)
    S['D_ext']=affine('face',[(1600,2275),(1900,2305),(2200,2337),(2500,2370),(2800,2412),(3000,2432)],pas=6,h=8)
    S['D_int_a']=affine('face',[(1560,2315),(1700,2331),(1780,2340)],pas=6,h=8)
    S['D_int_b']=affine('face',[(1900,2362),(2050,2381),(2200,2401)],pas=6,h=8)
    S['D_int_c']=affine('face',[(2240,2408),(2400,2431),(2480,2441)],pas=6,h=8)
    S['D_int_d']=affine('face',[(2530,2450),(2690,2478)],pas=6,h=8)
    S['D_int_e']=affine('face',[(2900,2506),(3060,2525)],pas=6,h=8)
    import json; json.dump({k:v.tolist() for k,v in S.items()},open(OUT+'face960.json','w'))
    for k,v in S.items():
        p,s,m=droite(v[:,:2]); print('%-8s pente %+.5f (%.2f deg) y(3331)=%.1f  sd %.2f  %d/%d  dep %.1f'%(k,p[0],np.degrees(np.arctan(p[0])),np.polyval(p,3331),s,m.sum(),len(m),v[:,2].mean()))
