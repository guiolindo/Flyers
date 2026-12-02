"""Capa do Faltam 2 (versão antiga, o 2-janela). A capa ATUAL é thumb.py, aplicada no QUADRO 0 (pedido do Guilherme).
imagem de capa (attached_pic), sem mexer em nenhum quadro:
  ffmpeg -i video.mp4 -i capa.jpg -map 0 -map 1 -c copy -disposition:v:1 attached_pic saida.mp4
O modo antigo abaixo (trocar o quadro 0) fica só como alternativa.
uso: python3 camp/contagem/faltam2/capa.py <video_entrada.mp4> <video_saida.mp4> [capa.png]"""
import subprocess
import sys
import numpy as np
from PIL import Image
sys.argv = [sys.argv[0], '/dev/null'] + sys.argv[1:]
import importlib.util
sp = importlib.util.spec_from_file_location('f2', 'camp/contagem/faltam2/faltam2.py'); f2 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(f2)
f3, W, H = f2.f3, f2.W, f2.H
ENT, SAI = sys.argv[2], sys.argv[3]
PNG = sys.argv[4] if len(sys.argv) > 4 else SAI.replace('.mp4', '_capa.png')

foto, _ = f2.img_foto('y217', dict(cx=.5, cy=.45), 0)          # o abraço: a foto mais forte, duas pessoas
C = f2.C0 + np.array([0, -150])                                  # 2 um pouco mais alto para caber DIAS embaixo
img = f2.janela(foto, 1.0, C)
fundo_2 = 470 - 150 + f2.GH
d = f3.tm('DIAS', 190, -.03)
a = f3.place(d, (W - d.shape[1]) // 2, fundo_2 + 60)
img = img * (1 - a[..., None]) + f2.CRE * a[..., None]
for txt, s, dy, cor in (('EXPANSÃO CAMP  ·  4 · 5 · 6 DE DEZEMBRO', 34, 60 + d.shape[0] + 50, f2.CRE * .85),):
    m = f3.tmask(txt, f3.fnt('Inter.ttf', s, 'Bold'), 3)
    a = f3.place(m, (W - m.shape[1]) // 2, fundo_2 + dy)
    img = img * (1 - a[..., None]) + f2.LAR * a[..., None]
img = f3.marca(img)
img = img * f3.VIG + f3.GRAIN[0]
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(PNG)

# troca só o quadro 0: capa (1 quadro) + vídeo a partir do quadro 1; áudio copiado sem mexer
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', ENT, '-loop', '1', '-framerate', '30', '-i', PNG, '-filter_complex',
                '[1:v]trim=end_frame=1,format=yuv420p,setsar=1[c];[0:v]trim=start_frame=1,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v];[c][v]concat=n=2:v=1:a=0[o]',
                '-map', '[o]', '-map', '0:a', '-c:a', 'copy', '-c:v', 'libx264', '-b:v', '11M', '-maxrate', '14M', '-bufsize', '22M',
                '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', SAI], check=True)
print('ok', SAI, PNG)
