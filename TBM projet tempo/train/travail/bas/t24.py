import sys
from PIL import Image
P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/photos/dkcvzd.jpg"
p = Image.open(P).convert("RGB"); a = p.crop((330, 520, 660, 760)); a = a.resize((1650, 1200), Image.LANCZOS); a.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/z32.jpg", quality=93)
