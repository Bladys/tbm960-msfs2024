from PIL import Image
import sys
o="refonte/porte_pilote/travail/examen/"
a,b=[Image.open(o+"decors_neufs/pp_limites_%s.png"%k) for k in "hb"]; c=Image.new("RGB",(a.width,a.height+b.height),(38,38,40)); c.paste(a,(0,0),a); c.paste(b,(0,a.height),b); from PIL import ImageDraw; ImageDraw.Draw(c).line([(0,a.height),(40,a.height)],fill=(255,0,0)); c.save(o+"plaque_neuve.png")
