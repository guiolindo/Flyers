"""Executor no PC: recorte das PESSOAS em vídeo (RobustVideoMatting, mobilenetv3) → máscara alfa em MP4 (cinza).
Serve para pôr o letreiro ATRÁS das pessoas (mãos levantadas na frente das palavras).
args: <video> <inicio_s> <dur_s> [downsample=0.4]
"""
import os, subprocess, sys, glob
import numpy as np
import torch
from PIL import Image
ENT, OUT = os.environ['PONTE_ENTRADA'], os.environ['PONTE_SAIDA']
FF = os.environ.get('FFMPEG', 'ffmpeg')
RVM = os.environ.get('RVM_DIR', r'D:\Edicao_tools\rvm')
src, t0, dur = os.path.join(ENT, sys.argv[1]), sys.argv[2], sys.argv[3]
ds = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
repo = RVM if os.path.exists(os.path.join(RVM, 'model')) else next(d for d in glob.glob(RVM + r'\*') if os.path.exists(os.path.join(d, 'model')))
sys.path.insert(0, repo)
from model import MattingNetwork
ck = next(iter(glob.glob(RVM + r'\**\rvm_mobilenetv3.pth', recursive=True)))
m = MattingNetwork('mobilenetv3').eval()
m.load_state_dict(torch.load(ck, map_location='cpu'))
work = os.path.join(r'D:\Edicao_tools\work\hoje\rvm', os.path.splitext(sys.argv[1])[0] + '_' + t0)
os.makedirs(work, exist_ok=True)
for f in glob.glob(work + r'\*.png'): os.remove(f)
subprocess.run([FF, '-v', 'error', '-ss', t0, '-t', dur, '-i', src, '-vf', 'fps=30', os.path.join(work, 'f_%05d.png')])
fs = sorted(glob.glob(work + r'\f_*.png'))
rec = [None] * 4
torch.set_num_threads(os.cpu_count())
with torch.no_grad():
    for i, f in enumerate(fs):
        x = torch.from_numpy(np.asarray(Image.open(f).convert('RGB'))).permute(2, 0, 1)[None].float() / 255
        fgr, pha, *rec = m(x, *rec, downsample_ratio=ds)
        Image.fromarray((pha[0, 0].numpy() * 255).astype(np.uint8)).save(os.path.join(work, f'a_{i:05d}.png'))
        if i % 20 == 0: print(i, len(fs), flush=True)
base = os.path.splitext(sys.argv[1])[0]
subprocess.run([FF, '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(work, 'a_%05d.png'), '-c:v', 'libx264', '-crf', '12',
                '-pix_fmt', 'yuv420p', os.path.join(OUT, f'{base}_{t0}_alfa.mp4')])
print('ok', len(fs))
