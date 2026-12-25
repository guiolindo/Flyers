# foco (azul), convidado retirado (vermelho), retoque de laser (circulo amarelo), com numero
import sys,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/400216165702/scratchpad/';C=json.load(open('/home/user/Flyers/fotos-15anos/unico.json'));ns=sys.argv[2:];c=6;w,h=318,318;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
W=Image.new('RGB',(c*w,((len(ns)+c-1)//c)*(h+4)),'white')
for i,n in enumerate(ns):
    a=Image.open(S+'u1/'+n).convert('RGB');a.thumbnail((w-4,h),1);k=np.asarray(Image.open(S+'u1/m/'+n[:-4]+'.png').convert('L').resize(a.size))[...,None]/255.;b=np.asarray(a)*(1-.45*k)+np.array([0,90,255.])*.45*k;a=Image.fromarray(b.astype('uint8'));d=ImageDraw.Draw(a);q=C[n[:-4]]
    for p in q.get('tira',[]): d.polygon([(x*a.width,y*a.height) for x,y in p],outline=(255,0,0))
    for key,cor in(('mais',(0,255,0)),('gente',(255,160,0)),('foco',(255,255,255))):
        for p in q.get(key,[]): d.polygon([(x*a.width,y*a.height) for x,y in p],outline=cor)
    for l in q.get('laser',[]): x,y,r=l[0]*a.width,l[1]*a.height,max(3,l[2]*a.width);d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,0),width=2)
    d.rectangle((0,0,92 if n[0]=='D' else 50,20),fill='yellow');d.text((2,0),n[:-4].replace('IMG_',''),fill='black',font=F);W.paste(a,(i%c*w,i//c*(h+4)))
W.save(S+sys.argv[1],quality=92)
