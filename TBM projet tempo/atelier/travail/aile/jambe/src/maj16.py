R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
i=s.index("def p_bloc_haut():"); j=s.index('repere(BF, UZ, UX))',i)+len('repere(BF, UZ, UX))')
s=s[:i]+'''def p_bloc_haut():
    """la bielle de la porte s'incline jusqu'a 25 degres par rapport a la jambe : patte mince, percee pour une rotule, entre les joues de sa chape [E]"""
    return bloc_dore(P(0, BF[1], BF[2]), 1.90, BF[0] + .43, .37, .25, (BF[0], 0, .25), (2.09, .145), H0)
def p_noyau_bielle():
    """noyau de cette rotule, serre par la vis de la chape : il suit la bielle"""
    return revolution([(-.275, .165), (-.19, .165), (0, .258), (.19, .165), (.275, .165)], 12, "inox_poli", seuil=60).T(repere(BF, UZ, UX))'''+s[j:]
r('''    a("CONTACTEUR", p_contacteur(),''','''    a("BIELLE_NOYAU", p_noyau_bielle(), "BIELLE_PORTE", "Noyau de rotule de la bielle de porte, dans le bloc cadmié", "[E] la photo Daher b ne montre que la chape", (9, 0, 9), ouvert=1)
    a("CONTACTEUR", p_contacteur(),''')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
