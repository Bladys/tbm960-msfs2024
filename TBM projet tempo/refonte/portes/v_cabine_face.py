from cale_vrai import *
def garde(n, m, V):
    c = V.mean(1)
    if n == "CABINE_MESH": return (c[:, 0] > .50) | (c[:, 1] > .62) | ((c[:, 0] > .44) & (c[:, 1] > .18))
    return np.ones(len(V), bool)
S = charge(["FUSELAGE"], {}, garde=garde)
a, Q = rend(S, vers((-.35, .52, -5.45), (.58, .20, -5.45), champ=.62), 1100, 760, None, soleil=(-.5, .8, .2), force=.75)
b, Q2 = rend(S, vers((.05, .55, -4.78), (.52, .21, -5.02), champ=.22), 800, 760, None, soleil=(-.5, .8, .2), force=.75); noms(S, Q2, .01)
im = Image.new("RGB", (1910, 760)); im.paste(a, (0, 0)); im.paste(b, (1110, 0)); im.save(ICI + "v_cabine_dedans.png")
