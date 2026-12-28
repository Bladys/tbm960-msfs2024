"""Assemble les trois greffons du G3000 : greffons/src/*.js -> greffons/pret/TBM960_MFD.js, TBM960_PFD.js, TBM960_GTC.js
   et la page a part greffons/pret/Secours/ (instrument MD302). Chaque fichier est une seule fonction, sans rien laisser de global,
   en caracteres simples (accents en \\u....), puis verifie par node --check. A relancer apres tout changement de config/systems_extrait.cfg.

   assemble.py                                          ecrit greffons/pret, a l'adresse habituelle Rays/TBM960/G3000
   assemble.py --adresse Rays/AUTRE/G3000 --sortie X    ecrit X/pret (a copier tel quel dans html_ui/Pages/VCockpit/Instruments/Rays/AUTRE/G3000)
                                                        et X/config (panel.cfg, panel.xml, panel_numeros.xml) avec cette adresse, sans toucher a g3000/"""
import hashlib, json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
B = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/'
S = B + 'greffons/src/'; P = B + 'greffons/pret/'
ADRESSE = 'Rays/TBM960/G3000'; INSTR = '/Pages/VCockpit/Instruments/'      # seul endroit ou l'adresse est ecrite, avec config/panel*.*
adresse = ADRESSE; defaut = lambda: 'coui://html_ui' + INSTR + adresse + '/'
LISTE = {
    'TBM960_MFD.js': (['00_base', '05_lecture', '06_numeros', '10_bande', '20_cas', '30_synoptiques', '31_synoptiques_avion', '49_tables_perf', '50_perf', '54_tables_couple', '55_automanette', '56_table_memoire', '57_memoire', '65_radar', '66_radar_moteur', '79_table_sons', '80_sons', '45_demarrage', '46_liste', '90_commun', '91_mfd'], 'mfd', 'wtg3000mfd'),
    'TBM960_PFD.js': (['00_base', '05_lecture', '06_numeros', '10_bande', '20_cas', '30_synoptiques', '31_synoptiques_avion', '60_composite', '65_radar', '66_radar_moteur', '45_demarrage', '90_commun', '92_pfd'], 'pfd', 'wtg3000pfd'),
    'TBM960_GTC.js': (['00_base', '05_lecture', '06_numeros', '40_gtc', '41_habillage', '65_radar', '66_radar_moteur', '67_radar_page', '45_demarrage', '90_commun', '93_gtc'], 'gtc', 'wtg3000gtc'),
}
def ascii_(s): return ''.join(c if ord(c) < 128 else ('\\u%04x' % ord(c) if ord(c) < 65536 else '\\u{%x}' % ord(c)) for c in s)
def ecrit(chemin, s):
    open(chemin + '.neuf', 'w', encoding='ascii', newline='\n').write(s); os.replace(chemin + '.neuf', chemin)
    r = subprocess.run(['node', '--check', chemin], capture_output=True, text=True); assert r.returncode == 0, r.stderr[:600]
def corps(noms):
    r = []
    for n in noms:
        p = S + n + '.js'
        if os.path.exists(p): r.append('\n/* ================ %s ================ */\n' % n + open(p, encoding='utf8').read().rstrip() + '\n')
        else: raise SystemExit('module absent : ' + n)
    return ascii_(''.join(r))
def version():
    """repere montre par la page Display Status : heure du dernier changement et empreinte de tous les modules ; le meme dans tous les fichiers, quelle que soit l'adresse"""
    L = sorted(f for f in os.listdir(S) if f.endswith('.js')); h = hashlib.sha1(); [h.update(open(S + f, 'rb').read()) for f in L]
    return time.strftime('%d.%m %H:%M', time.localtime(max(os.path.getmtime(S + f) for f in L if f not in ('06_numeros.js', '79_table_sons.js')))) + ' ' + h.hexdigest()[:4]
