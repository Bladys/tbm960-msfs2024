import sys
from PIL import Image
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; a=Image.open(T+"gb23/refs/fourni_03-fiche.png").convert("RGB").crop((440,240,1100,790)); b=Image.open(T+"travail/gb23/cable/vues/%s.png" % sys.argv[1]).convert("RGB").rotate(float(sys.argv[2])); h=760; a=a.resize((round(a.width*h/a.height),h)); b=b.resize((round(b.width*h/b.height),h)); P=Image.new("RGB",(a.width+b.width+8,h)); P.paste(a,(0,0)); P.paste(b,(a.width+8,0)); P.save(T+"travail/gb23/cable/vues/compare_f03.png"); print(P.size)
