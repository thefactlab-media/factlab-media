#!/bin/sh
# NASA photos (public domain) from images-assets.nasa.gov, 'large' size: 6900992 (Eagle in orbit) and as11-40-5903 (Aldrin on the surface).
# Cropped to 9:16 with a slow pan, 30 fps.
ffmpeg -y -loop 1 -framerate 30 -t 3.2 -i assets/6900992.jpg -vf "scale=-2:1920,crop=1080:1920:'740+40*t/3.2':0" assets/eagle/f%04d.png
ffmpeg -y -loop 1 -framerate 30 -t 2.8 -i assets/as11-40-5903.jpg -vf "scale=-2:1920,crop=1080:1920:'480+60*t/2.8':0" assets/surface/f%04d.png
