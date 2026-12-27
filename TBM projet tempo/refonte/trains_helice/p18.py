import io, contextlib
src = open("p17.py", encoding="utf-8").read().split("k = a[:, 0] * -1")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
q = C[np.argmax(a[:, 0] + a[:, 1])]
im, Q, mc, ma, F = rp(S, regarde(q - N * .10 - r * .02 - u * .01, q - r * .012 - u * .012, .22), 1200, 950, MOI + "p17_tablette_coin.png", soleil=tuple(-N + np.array((.0, .8, 0)))); print("coin", q.round(4))
# les memes rayons : le noeud, la matiere et la normale des pixels clairs
A = np.asarray(im.convert("RGB")).astype(int) if hasattr(im, "convert") else np.asarray(im)
print(type(im), type(Q), getattr(Q, "shape", None), F if isinstance(F, list) else type(F))
