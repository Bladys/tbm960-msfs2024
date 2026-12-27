# Points à savoir par coeur : lignes d'action en gras dans la section 3 (règle donnée p. 103)
import pymupdf, re, json
d=pymupdf.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf")
out=[]; titre=""
for p in list(range(106,182))+list(range(941,945)):
    pg=d[p-1]; haut=[]
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            sp=[s for s in l["spans"] if s["text"].strip()]
            if not sp: continue
            t=" ".join(s["text"].strip() for s in sp); y=l["bbox"][1]
            gras=all(("Bold" in s["font"]) or (s["flags"]&16) for s in sp)
            haut.append((y,l["bbox"][0],gras,max(s["size"] for s in sp),t))
    haut.sort()
    out.append((p,haut))
if __name__=="__main__":
    for p,h in out[:4]:
        print("==",p)
        for y,x,g,s,t in h: print(round(y),round(x),"G" if g else " ",round(s,1),t[:110])
    print("=======")
    res=[]; 
    for p,h in out:
        tit=[t for y,x,g,s,t in h if s>10.5 and not g and 60<y<125 and not re.match(r"^\d+ / \d+$",t)]
        if tit: titre=" ".join(tit)
        g=[(y,x,t) for y,x,gr,s,t in h if gr and s<10.5 and 60<y<540]
        lignes={}
        for y,x,t in g: lignes.setdefault(round(y/3),[]).append((x,t))
        txt=[]
        for k in sorted(lignes):
            t=" ".join(a for _,a in sorted(lignes[k])); t=re.sub(r"\.{3,}|(\. ){3,}"," : ",t); t=re.sub(r"\s+"," ",t)
            if re.search(r"\d+ -|^- |:",t): txt.append(t)
        if txt: res.append((p,titre,txt))
    for r in res: print(r[0],"|",r[1],"|"," ; ".join(r[2])[:700])
