# Recorta a pessoa da foto (sem fundo) e salva PNG transparente.
# uso: python3 recortar.py foto.jpg saida.png [altura_max_do_corte]
import sys
from PIL import Image
from rembg import remove, new_session

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
if len(sys.argv) > 3:  # corta antes de objetos à frente da pessoa (mesa, púlpito)
    im = im.crop((0, 0, im.width, int(sys.argv[3])))
out = remove(im, session=new_session('birefnet-portrait'))
out = out.crop(out.getbbox())
out.save(dst)
print(dst, out.size)
