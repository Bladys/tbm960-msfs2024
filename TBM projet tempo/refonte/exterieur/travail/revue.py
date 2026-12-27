from planche import *
for f in ("u1_blanc_deux.png", "u1_derive_haut_deux.png", "u1_derive_bas_deux.png", "etiq_aile_texture.png", "z_pale4.png", "u1_ventre.png", "z_aile2.png", "z_nez2.png", "z_ar2.png", "vu_pb_pied_jeu_poste.png", "vu_pb_gauche_jeu_poste.png", "vu_capot_ar_zebre0.png", "vu_capot_g_zebre0.png", "nx_riv.png", "k_tout_mel.png", "n_tout_mel.png", "k_pb_nous.png", "k_pb_vrai.png", "k_hub_nous.png", "k_capot_nous.png", "k_derive_nous.png", "pr_pied_stab.png", "pr_carenage_cote.png", "vo_sorti_dessous_blanc.png", "tex_aile_livrees.png", "kz_f1.png", "kz_pointe.png"):
    print(f, Image.open(W + f).size if os.path.exists(W + f) else "absent", flush=True)
planche([[(W + "d_D-FTCU.png", "D-FTCU"), (W + "d_N132.png", "N132")]], W + "d_deux.png")
planche([[(W + "u1_blanc_deux.png", "")], [(W + "u1_derive_haut_deux.png", "")], [(W + "u1_derive_bas_deux.png", "")]], W + "revue_u1.png", 900)
