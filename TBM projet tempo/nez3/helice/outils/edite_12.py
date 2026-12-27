# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils")
from ed import Ed
e = Ed("peindre.py")
e.r("def autocollant(e=4):\n", "def autocollant(e=4, devise=False):                                            # devise : version de l'avion de la video, gardee avec le cone noir\n")
e.r('    im = Image.fromarray(np.dstack([rgb, dehors * 255]).clip(0, 255).astype(np.uint8), "RGBA")\n',
    '    ang = np.degrees(np.arctan2(Y / b, X / a)); ouvre = np.clip((41 - np.abs(ang - 90)) / 1.0, 0, 1) * devise      # lisere ouvert pour la devise\n'
    '    im = Image.fromarray(np.dstack([rgb, np.maximum(dehors * (1 - ouvre), dedans) * 255]).clip(0, 255).astype(np.uint8), "RGBA")\n')
e.r('''    colle(mot("PROPELLER", "arialbd.ttf", 2.32 * q, .225 * q, .24), -1.16, -.80)
''', '''    colle(mot("PROPELLER", "arialbd.ttf", 2.32 * q, .225 * q, .24), -1.16, -.80)
    txt = "BUILT ON HONOR" * devise; f = police("arialbd.ttf", round(.235 * q)); larg_ = [f.getlength(k) for k in txt]; A, B = a - .035, b - .035      # devise le long du bord superieur
    th = np.radians(np.linspace(132, 48, 2000)); px_, py_ = A * np.cos(th), B * np.sin(th); arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px_), np.diff(py_)))]) * q
    pas = (arc[-1] - sum(larg_)) / max(len(txt) - 1, 1); s = 0.0
    for k, w in zip(txt, larg_):
        i = int(np.searchsorted(arc, s + w / 2)); s += w + pas
        if k == " ":
            continue
        t_ = th[min(i, 1999)]; nx, ny = math.cos(t_) / A, math.sin(t_) / B; inc = math.degrees(math.atan2(nx, ny))
        g = Image.new("RGBA", (round(.5 * q), round(.5 * q)), (243, 242, 238, 0)); ImageDraw.Draw(g).text((.25 * q, .25 * q), k, font=f, fill=(243, 242, 238, 255), anchor="mm")
        g = g.rotate(-inc, Image.BICUBIC); im.alpha_composite(g, (round(cx + A * math.cos(t_) * q - .25 * q), round(cy - B * math.sin(t_) * q - .25 * q)))
''')
e.r('''ac = ac.rotate(90, expand=True)                       # lecture du pied vers le bout, haut des lettres vers le bord d'attaque
''', '''ac = ac.rotate(90, expand=True)                       # lecture du pied vers le bout, haut des lettres vers le bord d'attaque
av = np.asarray(autocollant(devise=True).rotate(90, expand=True), np.float32)[::-1] / 255
''')
e.r('''z = (slice(y0, y0 + ac.height), slice(x0, x0 + ac.width))
c[z] = ''', '''z = (slice(y0, y0 + ac.height), slice(x0, x0 + ac.width))
cv = c[z] * (1 - av[..., 3:4]) + lineaire(av[..., :3]) * av[..., 3:4]; rv = rug[z] * (1 - av[..., 3]) + .30 * av[..., 3]
c[z] = ''')
e.r('''ecris(coul, "TBM960_HELICE_ALBD.png", NOIR); ecris(orm''', '''coul[z] = srgb(cv); orm[z + (1,)] = np.clip(rv, .05, .95)                       # logo a devise : l'avion de la video a le cone noir et cette version
ecris(coul, "TBM960_HELICE_ALBD.png", NOIR); ecris(orm''')
e.r("# ------------------------------------------------------------------ autocollant, redessine d'apres la photo de N330KT : ovale a lisere blanc complet, sans devise",
    "# ------------------------------------------------------------------ autocollant, redessine d'apres la photo de N330KT : ovale a lisere blanc complet, sans devise ; avec la devise pour la livree a cone noir")
e.fin()
