import json,sys
from PIL import Image,ImageDraw,ImageFont
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
S=json.load(open(T+"coupes.json")); F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
COL=["#d00000","#0050d0","#008a00","#c07000","#8000c0","#00909a","#606060","#c000a0","#705020","#406080","#a0a000","#ff7070","#70a0ff"]
def dessine(etat,axe,z,u0,u1,y0,y1,w=900):
    k=w/(u1-u0); h=int((y1-y0)*k); im=Image.new("RGB",(w,h+20),"white"); d=ImageDraw.Draw(im); noms={}
    for s in S:
        if s["etat"]!=etat or s["axe"]!=axe or abs(s["z"]-z)>1e-6: continue
        seg=[g for g in s["seg"] if max(g[0][0],g[1][0])>u0 and min(g[0][0],g[1][0])<u1 and max(g[0][1],g[1][1])>y0 and min(g[0][1],g[1][1])<y1]
        if not seg: continue
        c=noms.setdefault(s["piece"],COL[len(noms)%len(COL)])
        for a,b in seg: d.line([((a[0]-u0)*k,(y1-a[1])*k+20),((b[0]-u0)*k,(y1-b[1])*k+20)],fill=c,width=2)
    d.rectangle((0,0,w,19),fill="white"); x=4; d.text((x,2),"%s %s=%.2f"%(etat,axe,z),fill="black",font=F); x+=150
    y=22
    for n,c in noms.items(): d.text((6,y),n,fill=c,font=F); y+=16
    return im
if __name__=="__main__":
    L=[dessine("ferme","a",-85.75,4.6,7.2,-26.2,-24.4),dessine("ferme","a",-84,4.6,7.2,-26.2,-24.4),dessine("ouvert","a",-85.75,5.2,7.8,-26.6,-24.4),dessine("ouvert","a",-62.6,5.2,7.8,-26.2,-23.6)]
    W=max(i.width for i in L)*2; H=max(L[0].height,L[1].height)+max(L[2].height,L[3].height); P=Image.new("RGB",(W,H),"white"); P.paste(L[0],(0,0)); P.paste(L[1],(900,0)); P.paste(L[2],(0,max(L[0].height,L[1].height))); P.paste(L[3],(900,max(L[0].height,L[1].height))); P.save(T+"z_coupes.png"); print(P.size)
