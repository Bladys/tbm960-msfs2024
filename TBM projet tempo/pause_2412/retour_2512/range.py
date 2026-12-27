# -*- coding: utf-8 -*-
from PIL import Image
R = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results" + "\\image-"
N = ["c9a8933cdc55222a078659255fe45c003966d8a0001b80cc44ba94bc97f390d9", "9e6af2669273da05f18f324eee48b0685b84821f18d6e9105bcf249e795a322a", "348b46d1a2e71696fac277a7eef78a422abbbc0a9ac9b887e99db7cce4b719d5", "09b53275a4b50201dff944d0a0a098e3c5ed503f9514df448945bebb146afbea", "6ba8db67ef77291a15607006f35377b86f859b31c374fe4d0ae72b0600137a1f"]
T = ["930_1_profil_gauche", "930_2_porte_pilote_tranche_avant", "930_3_porte_pilote_dedans_depuis_le_siege", "930_4_porte_pilote_dedans_depuis_dehors", "930_5_poste_montant_gauche"]
for n, t in zip(N, T):
    im = Image.open(R + n + ".webp").convert("RGB"); im.save("pause_2412/retour_2512/%s.png" % t); print(t, im.size)
