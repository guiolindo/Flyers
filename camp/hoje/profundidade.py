"""Mapa de profundidade (Depth Anything V2 Small, ONNX, CPU) de uma foto → PNG 16 bits (claro = perto).
uso: python3 camp/hoje/profundidade.py <modelo.onnx> <foto> <saida.png>"""
import sys
import numpy as np
import onnxruntime as ort
from PIL import Image
mp, fp, out = sys.argv[1:4]
im = Image.open(fp).convert('RGB')
S = 518
w, h = im.size
sc = S / min(w, h)
W2, H2 = int(round(w * sc / 14)) * 14, int(round(h * sc / 14)) * 14
x = np.asarray(im.resize((W2, H2), Image.BICUBIC)).astype(np.float32) / 255
x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
x = x.transpose(2, 0, 1)[None].astype(np.float32)
s = ort.InferenceSession(mp, providers=['CPUExecutionProvider'])
d = s.run(None, {s.get_inputs()[0].name: x})[0][0]
d = (d - d.min()) / (d.max() - d.min() + 1e-9)
Image.fromarray((d * 65535).astype(np.uint16)).resize((w, h), Image.BICUBIC).save(out)
print('ok', d.shape)
