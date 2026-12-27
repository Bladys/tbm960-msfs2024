# -*- coding: utf-8 -*-
def charge(f): return open(f, encoding="utf-8").read()
def ecrit(f, s): open(f, "w", encoding="utf-8").write(s)
def rr(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)
s = charge("elements.py")
s = rr(s, 'ajoute("lèvre de la casquette, x %+.1f" % (s_ * x), "", Z10', 'ajoute(("lèvre de la casquette, x %+.1f" % (s_ * x)).replace(".", ",").replace("-", "−").replace("+0,0", "0"), "", Z10')
s = rr(s, 's = distance le long de la tôle, vers l\'arrière et le haut depuis le bas des cadres gravés", inclinaison_deg', 's = distance le long de la tôle, vers l\'arrière et le haut depuis le bas des cadres gravés ; ici x et s en POUCES (dans le tableau du chapitre 5, arc et s sont en mm)", inclinaison_deg')
ecrit("elements.py", s)
s = charge("ecrire_faits.py")
s = rr(s, '"boîtier déporté, invisible depuis le poste"', '"boîtier déporté ; pas vu sur les photos, donc sans doute caché [E]"')
i = s.index('LONG = ['); j = s.index('\n', i); L = s[i:j]
a = L.index('("Cloison étanche avant"'); b = L.index('("Bras du coffre avant"'); c = L.index('), (', b) + 3
clo, cof = L[a:b], L[b:c]; assert clo.endswith(", ") and cof.endswith(", "), (clo[-5:], cof[-5:])
s = s[:i] + L[:a] + cof + clo + L[c:] + s[j:]
ecrit("ecrire_faits.py", s); print("ok")
