# nova grande | ao lado: original e, em azul, quem esta marcado como foco
import sys
sys.path.insert(0,'/home/user/Flyers/fotos-15anos')
import numpy as np
from PIL import Image,ImageDraw,ImageOps,ImageFont
from concurrent.futures import ThreadPoolExecutor as T
F='/tmp/claude-0/s/400216165702/ponte3/full/';S='/tmp/claude-0/s/400216165702/scratchpad/'
def f(n):
    f=n if n.startswith('DSCN') else 'IMG_'+n.replace('IMG_','').replace('.JPG','')+'.JPG';f=f.replace('.JPG','')+'.JPG'
    v=Image.open(S+'u1/'+f).convert('RGB');m=Image.open(S+'u1/m/'+f[:-4]+'.png').convert('L');c=v.copy();o=Image.open(F+f);o.draft('RGB',(1300,1300));o=ImageOps.exif_transpose(o.convert('RGB'))
    v.thumbnail((1400,934) if v.width>v.height else (1400,1300),1);l=440;c.thumbnail((l,600),1);o.thumbnail((l,600),1);a=np.asarray(c).astype(float);k=np.asarray(m.resize(c.size))[...,None]/255.;a=a*(1-.5*k)+np.array([0,90,255.])*.5*k
    W=Image.new('RGB',(v.width+l+8,max(v.height,o.height+c.height+10)),'white');W.paste(v,(0,0));W.paste(o,(v.width+8,0));W.paste(Image.fromarray(a.astype('uint8')),(v.width+8,o.height+10));d=ImageDraw.Draw(W);d.rectangle((0,0,210,44),fill='yellow');d.text((8,4),f[:-4].replace('IMG_',''),fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32));W.save(S+'uv/'+f[:-4]+'.jpg',quality=88)
with T(3) as t: list(t.map(f,sys.argv[1:]))
