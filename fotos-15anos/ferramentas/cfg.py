# grava recortes marcados na imagem grande de conferencia. uso no python: u('7123',P,foco=[...],...) com P=(largura,altura) da imagem
import json
C=json.load(open('/home/user/Flyers/fotos-15anos/unico.json'));D=(1245,934);R=(867,1300);H=(1400,933);V=(866,1300)
def u(n,P=H,laser=None,**k):
    n=n if n.startswith('DSCN') else 'IMG_'+n;d=C.setdefault(n,{})
    for a in ('foco','mais','tira','gente'):
        if a in k: k[a]=[[[round(x/P[0],4),round(y/P[1],4)] for x,y in p] for p in k[a]]
    if laser: d['laser']=[[round(q[0]/P[0],4),round(q[1]/P[1],4),round(q[2]/P[0],4),q[3]]+([round(q[4]/P[0],4),round(q[5]/P[1],4)] if len(q)>4 else []) for q in laser]
    if 'aj' in k: d.setdefault('ajuste',{}).update(k.pop('aj'))
    d.update(k)
def fim(): json.dump(C,open('/home/user/Flyers/fotos-15anos/unico.json','w'),indent=0)
