f = "Essais.cs"; t = open(f, encoding="utf-8").read()
def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80]); t = t.replace(a, b)
change("    static double iFrein, gazR, tA;", """    static double gazM, tM;
    static void Monte(double v)
    {   // prend de la vitesse sans depasser : la manette avance doucement jusqu'a l'acceleration voulue (certains avions ne partent pas au ralenti)
        double d = S("t") - tM, a = v > 18 ? 3.5 : 1.0; tM = S("t"); if (d < 0 || d > .5) { d = 0; gazM = 0; }
        if (S("az") < a) gazM = Math.Min(.7, gazM + (v > 18 ? .15 : .06) * d); else gazM = Math.Max(0, gazM - (v > 18 ? .05 : .10) * d); gaz = gazM; fg = fd = 0; ToutDroit();
    }
    static double iFrein, gazR, tA;""")
change('delegate { if (S("vsol") < v - 1) { gaz = v > 18 ? .5 : 0; fg = fd = 0; } else Allure(v); ToutDroit(); }, delegate { return S("vsol") > v - .3; })', 'delegate { if (S("vsol") < v - 1) Monte(v); else Allure(v); ToutDroit(); }, delegate { return S("vsol") > v - .5; })')
change('delegate { fg = fd = 0; Allure(5); ToutDroit(); }, delegate { return S("vsol") > 4.8; })', 'delegate { if (S("vsol") < 4) Monte(5); else Allure(5); ToutDroit(); }, delegate { return S("vsol") > 4.5; })')
change('delegate { fg = fd = 0; gaz = S("vsol") < 26 ? .5 : 0; ToutDroit(); }, delegate { return S("vsol") > 32; })', 'delegate { if (S("vsol") < 26) Monte(32); else gaz = .1; fg = fd = 0; ToutDroit(); }, delegate { return S("vsol") > 32; })')
open(f, "w", encoding="utf-8").write(t)
