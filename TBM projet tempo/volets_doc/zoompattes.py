from PIL import Image, ImageOps
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/bas_N101NX/"
I=Image.open(R+"aile_LH_2066626.jpg").convert('RGB')
b=[(30,215,150,300),(310,190,430,330),(690,150,850,330),(1140,110,1280,200)]
t=[ImageOps.autocontrast(I.crop(q),cutoff=1).resize((900,int(900*(q[3]-q[1])/(q[2]-q[0]))),Image.LANCZOS) for q in b]
W=1810; H=max(t[0].height,t[1].height)+max(t[2].height,t[3].height)+10; o=Image.new('RGB',(W,H))
o.paste(t[0],(0,0)); o.paste(t[1],(910,0)); y=max(t[0].height,t[1].height)+10; o.paste(t[2],(0,y)); o.paste(t[3],(910,y)); o.save('volets_doc/pattes.png'); print(o.size)
