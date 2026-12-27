exec(open("diff_liv.py",encoding="utf-8").read().split("for pl in sys.argv[1:]:")[0])
from PIL import ImageFilter
def isl(mods,alb,n):
    L=A.complet(modules=mods,sans=(),garde=lambda m,k,ma,al: al==alb); return raster(L.UV,n)>=0
for so in ("ALBD","COMP"):
    f="TBM960_HELICE_%s.png"%so
    a=np.asarray(Image.open(NEW+"/"+f)).astype(int); b=np.asarray(Image.open(NOIR+"/"+f)).astype(int); n=a.shape[0]
    I=isl(("TBM960_HELICE_INTERNE",),"TBM960_HELICE_ALBD.png",n); H=isl(("TBM960_HELICE",),"TBM960_HELICE_ALBD.png",n)
    Hd=np.asarray(Image.fromarray((H*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))>0
    d=(np.abs(a-b).reshape(n,n,-1).max(2)>6)
    print(so,"texels changes dans les ilots du moyeu interne",int((d&I).sum()),"dont hors (a 2 texels) des ilots de l'helice",int((d&I&~Hd).sum()))
L=A.complet(modules=("TBM960_POSTE",),sans=(),garde=lambda m,k,ma,al: al=="TBM960_ETIQUETTES_ALBD.png")
a=np.asarray(Image.open(NEW+"/TBM960_ETIQUETTES_ALBD.png")).astype(int); b=np.asarray(Image.open(NOIR+"/TBM960_ETIQUETTES_ALBD.png")).astype(int); n=a.shape[0]
I=raster(L.UV,n)>=0; d=(np.abs(a-b).max(2)>6); print("ETIQUETTES : texels changes dans les etiquettes du poste",int((d&I).sum()))
