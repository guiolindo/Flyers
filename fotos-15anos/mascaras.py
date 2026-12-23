import sys,time,numpy as np
from PIL import Image,ImageOps
from rembg import new_session,remove
s=new_session('birefnet-portrait')
for n in sys.argv[1:]:
    t=time.time(); im=ImageOps.exif_transpose(Image.open(f'full/{n}')).convert('RGB'); im.thumbnail((2000,2000))
    remove(im,session=s,only_mask=True).save(f'masc/{n[:-4]}.png'); print(n,round(time.time()-t),'s',flush=True)
