exec(open("diff_liv.py",encoding="utf-8").read().split("for pl in sys.argv[1:]:")[0])
import hashlib
F=T+"/livree/essais/fidele/Raystudio_N530VX/texture"
h=lambda p: hashlib.md5(open(p,"rb").read()).hexdigest()
names=[f for f in os.listdir(F) if f.endswith(".png") and os.path.exists(OLD+"/"+f) and h(F+"/"+f)!=h(OLD+"/"+f)]
print("fichiers differents :",names)
for f in names:
    a=np.asarray(Image.open(F+"/"+f)).astype(int); b=np.asarray(Image.open(OLD+"/"+f)).astype(int); n=a.shape[0]
    alb=f.rsplit("_",1)[0]+"_ALBD.png"; L=lot(alb); I=raster(L.UV,n)>=0; J=I.copy()
    for dy in (-1,0,1):
        for dx in (-1,0,1): J&=np.roll(np.roll(I,dy,0),dx,1)
    d=(np.abs(a-b).reshape(n,n,-1).max(2)>2)
    print("  ",f,"a l'interieur des ilots :",int((d&J).sum()),"; en marge :",int((d&~I).sum()))
