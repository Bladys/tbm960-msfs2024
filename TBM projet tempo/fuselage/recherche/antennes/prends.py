# usage: prends.py nom_fichier_webfetch nouveau_nom  -> copie, puis rend (pdf) ou reduit (image)
import sys, os, shutil, warnings
warnings.filterwarnings("ignore")
T="C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/"
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/"
src,new=sys.argv[1],sys.argv[2]
ext=os.path.splitext(src)[1].lower()
if ext==".pdf":
    import fitz
    dst=O+"pdf/"+new+".pdf"; shutil.copy(T+src,dst)
    d=fitz.open(dst); print("pages",len(d))
    z=float(sys.argv[4]) if len(sys.argv)>4 else 1.6
    rng=sys.argv[3] if len(sys.argv)>3 else "1-3"
    a,b=(rng.split("-")+[rng])[:2]
    txt=open(O+"pdf/"+new+".txt","w",encoding="utf-8")
    for i,p in enumerate(d):
        txt.write(f"===== page {i+1} =====\n"+p.get_text()+"\n")
    txt.close()
    for i in range(int(a)-1,min(int(b),len(d))):
        p=d[i]; pm=p.get_pixmap(matrix=fitz.Matrix(z,z)); pm.save(O+f"pdf/{new}_{i+1:03d}.png"); print(i+1,pm.width,pm.height,len(p.get_images()))
else:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS=None
    dst=O+"img/"+new+ext; shutil.copy(T+src,dst)
    im=Image.open(dst); print(im.size,im.mode)
    if im.mode in("RGBA","LA","P"):
        r=im.convert("RGBA"); bg=Image.new("RGB",im.size,(255,255,255)); bg.paste(r,mask=r.split()[3]); im=bg
    im=im.convert("RGB"); im.thumbnail((1800,1800)); im.save(O+"img/"+new+"_p.jpg",quality=90); print(im.size)
