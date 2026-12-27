"""Fabrique les sons du G3000 et tout ce qui les cite, d'apres outils/table_sons.py :
   sons/avio_*.wav, config/sound_extrait.xml, config/voix_a_enregistrer.csv, greffons/src/79_table_sons.js (numero et duree de chaque son).
   Voix : essai/voix/*.wav (outils/voix_windows.ps1, provisoires) ou, s'il existe, voix_vraies/<fichier>.wav qui passe devant."""
import os, re, wave, numpy as np, xml.dom.minidom
from scipy.signal import butter, sosfiltfilt
from table_sons import SONS, PLACES
D = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/'; F = 44100
def lit(p):
    w = wave.open(p); assert w.getframerate() == F and w.getnchannels() == 1 and w.getsampwidth() == 2, p
    return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768
def ecrit_wav(p, x):
    w = wave.open(p + '.neuf', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close(); os.replace(p + '.neuf', p)
def niveau(x, vise):
    """niveau efficace pris sur les parties qui sonnent, puis arrondi doux des cretes sous 0,9"""
    e = np.sqrt(np.convolve(x ** 2, np.ones(882) / 882, 'same')); x = x * vise / np.sqrt((x[e > e.max() * .1] ** 2).mean())
    return np.where(abs(x) > .6, np.sign(x) * (.6 + .3 * np.tanh((abs(x) - .6) / .3)), x)
def voix(p):
    x = lit(p); x = x - x.mean(); e = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); i = np.where(e > e.max() * .012)[0]; x = x[max(0, i[0] - 220):i[-1] + 1300]
    x = sosfiltfilt(butter(2, [220, 6000], 'band', fs=F, output='sos'), x)          # haut-parleur et casque d'avion
    r = 220; x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r)
    return np.concatenate([np.zeros(int(.02 * F)), niveau(x, .13), np.zeros(int(.2 * F))])
def cloche(f, tau, duree, part):
    t = np.arange(int(duree * F)) / F; x = sum(a * np.sin(2 * np.pi * h * f * t) * np.exp(-t / (tau / k)) for h, a, k in part) * np.minimum(1, t / .004)
    return x
def tons():
    """Hauteurs et timbre : notre choix [E], le manuel dit seulement « carillon » (p. 621 et 622). Un coup par fichier : c'est le jeu de base qui repete le rouge."""
    P = ((1, 1, 1), (2, .45, 1.6), (3, .18, 2.4), (4.2, .07, 4))
    z = np.zeros(int(.2 * F))
    r = np.concatenate([cloche(880, .2, .62, P), z]); a = np.concatenate([cloche(587.33, .34, 1., P), z])
    t = np.arange(int(.55 * F)) / F; h = np.minimum(1, np.minimum(t / .01, (.55 - t) / .03)) * (np.sin(2 * np.pi * 1046.5 * t) + .15 * np.sin(2 * np.pi * 2093 * t)); h = np.concatenate([h, z])
    n = int(.11 * F); u = np.arange(n) / F; m = np.minimum(1, np.minimum(u / .006, (.11 - u) / .012)); d = np.concatenate([m * (np.sin(2 * np.pi * q * u) + .3 * np.sin(4 * np.pi * q * u)) for q in (987.77, 739.99) * 6] + [z])
    return {'ton_rouge': niveau(r, .15), 'ton_ambre': niveau(a, .13), 'ton_altitude': niveau(h, .11), 'ton_pa': niveau(d, .12)}
T = tons(); os.makedirs(D + 'sons', exist_ok=True); duree = {}; vraies = 0
for nom, fic, texte, _ in SONS:
    v = D + 'voix_vraies/' + fic + '.wav'; vraies += texte is not None and os.path.exists(v)
    x = T[fic] if texte is None else voix(v if os.path.exists(v) else D + 'essai/voix/' + fic + '.wav')
    assert abs(x).max() < .95 and abs(x[:5]).max() < .03 and abs(x[-5:]).max() < .001, fic
    ecrit_wav(D + 'sons/avio_' + fic + '.wav', x); duree[nom] = len(x) / F
