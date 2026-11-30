"""Recorte das PESSOAS em vídeo (RobustVideoMatting, ONNX, CPU) → máscara alfa em MP4 cinza (mesmo tamanho do vídeo).
uso: python3 camp/hoje/recorte_rvm.py <rvm_mobilenetv3_fp32.onnx> <video> <inicio_s> <dur_s> <saida.mp4> [downsample=0.3]"""
import subprocess
import sys
import numpy as np
import onnxruntime as ort
mp, vid, t0, dur, out = sys.argv[1:6]
ds = float(sys.argv[6]) if len(sys.argv) > 6 else 0.3
pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', vid],
                    capture_output=True, text=True).stdout.strip().split(',')
w, h = int(pr[0]), int(pr[1])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', t0, '-t', dur, '-i', vid, '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
s = ort.InferenceSession(mp, providers=['CPUExecutionProvider'])
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
dr = np.array([ds], np.float32)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{w}x{h}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i, f in enumerate(fr):
    src = (f.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    fgr, pha, *rec = s.run(None, {'src': src, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': dr})
    enc.stdin.write((pha[0, 0] * 255).astype(np.uint8).tobytes())
    if i % 30 == 0:
        print(i, len(fr), flush=True)
enc.stdin.close(); enc.wait()
print('ok', out, len(fr))
