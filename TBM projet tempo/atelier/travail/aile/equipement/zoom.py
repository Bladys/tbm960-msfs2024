# zoom.py <mele.jpg> <sortie> x0 y0 w h [k] : même fenêtre dans la photo et le rendu d'une image mêlée, côte à côte, agrandies k fois
import sys
from PIL import Image
m = Image.open(sys.argv[1]); W, H = m.width // 2, m.height // 2; x, y, w, h = map(int, sys.argv[3:7]); k = float(sys.argv[7]) if len(sys.argv) > 7 else 2
o = Image.new("RGB", (int(2 * w * k) + 10, int(2 * h * k) + 10), (255, 0, 255))
for i, (dx, dy) in enumerate(((0, 0), (W, 0), (0, H), (W, H))):
    c = m.crop((dx + x, dy + y, dx + x + w, dy + y + h)).resize((int(w * k), int(h * k)), Image.LANCZOS); o.paste(c, ((i % 2) * (int(w * k) + 10), (i // 2) * (int(h * k) + 10)))
o.save(sys.argv[2], quality=92); print(o.size)
