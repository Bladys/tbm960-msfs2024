import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
exec(compile(open(sys.path[0] + "/vue1.py", encoding="utf-8").read().split("if __name__")[0], "vue1", "exec"))
r = {"porte_pilote": (490, 330, 760, 620), "porte_cabine": (840, 230, 1140, 660)}[sys.argv[1]]; f = 3.; im, Q = cadre(p, r, f, "n1_%s.png" % sys.argv[1]); a = Image.open(ICI + "user_1.png").crop(r).resize(im.size, Image.LANCZOS); o = Image.new("RGB", (2 * im.size[0], im.size[1])); o.paste(a, (0, 0)); o.paste(im, (im.size[0], 0)); o.save(ICI + "n1_%s_deux.png" % sys.argv[1]); noms(S, Q, .004)
