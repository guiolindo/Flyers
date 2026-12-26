"""O que e cada coisa na foto (SegFormer-B5 treinado em cenas ADE20K): parede, pessoa, teto, piso, mesa...  Roda local, a foto nao sai daqui.
uso: cenario.py <fotos> <saida> nomes...   grava <nome>.npy com probabilidades [parede, pessoa, teto/viga, piso, planta] em 1/4 do tamanho 1600"""
import numpy as np, cv2, os, sys, onnxruntime as ort
from PIL import Image, ImageOps
G = dict(parede=[0, 1, 25, 8, 14, 32], pessoa=[12], teto=[5, 42, 93], piso=[3, 28, 6, 11, 52, 9, 13, 29], planta=[4, 17, 66, 72])
_s = None
def sessao():
    global _s
    if _s is None: o = ort.SessionOptions(); o.enable_cpu_mem_arena = False; o.intra_op_num_threads = int(os.environ.get('NT', 2)); _s = ort.InferenceSession(os.path.expanduser('~/.cache/modelos/segb5.onnx'), o, providers=['CPUExecutionProvider'])
    return _s
def passa(v):
    x = ((v.astype(np.float32) / 255 - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]; l = sessao().run(None, {sessao().get_inputs()[0].name: x})[0][0]; e = np.exp(l - l.max(0)); return e / e.sum(0)
def cena(v, lado=1024):
    H, W = v.shape[:2]; t = lado / max(H, W); h, w = int(H * t) // 32 * 32, int(W * t) // 32 * 32; p = passa(cv2.resize(v, (w, h), interpolation=cv2.INTER_AREA)); return np.stack([p[i].sum(0) for i in G.values()], -1), p.argmax(0)
if __name__ == '__main__':
    e, sd, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True)
    for n in so:
        if os.path.exists(f'{sd}/{n[:-4]}.npy'): continue
        i = Image.open(f'{e}/{n}'); i.draft('RGB', (1600, 1600)); p, _ = cena(np.asarray(ImageOps.exif_transpose(i).convert('RGB'))); np.save(f'{sd}/{n[:-4]}.npy', p.astype(np.float16)); print(n, flush=True)
