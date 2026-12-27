#!/bin/bash
# photo.sh sortie.png [largeur]  : photographie la fenetre du jeu, meme couverte par une autre, sans toucher aux fenetres du joueur
s="$1"; l="${2:-0}"; f="gfxcapture=window_exe='(?i)FlightSimulator2024':capture_cursor=0:max_framerate=30,hwdownload,format=bgra"; [ "$l" -gt 0 ] && f="$f,scale=$l:-2:flags=lanczos"
timeout "${LIMITE_PHOTO:-15}" ffmpeg -hide_banner -loglevel error -y -f lavfi -i "$f" -frames:v 1 -update 1 "$s" && ls -la "$s" | awk '{print $5, $9}'
