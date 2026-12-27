import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
from PIL import Image
P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/photos/"; O = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"
for n in ("ndnrym", "dkcvzd", "bjjwz7", "ru9pla", "wkh0qb", "lbttg3"):
    p = Image.open(P + n + ".jpg"); print(n, p.size)
p = Image.open(P + "ndnrym.jpg").convert("RGB"); p.resize((1400, int(1400 * p.height / p.width)), Image.LANCZOS).save(O + "z33.jpg", quality=92)
