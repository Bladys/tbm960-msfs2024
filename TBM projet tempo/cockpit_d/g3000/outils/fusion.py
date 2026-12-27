"""Fusion automatique de panel.xml par le jeu (avions en morceaux de MSFS 2024) : simulateur et controle.
   Regle documentee (refs/sdkdoc/modular-simobject-merging.txt) : un element est fondu dans un frere deja place s'ils ont le meme nom et si tous ses attributs s'y trouvent.
   Releve dans le jeu le 24/12/2026 (jeu/panel_fusionne.xml) : seule l'egalite des attributs redonne exactement le fichier servi ; les deux <ClimbSchedule> y sont restes separes.
   Notre fichier doit donc ressortir intact par les trois regles possibles.
     fusion.py [panel.xml]        controle un fichier (par defaut config/panel.xml)
     fusion.py --preuve           redonne le fichier releve dans le jeu a partir de la source de ce jour-la"""
import json, sys, xml.etree.ElementTree as X
B = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/'
REGLES = {
    'attributs egaux (relevee dans le jeu)': lambda c, y: c.tag == y.tag and c.attrib == y.attrib,
    'attributs contenus dans le frere (documentee)': lambda c, y: c.tag == y.tag and all(y.attrib.get(k) == v for k, v in c.attrib.items()),
    'attributs du frere contenus dans les siens': lambda c, y: c.tag == y.tag and all(c.attrib.get(k) == v for k, v in y.attrib.items()),
}
def fusion(src, regle):
    fondus = []
    def verse(d, o, chemin):
        for c in o:
            x = next((y for y in d if regle(c, y)), None)
            if x is None: x = X.SubElement(d, c.tag, dict(c.attrib))
            else: fondus.append(chemin + '/' + c.tag + (str(dict(c.attrib)) if c.attrib else ''))
            if (c.text or '').strip(): x.text = c.text.strip()
            verse(x, c, chemin + '/' + c.tag)
    r = X.Element(src.tag, dict(src.attrib)); verse(r, src, src.tag); return r, fondus
def plat(e): return (e.tag, tuple(sorted(e.attrib.items())), (e.text or '').strip(), tuple(plat(c) for c in e))
def controle(chemin):
    """liste des fusions a craindre, vide si le fichier ressort intact par les trois regles"""
    src = X.fromstring(open(chemin, 'rb').read()); pb = []
    for nom, regle in REGLES.items():
        r, f = fusion(src, regle)
        if f or plat(r) != plat(src): pb.append('%s : %s' % (nom, sorted(set(f))[:8]))
    return pb
if __name__ == '__main__':
    if '--preuve' in sys.argv:
        import glob
        src = X.fromstring(open(sys.argv[2] if len(sys.argv) > 2 else B + 'g3000/essai/panel_22h21.xml', 'rb').read()); jeu = X.fromstring(open(B + 'jeu/panel_fusionne.xml', 'rb').read())
        for nom, regle in REGLES.items(): r, f = fusion(src, regle); print('%-48s %d balises, %d fusions, identique au fichier du jeu : %s' % (nom, sum(1 for _ in r.iter()), len(f), plat(r) == plat(jeu)))
    else:
        L = [a for a in sys.argv[1:] if not a.startswith('-')] or [B + 'g3000/config/panel.xml', B + 'g3000/config/panel_numeros.xml']
        for c in L: print(c.split('/')[-1], ':', controle(c) or 'ressort intact, %d balises' % sum(1 for _ in X.parse(c).getroot().iter()))
