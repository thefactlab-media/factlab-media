#!/bin/sh
# Real photo (Clemens Vasters, CC BY 2.0, via Wikimedia Commons: "De Havilland Comet 1A G-ALYU Fuselage Panel (27698073420).jpg")
# downloaded as the 1920px thumbnail to panel_full.jpg, then cropped to 9:16 with a slow pan, 3.2 s at 30 fps:
mkdir -p assets/panel
ffmpeg -y -loop 1 -framerate 30 -i assets/panel_full.jpg -t 3.2 -vf "crop=626:1113:'650+330*t/3.2':30,scale=1080:1920:flags=lanczos" assets/panel/f%04d.png