ecrit_wav(D + 'sons/avio_ton_pa.wav', T['ton_pa'])
def ecrit(p, s): open(D + p + '.neuf', 'w', encoding='utf8', newline='\n').write(s); os.replace(D + p + '.neuf', D + p)
o = ['<?xml version="1.0" encoding="UTF-8"?>', '<!--', '  TBM 960 : sons du G3000. Bloc écrit par g3000/outils/ecrit_sons.py ; il se pose avec g3000/outils/pose_sons.py <dossier sound de l\'avion>,',
 '  qui copie aussi les wav. Ne pas le corriger à la main.',
 '  Pourquoi pas <AvionicSounds> : avec des fichiers wav, le jeu n\'accepte que des noms de places imposés [D page Wave Data Sound Properties] ;',
 '  les noms demandés par le G3000 (tone_warning, aural_pull_up_f...) n\'en font pas partie. Le greffon de l\'écran central reçoit ces demandes et écrit',
 '  le numéro du son dans L:1:TBM960_VOIX ; chaque ligne ci-dessous attend son numéro. Les files et les priorités restent celles du G3000.',
 '  %d sons. Voix : %s.' % (len(SONS) + 1, 'voix enregistrées' if vraies == len(SONS) - 3 else 'voix de Windows, provisoires, à remplacer avant toute publication'), '-->', '<SoundInfo Version="1.0">', '\t<MiscellaneousSounds>',
 '\t\t<!-- Pilote automatique débrayé [O p621 « AP chime »] : place prévue par le jeu, jouée par lui -->', '\t\t<Sound WwiseData="false" WwiseEvent="AP_DISENGAGE_SOUND" FileName="avio_ton_pa" ViewPoint="Inside"/>', '\t</MiscellaneousSounds>', '\t<SimVarSounds>']
f0 = None
for i, (nom, fic, texte, fam) in enumerate(SONS, 1):
    if fam != f0: o.append('\t\t<!-- %s -->' % fam); f0 = fam
    o += ['\t\t<Sound WwiseData="false" WwiseEvent="%s" FileName="avio_%s" ViewPoint="Inside" LocalVarEX1="TBM960_VOIX" Continuous="false" BreakOnStop="true">' % (PLACES[i - 1], fic), '\t\t\t<Range LowerBound="%.1f" UpperBound="%.1f"/>' % (i - .4, i + .4), '\t\t</Sound>']
o += ['\t</SimVarSounds>', '</SoundInfo>', '']; s = '\n'.join(o); xml.dom.minidom.parseString(s.encode('utf8')); ecrit('config/sound_extrait.xml', s)
ecrit('config/voix_a_enregistrer.csv', 'nom demandé par le jeu;fichier à poser dans g3000/voix_vraies;texte\n' + ''.join('%s;%s.wav;%s\n' % (n, f, t.replace('Tawz', 'TAWS')) for n, f, t, _ in SONS if t))
ecrit('greffons/src/79_table_sons.js', '/* 79_table_sons.js : ecrit par outils/ecrit_sons.py. Nom demande par le jeu de base : [numero dans sound.xml, duree en secondes] */\nG.SONS = {' + ', '.join('%s: [%d, %.2f]' % (n, i, duree[n] + .005) for i, (n, _, _, _) in enumerate(SONS, 1)) + '};\n')
t = sum(os.path.getsize(D + 'sons/' + f) for f in os.listdir(D + 'sons'))
print('%d sons, %.1f Mo, %d voix enregistrees, %d provisoires ; durees %.2f a %.2f s' % (len(SONS) + 1, t / 1e6, vraies, len(SONS) - 3 - vraies, min(duree.values()), max(duree.values())))
