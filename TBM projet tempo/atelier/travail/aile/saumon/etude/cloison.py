import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
J=json.load(open(sys.argv[2]+"/n2pd.json")); c=np.array(J["c"]); W=J["W"]
print("photo : (995,535) (955,590) (940,650) (945,700) (965,745) (1018,793)")
for xp in (237.0,237.5,238.0,238.5,239.0,239.5):
    for ret in (.15,.4):
        vs=np.linspace(-3.2,3.0,12); X=S.PEAU.point(np.stack([np.full(12,-xp),vs],1),-ret); I=proj(c,X,W); print(xp,ret,"\n   "," ".join("(%.0f,%.0f)"%tuple(p) for p in I))
