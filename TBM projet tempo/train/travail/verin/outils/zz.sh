# huit comparaisons du noeud (photos larges) en deux planches za, zb
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; O_="$SP/train/travail/verin/outils"; PY="$SP/venv/Scripts/python.exe"
bash "$O_/rends.sh" an lh1,lh3,rh1,rh2,rh3,rh4,lh4,lh2
cd "$SP/train/travail/verin"
"$PY" outils/planche_cale.py vues lh1 vues/z1.jpg 160,370,360,500 4.4 trois; "$PY" outils/planche_cale.py vues rh3 vues/z2.jpg 500,130,700,290 4.4 trois; "$PY" outils/planche_cale.py vues lh3 vues/z3.jpg 200,130,420,290 4.4 trois; "$PY" outils/planche_cale.py vues rh2 vues/z4.jpg 540,250,760,390 4.4 trois; "$PY" outils/planche_cale.py vues rh1 vues/z5.jpg 570,430,800,580 4.4 trois; "$PY" outils/planche_cale.py vues rh4 vues/z6.jpg 700,330,950,480 4.4 trois; "$PY" outils/planche_cale.py vues lh4 vues/z7.jpg 210,290,440,430 4.4 trois; "$PY" outils/planche_cale.py vues lh2 vues/z8.jpg 90,330,320,490 4.4 trois
"$PY" - <<'PYEOF'
from PIL import Image
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/vues/"
for s,L in (("za",("z1","z2","z3","z4")),("zb",("z5","z6","z7","z8"))):
    I=[]
    for n in L: im=Image.open(B+n+".jpg").convert("RGB"); w=(im.width-16)//3; I.append((im.crop((0,0,w,im.height)),im.crop((2*w+16,0,im.width,im.height))))
    W=max(a.width+b.width+6 for a,b in I); h1=max(I[0][0].height,I[1][0].height)+8; P=Image.new("RGB",(2*W+10,h1+max(I[2][0].height,I[3][0].height)),(70,70,70))
    for (a,b),(x,y) in zip(I,[(0,0),(W+10,0),(0,h1),(W+10,h1)]): P.paste(a,(x,y)); P.paste(b,(x+a.width+6,y))
    P.save(B+s+".jpg",quality=92)
PYEOF
cd "/h/TBM 980/TBM 960"
