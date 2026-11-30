"""Executor no PC: câmera lenta 3x com RIFE (rife-v4.6) dos clipes enviados. args: <fator> <arquivos...>"""
import glob, os, shutil, subprocess, sys
ENT, OUT = os.environ['PONTE_ENTRADA'], os.environ['PONTE_SAIDA']
FF = os.environ.get('FFMPEG', 'ffmpeg')
RD = r'D:\Edicao_tools\rife\rife-ncnn-vulkan-20221029-windows'
k = int(sys.argv[1])
for name in sys.argv[2:]:
    src = os.path.join(ENT, name); base = os.path.splitext(name)[0]
    w = os.path.join(r'D:\Edicao_tools\work\hoje\rife', base); i, o = w + r'\in', w + r'\out'
    shutil.rmtree(w, ignore_errors=True); os.makedirs(i); os.makedirs(o)
    subprocess.run([FF, '-v', 'error', '-i', src, '-vf', 'fps=30', os.path.join(i, '%06d.png')])
    n = len(os.listdir(i))
    r = subprocess.run([os.path.join(RD, 'rife-ncnn-vulkan.exe'), '-i', i, '-o', o, '-m', os.path.join(RD, 'rife-v4.6'), '-n', str(n * k)],
                       capture_output=True, text=True)
    print(base, n, '->', len(os.listdir(o)), r.returncode, r.stderr[-300:])
    subprocess.run([FF, '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(o, '%08d.png'), '-c:v', 'libx264', '-crf', '13',
                    '-preset', 'slow', '-pix_fmt', 'yuv420p', os.path.join(OUT, base + f'_x{k}.mp4')])
print('ok')
