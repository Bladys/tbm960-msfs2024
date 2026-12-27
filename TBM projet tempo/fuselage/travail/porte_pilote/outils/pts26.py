import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *
for n, P in (("receptacle haut fiche", (22.1, 25.8, -129.3)), ("receptacle av fiche", (24.0, 18.1, -118.6)), ("fente pene ar fiche", (21.3, 23.1, -146.6)), ("ferrure noire fiche", (24.4, 11.9, -146.1)), ("anneau fiche", (22.3, -2.5, -141.1))): print(n, info(np.array(P)), "s", round(s_ex(P), 2))
print("gache avant vue dans n330 (repere du cadre, porte ouverte : non utilisable directement)")
