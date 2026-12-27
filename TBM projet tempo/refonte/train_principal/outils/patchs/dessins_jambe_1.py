# dessins_aile_jambe.py : les cases vides du numero de serie se lisaient comme des caracteres manquants ; une simple ligne a remplir, comme sur les autres plaques
R = [('''    for k in range(n): d.rectangle((round((x + k * (c + e)) * U), round((y - c / 2) * U), round((x + k * (c + e) + c) * U), round((y + c / 2) * U)), outline=NOIR, width=round(.009 * U))''',
'''    d.line((round(x * U), round((y + .038) * U), round((x + n * (c + e)) * U), round((y + .038) * U)), fill=NOIR, width=max(1, round(.008 * U)))      # ligne a remplir : des cases vides se lisaient comme des caracteres manquants''')]
