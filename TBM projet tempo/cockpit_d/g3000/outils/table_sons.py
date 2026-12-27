"""Table unique des sons du G3000 : nom demande par le jeu de base, fichier wav, texte dit ou nature, place dans sound.xml.
Avec des fichiers wav, sound.xml n'accepte que des noms de places imposes (page Wave Data Sound Properties du SDK 2024) :
douze par famille. Le numero d'un son est son rang dans cette table, a partir de 1 ; c'est ce que le greffon ecrit dans L:1:TBM960_VOIX."""
H = 'one two three four five six seven eight nine ten eleven twelve'.split()
SONS = [
 # les plus importants d'abord : ils prennent les douze places « warning_cockpit »
 ('tone_warning', 'ton_rouge', None, 'Carillons'), ('tone_caution', 'ton_ambre', None, 'Carillons'), ('tone_altitude_alert_default', 'ton_altitude', None, 'Carillons'),
 ('aural_pull_up_f', 'pull_up', 'Pull up!', 'Terrain, TAWS de classe B'), ('aural_terrain_terrain_f', 'terrain_terrain', 'Terrain, terrain!', 'Terrain, TAWS de classe B'),
 ('aural_too_low_terrain_f', 'too_low_terrain', 'Too low. Terrain!', 'Terrain, TAWS de classe B'), ('aural_sink_rate_f', 'sink_rate', 'Sink rate.', 'Terrain, TAWS de classe B'),
 ('aural_dont_sink_f', 'dont_sink', "Don't sink.", 'Terrain, TAWS de classe B'), ('aural_500_f', '500', 'Five hundred.', 'Terrain, TAWS de classe B'),
 ('aural_minimums_f', 'minimums', 'Minimums. Minimums.', 'Minimums'), ('aural_use_oxygen_mask_f', 'use_oxygen_mask', 'Use oxygen mask.', 'Cabine'), ('aural_traffic_f', 'traffic', 'Traffic.', 'Trafic'),
 # etat du TAWS et descente
 ('aural_vertical_track_f', 'vertical_track', 'Vertical track.', 'Descente'), ('aural_taws_system_test_ok_f', 'taws_test_ok', 'Tawz system test, OK.', 'Terrain, TAWS de classe B'),
 ('aural_taws_not_available_f', 'taws_not_available', 'Tawz not available.', 'Terrain, TAWS de classe B'), ('aural_taws_available_f', 'taws_available', 'Tawz available.', 'Terrain, TAWS de classe B'),
 ('aural_taws_system_failure_f', 'taws_failure', 'Tawz system failure.', 'Terrain, TAWS de classe B'),
 # suite de « Traffic » : hauteur, relevement, distance
 ('aural_high_f', 'high', 'High.', 'Trafic'), ('aural_low_f', 'low', 'Low.', 'Trafic'), ('aural_same_altitude_f', 'same_altitude', 'Same altitude.', 'Trafic'),
 ('aural_altitude_not_available_f', 'altitude_not_available', 'Altitude not available.', 'Trafic'), ('aural_no_bearing_f', 'no_bearing', 'No bearing.', 'Trafic'),
 ('aural_less_than_one_mile_f', 'less_than_one_mile', 'Less than one mile.', 'Trafic'), ('aural_one_mile_f', 'one_mile', 'One mile.', 'Trafic'),
] + [('aural_%s_o_clock_f' % h, '%s_o_clock' % h, "%s o'clock." % h.capitalize(), 'Trafic') for h in H] \
  + [('aural_%s_miles_f' % h, '%s_miles' % h, '%s miles.' % h.capitalize(), 'Trafic') for h in H[1:10]] + [('aural_autothrottle_f', 'autothrottle', 'Autothrottle.', 'Automanette debrayee')]
# « More than ten miles » (trafic) a laisse sa place a l'automanette le 27/12 : les 46 places du jeu sont prises, et une alerte de trafic part toujours de plus pres
# custom_instrument_sound_01 et 02 sont deja prises par la version « sons du 930 »
PLACES = ['custom_warning_cockpit_sound_%02d' % i for i in range(1, 13)] + ['custom_warning_headset_sound_%02d' % i for i in range(1, 13)] \
       + ['custom_instrument_sound_%02d' % i for i in range(3, 13)] + ['custom_ground_sound_%02d' % i for i in range(1, 13)]
assert len(SONS) <= len(PLACES) and len({s[0] for s in SONS}) == len(SONS) and len({s[1] for s in SONS}) == len(SONS)
if __name__ == '__main__':
    import json, sys
    sys.stdout.write(json.dumps([[s[1], s[2]] for s in SONS if s[2]]))
