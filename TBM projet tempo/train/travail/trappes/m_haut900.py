import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_arriere900 import *
from PIL import Image
im=np.asarray(Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/photos/z1ljcq.jpg").convert("L")).astype(float)
# profils de luminance perpendiculaires a la latte (pente -.5 : direction (0.45,0.89))
for x0,y0 in ((750,397),(800,367.5),(850,338),(700,423)):
    v=[]
    for t in range(-6,46,2):
        xx,yy=x0+.40*t,y0+.917*t; i,j=int(yy),int(xx); v.append(int(im[i-1:i+2,j-1:j+2].mean()))
    print("profil depuis (%d,%d) :"%(x0,y0),v)
for i,x in enumerate(cams):
    y=dict(zip(NOMS,x[N:])); tf=y["tf"]
    print("camera",i," bord bas latte v .19 :"," ".join("a%.1f u%.2f"%tuple(inv(x,p,.19,0,tf,(-74,.9))) for p in DESSOUS)," fin de la bande claire v .14 :"," ".join("a%.1f u%.2f"%tuple(inv(x,p,.14,0,tf,(-74,1.2))) for p in ((754,407),(806,384),(857,354))))
    print("   avant de la ferrure : haut du plateau (638,476.7),(600,495.8),(577,507.5) :"," ".join("a%.1f u%.2f"%tuple(inv(x,p,.71,0,tf,(-62,1.8))) for p in ((638,476.7),(600,495.8),(577,507.5)))," arete basse la :"," ".join("a%.1f x%.2f"%(z[0],uf(z[0])-z[1]+.03) for p in ((650,525),(600,535)) for z in [inv(x,p,.71,0,tf,(-62,4.5))]))