def table_memoire():
    """56_table_memoire.js : variables gardees du poste, dans l'ordre de comportements/outils/memoire_poste.py (sans MEM_OK ni MEM_N)"""
    import importlib.util; s = importlib.util.spec_from_file_location('memoire_poste', B + '../comportements/outils/memoire_poste.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    t = '/* 56_table_memoire.js : ecrit par outils/assemble.py depuis comportements/outils/memoire_poste.py, ne pas modifier */\nG.MEM = { version: %d, noms: %s };\n' % (m.VERSION, json.dumps([n for n, _ in m.GARDEES if n not in ('MEM_OK', 'MEM_N')]))
    f = S + '56_table_memoire.js'
    if not os.path.exists(f) or open(f, encoding='utf8').read() != t: open(f, 'w', encoding='utf8', newline='\n').write(t)
def tout():
    import numeros; numeros.ecrit(); table_memoire()
    for f, (noms, court, globale) in LISTE.items():
        s = ('/* %s : greffon du TBM 960 pour le G3000 v2 du jeu. Assemble par outils/assemble.py : ne pas modifier ici, mais dans greffons/src. */\n' % f
             + '(function (sdk, garmin, common, %s) {\n"use strict";\nconst G = { VERSION: "%s" };\n' % (court, version())
             + 'G.ADRESSE = ((document.currentScript && document.currentScript.src) || "%s").replace(/[^\\/]*$/, "");\n' % defaut()
             + corps(noms) + '\n})(msfssdk, garminsdk, wtg3000common, %s);\n' % globale)
        ecrit(P + f, s); print('%-16s %6d octets, %d modules' % (f, len(s), len(noms)))
    import ecrit_listes; ecrit_listes.ecrit(P)
def secours():
    """page a part : instrument de secours MD302 et compteur d'heures (dossier greffons/pret/Secours)"""
    D = P + 'Secours/'; os.makedirs(D, exist_ok=True); d = defaut() + 'Secours/'
    js = ('/* TBM960_Secours.js : instrument de secours MD302 et compteur d\'heures du TBM 960. Assemble par outils/assemble.py : ne pas modifier ici, mais dans greffons/src. */\n'
          '(function () {\n"use strict";\nconst G = { VERSION: "%s" };\nG.ADRESSE = ((document.currentScript && document.currentScript.src) || "%s").replace(/[^\\/]*$/, "");\n' % (version(), d)
          + corps(['00_base', '05_lecture', '06_numeros', '70_secours', '71_secours_jeu']) + '\n})();\n')
    ecrit(D + 'TBM960_Secours.js', js)
    html = ('<script type="text/html" id="TBM960_SECOURS">\n\t<div id="Mainframe">\n\t\t<div id="Electricity">\n\t\t\t<div id="Secours"></div>\n\t\t</div>\n\t</div>\n</script>\n'
            '<link rel="stylesheet" href="TBM960_Secours.css" />\n<script type="text/html" import-script="%s%s/Secours/TBM960_Secours.js"></script>\n' % (INSTR, adresse))
    css = ('/* TBM 960 : instrument de secours et compteur d\'heures. Le dessin est pose par le JavaScript. */\ntbm960-secours { display: block; position: absolute; left: 0; top: 0; width: 100%; height: 100%; overflow: hidden; background: #000000; }\n'
           'tbm960-secours #Mainframe, tbm960-secours #Electricity, tbm960-secours #Secours { position: absolute; left: 0; top: 0; width: 100%; height: 100%; overflow: hidden; }\n')
    for f, t in (('TBM960_Secours.html', html), ('TBM960_Secours.css', css)):
        open(D + f + '.neuf', 'w', encoding='ascii', newline='\n').write(t); os.replace(D + f + '.neuf', D + f)
    print('%-16s %6d octets' % ('TBM960_Secours', len(js)))
def ailleurs(sortie):
    """copie complete pour un autre nom de paquet : polices, greffons, page de secours et reglages, avec l'adresse demandee"""
    global P
    P = sortie.replace('\\', '/').rstrip('/') + '/pret/'; os.makedirs(P + 'Fonts', exist_ok=True); tout(); secours()
    for f in os.listdir(B + 'greffons/pret/Fonts'):
        if not f.endswith('.neuf'): shutil.copyfile(B + 'greffons/pret/Fonts/' + f, P + 'Fonts/' + f)
    C = P[:-5] + 'config/'; os.makedirs(C, exist_ok=True)
    for f in ('panel.cfg', 'panel.xml', 'panel_numeros.xml'):
        t = open(B + 'config/' + f, encoding='utf8').read(); n = t.count(ADRESSE); t = t.replace(ADRESSE, adresse); open(C + f, 'w', encoding='utf8', newline='\n').write(t); print('%-20s %d adresses changees' % (f, n))
    reste = [os.path.join(d, f) for d, _, L in os.walk(P[:-5]) for f in L if f.endswith(('.js', '.html', '.css', '.cfg', '.xml')) and adresse != ADRESSE and ADRESSE in open(os.path.join(d, f), encoding='utf8').read()]
    print('ancienne adresse encore presente :', reste or 'nulle part')
if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(); a.add_argument('--adresse', default=ADRESSE); a.add_argument('--sortie'); a = a.parse_args(); adresse = a.adresse.strip('/')
    if a.sortie: ailleurs(a.sortie)
    elif adresse != ADRESSE: raise SystemExit('avec --adresse, donner aussi --sortie')
    else: tout(); secours()
