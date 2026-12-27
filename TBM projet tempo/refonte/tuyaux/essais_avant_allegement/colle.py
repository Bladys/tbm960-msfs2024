import sys
from PIL import Image
ims = [Image.open("refonte/tuyaux/essais/ref/" + a).convert("RGB") for a in sys.argv[2:]]; W = max(i.width for i in ims); o = Image.new("RGB", (W, sum(i.height + 4 for i in ims)), "white"); y = 0
for i in ims: o.paste(i, (0, y)); y += i.height + 4
if W > 2300: o = o.resize((2300, int(o.height * 2300 / W)), 1)
o.save("refonte/tuyaux/essais/ref/" + sys.argv[1], quality=93); print(o.size)
