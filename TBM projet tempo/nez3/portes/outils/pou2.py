from tri import *
a,u=PC.charniere(1)
# contours visibles des trous : gauche, droite, haut, bas (pixels des agrandis)
T={'906':[z906((690,275),(993,243),(840,238),(850,286)),z906((1315,152),(1672,105),(1490,106),(1500,158))],
   '873':[z873((700,347),(1027,343),(862,333),(865,358)),z873((1325,283),(1700,270),(1510,260),(1515,297))],
   '874':[z874((615,385),(925,370),(770,360),(775,396)),z874((1190,292),(1540,268),(1360,266),(1365,304))],
   '865':[z865((553,90),(770,103),(660,86),(665,106)),z865((1010,92),(1255,104),(1130,87),(1135,108))]}
def plan(im,P,P0,phi):
    w=np.array([math.cos(phi),math.sin(phi),0]); uv=np.array([u[0],u[1],u[2]*1.03413]); n=np.cross(uv,w); n/=np.linalg.norm(n); C,D=rayon(im,P); t=((vr(P0)[0]-C)@n)/(D@n); return rv(C+D*t[:,None])
for phi in (-8,-4,0,4,8):
    print('--- pente',phi)
    P0=np.array([3.5,14.45,A_S-50])
    for im in T:
        for k,P in enumerate(T[im]):
            X=plan(im,P,P0,math.radians(phi)); S=A_S-X[:,2]; print('  ',im,'trou',k,'s %.2f a %.2f (%.2f) | x %.2f a %.2f (%.2f) centre x %.2f y %.2f'%(S[0],S[1],S[1]-S[0],X[3,0],X[2,0],X[2,0]-X[3,0],(X[2,0]+X[3,0])/2,X[:,1].mean()))
for im in C9: print(im,'camera',np.round(rv(C9[im]['C'])[0],1))
