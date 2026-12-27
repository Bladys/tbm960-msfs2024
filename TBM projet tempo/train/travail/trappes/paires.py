from PIL import Image
import sys
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes/"
def pl(photo,boxes,nom,z):
    im=Image.open(T+("vues/s_%s.jpg" if len(sys.argv)<2 else "vues/sc_%s.jpg")%photo); w=1172; ph=im.crop((0,0,w,938)); re=im.crop((2*(w+8),0,3*w+16,938)); L=[]
    for b in boxes:
        t=((b[2]-b[0])*z,(b[3]-b[1])*z); L.append((ph.crop(b).resize(t,Image.LANCZOS),re.crop(b).resize(t,Image.LANCZOS)))
    W=sum(a.size[0]*2+24 for a,_ in L); H=max(a.size[1] for a,_ in L); o=Image.new("RGB",(W,H),(255,0,255)); x=0
    for a,c in L:
        o.paste(a,(x,0)); o.paste(c,(x+a.size[0]+4,0)); x+=a.size[0]*2+24
    nom=nom if len(sys.argv)<2 else "c"+nom; o.save(T+"vues/"+nom,quality=92); print(nom,o.size)
if __name__=="__main__":
    pl("3l95vt",[(40,220,200,400)],"p_coin_d.jpg",6)
    pl("3l95vt",[(830,200,990,380)],"p_coin_g.jpg",6)
    pl("3l95vt",[(60,330,260,640)],"p_nez_d.jpg",4)
    pl("3l95vt",[(780,330,980,640)],"p_nez_g.jpg",4)
