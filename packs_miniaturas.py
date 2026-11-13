# Gera folhas de miniaturas (com o nome de cada arquivo) para cada pasta de assets/packs.
# uso: python3 packs_miniaturas.py
import os, glob
from PIL import Image, ImageDraw
raiz='assets/packs'; saida=os.path.join(raiz,'_miniaturas'); os.makedirs(saida,exist_ok=True)
cell,cols,porfolha=180,10,100
pastas=sorted({os.path.dirname(f) for f in glob.glob(raiz+'/**/*.*',recursive=True)
               if f.lower().endswith(('.jpg','.png','.webp')) and '_miniaturas' not in f})
for p in pastas:
    fs=sorted(f for f in glob.glob(p+'/*') if f.lower().endswith(('.jpg','.png','.webp')))
    nome=os.path.relpath(p,raiz).replace('/',' - ')
    for k in range(0,len(fs),porfolha):
        lote=fs[k:k+porfolha]; rows=(len(lote)+cols-1)//cols
        s=Image.new('RGB',(cols*cell,rows*(cell+18)),(20,20,20)); d=ImageDraw.Draw(s)
        for i,f in enumerate(lote):
            im=Image.open(f).convert('RGB'); im.thumbnail((cell-6,cell-6))
            x,y=(i%cols)*cell,(i//cols)*(cell+18)
            s.paste(im,(x+(cell-im.width)//2,y+(cell-im.height)//2))
            d.text((x+4,y+cell+2),os.path.basename(f),fill=(230,230,230))
        out=os.path.join(saida,f'{nome} ({k//porfolha+1}).jpg'); s.save(out,quality=80); print(out)
