# q4.sh nom1 nom2 nom3 nom4 : planche 2x2 de rendus vues/<nom>.png -> ref/q4.jpg
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; cd "$SP/fuselage/travail/empennage"; "$SP/venv/Scripts/python.exe" - "$@" <<'P'
import sys; from PIL import Image
L=[Image.open("vues/%s.png"%p).convert("RGB") for p in sys.argv[1:]]; w=max(i.width for i in L); h=max(i.height for i in L); n=len(L); r=(n+1)//2; o=Image.new("RGB",(2*w,r*h))
for i,m in enumerate(L): o.paste(m,((i%2)*w,(i//2)*h))
k=min(1,1900/o.width); o.resize((int(o.width*k),int(o.height*k)),Image.LANCZOS).save("ref/q4.jpg",quality=90); print(o.size)
P
