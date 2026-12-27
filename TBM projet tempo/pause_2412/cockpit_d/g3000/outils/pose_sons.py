"""Pose les sons du G3000 dans un dossier sound d'avion : copie sons/avio_*.wav et ajoute config/sound_extrait.xml a son sound.xml.
     python pose_sons.py "<.../common/sound>" ["<.../presets/Rays/.../sound>" ...]
   Se relance sans risque (reperes G3000) ; --retire enleve tout. N'ecrit que dans les dossiers donnes."""
import os, re, shutil, sys, xml.dom.minidom
D = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/'
def pose(d, retire=False):
    d = d.replace('\\', '/').rstrip('/') + '/'; p = d + 'sound.xml'; s = open(p, encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
    e = open(D + 'config/sound_extrait.xml', encoding='utf8').read()
    divers = re.search(r'\t<MiscellaneousSounds>\n(.*?)\t</MiscellaneousSounds>\n', e, re.S).group(1); lignes = re.search(r'\t<SimVarSounds>\n(.*?)\t</SimVarSounds>\n', e, re.S).group(1)
    s = re.sub(r'\t*<!-- G3000 : debut.*?G3000 : fin -->\r?\n', '', s, flags=re.S)
    wavs = [f for f in os.listdir(D + 'sons') if f.startswith('avio_') and f.endswith('.wav')]
    if retire:
        for f in wavs:
            if os.path.exists(d + f): os.remove(d + f)
    else:
        bloc = lambda t: '\t\t<!-- G3000 : debut. Ecrit par g3000/outils/pose_sons.py -->\n' + t + '\t\t<!-- G3000 : fin -->\n'
        assert s.count('</SimVarSounds>') == 1, 'il faut une section SimVarSounds'
        s = re.sub(r'(\t*</SimVarSounds>)', lambda m: bloc(lignes).replace('\n', nl) + m.group(1), s)
        if '</MiscellaneousSounds>' in s: s = re.sub(r'(\t*</MiscellaneousSounds>)', lambda m: bloc(divers).replace('\n', nl) + m.group(1), s, count=1)
        else: s = re.sub(r'(\t*<SimVarSounds>)', lambda m: ('\t<!-- G3000 : debut. Ecrit par g3000/outils/pose_sons.py -->\n\t<MiscellaneousSounds>\n' + divers + '\t</MiscellaneousSounds>\n\t<!-- G3000 : fin -->\n').replace('\n', nl) + m.group(1), s, count=1)
        for f in wavs: shutil.copyfile(D + 'sons/' + f, d + f)
    xml.dom.minidom.parseString(s.encode('utf8'))
    P = re.findall(r'WwiseEvent="(custom_[a-z_]+_\d+|AP_DISENGAGE_SOUND)"', s); double = sorted({x for x in P if P.count(x) > 1}); assert not double, 'places prises deux fois : %s' % double
    manque = sorted({g for f in re.findall(r'FileName="([^"]+)"', s) for g in f.split(',') if not os.path.exists(d + g + '.wav')}); assert not manque, 'wav absents : %s' % manque
    open(p + '.neuf', 'w', encoding='utf8', newline='').write(s); os.replace(p + '.neuf', p); print('%s : %s, %d places numerotees, aucune en double, tous les wav presents' % (d, 'sons du G3000 retires' if retire else '%d sons du G3000 poses' % len(wavs), len(P)))
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a != '--retire']
    if not A: raise SystemExit(__doc__)
    for a in A: pose(a, '--retire' in sys.argv)
