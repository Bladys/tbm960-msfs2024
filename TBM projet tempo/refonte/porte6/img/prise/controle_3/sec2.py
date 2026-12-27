exec(open("sec.py").read().split("def dessine")[0])
JG=R["PP_JOINT_GLACE"]
for x in (-60,-20,0,30,75,-130,150):
    l=lc+x
    gj=coupe(JG["v"],JG["tv"],l,3.2); gg=coupe(Gm["v"],Gm["tv"],l); 
    pj=np.array([p for s in gj for p in s[:2]]); pg=np.array([p for s in gg for p in s[:2] if 0<p[0]<50 and p[1]>2])
    cr=np.array([p for s in gg for p in s[:2] if s[2] in set(ic.tolist())])
    print("x %+d : joint w %s z %s ; garniture fin w max %.1f z max %.1f"%(x, (pj[:,0].min().round(1),pj[:,0].max().round(1)) if len(pj) else None, (pj[:,1].min().round(1),pj[:,1].max().round(1)) if len(pj) else None, pg[:,0].max(), pg[:,1].max()), "" if not len(cr) else "; creux w %.1f..%.1f z %.1f..%.1f"%(cr[:,0].min(),cr[:,0].max(),cr[:,1].min(),cr[:,1].max()))
from PIL import Image, ImageDraw
im=Image.new("RGB",(1500,520),"white"); d=ImageDraw.Draw(im); S=8.0
for k,x in enumerate((-20,45,-130)):
    ox,oy=k*500+60,50; pr=lambda p:(ox+p[0]*S,oy+p[1]*S)
    for a,b,i in coupe(Gm["v"],Gm["tv"],lc+x):
        if a[0]>-6 and a[0]<52: d.line([pr(a),pr(b)],fill=(200,0,0) if i in set(ic.tolist()) else (0,0,0),width=2)
    for a,b,i in coupe(JG["v"],JG["tv"],lc+x,3.2):
        if a[0]>-6 and a[0]<52: d.line([pr(a),pr(b)],fill=(0,90,230),width=2)
    d.text((k*500+20,8),"x=%+d : noir garniture, rouge creux, BLEU joint de glace PP_JOINT_GLACE"%x,fill="black")
im.save("coupes_joint.png")
