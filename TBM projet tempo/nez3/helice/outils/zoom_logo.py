import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from outils import *
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/vues/"
n=3000; C=cam("n330kt"); print("taille photo",photo("n330kt").shape); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n)
a=redresse("n330kt",V,(1500,630,1610,790),8)
b=redresse("n330kt",V,(1530,2400,1610,2440),8)
e3=Image.open(W+"/refs/capot/e3_0_0_1618.jpg").convert("RGB").crop((1070,690,1175,790)); e3=e3.resize((e3.width*8,e3.height*8),Image.LANCZOS)
o=Image.new("RGB",(a.width+e3.width+10,max(a.height,e3.height)+b.height+10),(255,0,255)); o.paste(a,(0,0)); o.paste(e3,(a.width+10,0)); o.paste(b,(0,max(a.height,e3.height)+10)); o.save(S+"logo_photo.png"); print(o.size)
