f = "Essais.cs"; t = open(f, encoding="utf-8").read()
def change(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
change('O["gazmax"] = v > 40 ? 1 : .75;\n            if (!Jusque("allure " + v, 60, delegate { fg = fd = 0; Allure(v + 2); ToutDroit(); }, delegate { return S("vsol") > v; })) return false;', 'if (!Jusque("allure " + v, 60, delegate { fg = fd = 0; gaz = v > 40 ? .75 : .5; ToutDroit(); }, delegate { return S("vsol") > v; })) return false;')
open(f, "w", encoding="utf-8").write(t)
