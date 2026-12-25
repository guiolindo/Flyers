"""Contorno fino das pessoas (BiRefNet retrato, MIT): fio de cabelo, vao entre braco e corpo. Roda aqui, a foto nao sai.
uso: recorte.py <originais> <saida> nomes...   grava <nome>.png (0..255) no enquadramento da original, lado 2048"""
import numpy as np, cv2, os, sys, time, onnxruntime as ort
from suave import abre
def sessao(nt=4):
    o = ort.SessionOptions(); o.enable_cpu_mem_arena = False; o.intra_op_num_threads = nt
    return ort.InferenceSession(os.path.expanduser('~/.cache/modelos/birefnet-retrato.onnx'), o, providers=['CPUExecutionProvider'])
if __name__ == '__main__':
    e, sd, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); s = None
    for n in so:
        if os.path.exists(f'{sd}/{n[:-4]}.png'): continue
        if s is None: s = sessao(int(os.environ.get('NT', 4)))
        t = time.time(); v = abre(f'{e}/{n}'); H, W = v.shape[:2]; x = cv2.resize(v, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        x = ((x - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]; a = s.run(None, {s.get_inputs()[0].name: x})[-1].squeeze(); a = 1 / (1 + np.exp(-a)) if a.min() < 0 or a.max() > 1 else a
        k = 2048 / max(H, W); a = cv2.resize(a.astype(np.float32), (int(W * k), int(H * k)), interpolation=cv2.INTER_CUBIC).clip(0, 1); g = cv2.resize(v, a.shape[::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        a = np.clip(cv2.ximgproc.guidedFilter(g, a, 4, 1e-5), 0, 1); cv2.imwrite(f'{sd}/{n[:-4]}.png', (a * 255 + .5).astype(np.uint8)); print(n, round(time.time() - t, 1), flush=True)
