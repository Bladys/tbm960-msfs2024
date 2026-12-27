"""Numeros des barres, circuits et lignes de config/systems_extrait.cfg -> greffons/src/06_numeros.js.
   En JavaScript on lit les pieces du reseau par leur numero ; le fichier est refait a chaque assemblage."""
import sys, os, json
sys.path.insert(0, 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils')
B = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/'
def ecrit():
    a, sys.argv = sys.argv, sys.argv[:1]
    import electricite as E
    sys.argv = a
    els = E.lire(B + 'config/systems_extrait.cfg'); num = {}
    for (g, n), d in els.items():
        if g in ('bus', 'circuit', 'line'): num.setdefault(g, {})[d['Name']] = n
    p = B + 'greffons/src/06_numeros.js'
    t = '/* 06_numeros.js : ecrit par outils/numeros.py depuis config/systems_extrait.cfg, ne pas modifier a la main */\nG.NUM = ' + json.dumps(num, separators=(',', ':')) + ';\n'
    open(p + '.neuf', 'w', encoding='utf8', newline='\n').write(t); os.replace(p + '.neuf', p)
    return {g: len(v) for g, v in num.items()}
if __name__ == '__main__': print(ecrit())
