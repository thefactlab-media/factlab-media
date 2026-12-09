# makes the tape blade texture (yellow, inch marks) for the Blender macro shot. Run: python3 blade_tex.py out.png
import sys
from PIL import Image, ImageDraw, ImageFont
PXMM=48; LEN=80.0; W=25.4   # blade length shown (mm) and width
Z=1.5875                    # zero mark sits 1/16 in (1.5875 mm) beyond the blade end
img=Image.new("RGB",(int(LEN*PXMM),int(W*PXMM)),(246,196,24)); d=ImageDraw.Draw(img)
f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",int(5.5*PXMM))
H=img.size[1]
n=0
while True:
    r=n*25.4/16.0  # reading in mm from the zero
    x_mm_from_end=r-Z        # blade end is at reading Z... distance from blade end
    if x_mm_from_end>LEN: break
    if x_mm_from_end>=0:
        px=img.size[0]-int(x_mm_from_end*PXMM)
        L=0.28 if n%16==0 else 0.22 if n%8==0 else 0.17 if n%4==0 else 0.12 if n%2==0 else 0.08
        w=3 if n%16==0 else 2
        d.rectangle([px-w,H*(1-L) if False else 0,px+w,H*L],fill=(15,15,15))  # tick from the top edge
        if n%16==0 and n>0:
            d.text((px-int(1.2*PXMM),int(H*0.30)),str(n//16),font=f,fill=(15,15,15),anchor="rt")
    n+=1
img.save(sys.argv[1])
