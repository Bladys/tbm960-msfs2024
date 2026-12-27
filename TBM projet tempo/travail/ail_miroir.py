# Projette sur l'aile droite les lignes fixes de l'aile gauche (miroir Y), recale sur la ligne arriere du capotage fixe,
# puis compare les deux lignes sombres vues a droite avec les bords du logement d'aerofrein.
import numpy as np, runpy
m=runpy.run_path(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_angles.py",run_name="x")
at,arm,proj=m["at"],m["arm"],m["proj"]
lin=lambda Y,ai,ae:ai+(Y-3.776)/(4.989-3.776)*(ae-ai)
A_av=(-167.6,-165.5); A_ar=(-170.7,-168.6); A_cap=(-178.75,-177.6)   # bord avant, bord arriere, bord arriere du capotage (plan)
gauche={ "capot":[(1052,2024.5),(1250,2041.8),(1430,2057.5),(1601,2072.5)],
         "log_ar":[(1100,2007.5),(1250,2019.5),(1540,2044.0)],
         "levre":[(1100,2000.3),(1250,2012.2),(1540,2035.6)]}
arms={"capot":A_cap,"log_ar":A_ar,"levre":A_av}
def leve(uv,A):
    Y=-4.4
    for _ in range(40): q=at(uv,0,arm(lin(abs(Y),*A))); Y=q[1]
    return q
L={k:np.array([leve(uv,arms[k]) for uv in v]) for k,v in gauche.items()}
for k,v in L.items():
    c=np.polyfit(abs(v[:,1]),v[:,2],1); print(k,"Z(Y) pente diedre %.2f deg ; Z a 4.4 m = %.4f"%(np.degrees(np.arctan(c[0])),np.polyval(c,4.4)))
fit={k:(np.polyfit(abs(v[:,1]),v[:,2],1)) for k,v in L.items()}
def droite(k,xs,dz=0,dr=0):
    # projete le miroir de la ligne k ; renvoie la rangee v aux colonnes xs
    Y=np.linspace(3.5,5.3,200); P=np.c_[arm(lin(Y,*arms[k])),Y,np.polyval(fit[k],Y)+dz+dr*(Y-4.4)]
    q=proj(P); return np.interp(xs,q[:,0],q[:,1])
xs=np.array([4850,4900,4950,5000]); vobs=np.array([1965,1957.8,1950,1942.5])
from scipy.optimize import least_squares
s=least_squares(lambda t:droite("capot",xs,t[0],t[1])-vobs,[0,0]); dz,dr=s.x
print("recalage droite : dz %.1f mm, roulis %.2f deg, residus"%(dz*1000,np.degrees(dr)),np.round(s.fun,2))
obs={4640:(1962.7,1967.2),4830:(1937.7,1941.3),4900:(1928.3,1932.0),4930:(1924.6,1928.0)}
print("x      avant_obs arriere_obs | levre_pred  bord_ar_pred  capot_pred | arriere_obs - bord_ar (px, mm)")
for x,(a,b) in obs.items():
    lv,ba,cp=(droite(k,[x],dz,dr)[0] for k in ("levre","log_ar","capot"))
    d=5144/ (np.linalg.norm(at((x,b),0,5.4)-m["C"]))/1000
    print(x,"  %.1f %.1f | %.1f %.1f %.1f | %.1f px = %.1f mm ; avant_obs - levre %.1f px = %.1f mm"%(a,b,lv,ba,cp,ba-b,(ba-b)/d,lv-a,(lv-a)/d))
