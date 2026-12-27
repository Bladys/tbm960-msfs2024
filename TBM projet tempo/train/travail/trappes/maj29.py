F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("vues exterieures de F-HAHF, F-HBNV, N960PG [P].\"\"\"","vues exterieures de F-HAHF, F-HBNV, N960PG [P] ;\n  puits_ar_1872, puits_ar_1899 et porte_g_ext_1820 (video d'un 960, bout arriere dedans et dehors ; ces images sont etirees de 1,4237 en hauteur, il faut diviser les y par ce nombre avant de mesurer) [V].\"\"\"")
ech("# une cuvette : le fond, six cols a mi-hauteur vers ses voisines, six coins au niveau de la rampe","# une cuvette : le fond, six cols a mi-hauteur vers ses voisines, six coins au niveau de la rampe ; profondeur inegale d'une maille a l'autre")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
