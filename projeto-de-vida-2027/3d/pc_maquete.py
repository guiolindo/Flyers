"""Executor no PC (ponte, script python): roda um script de cena (blender_maquete.py / blender_paisagem.py)
e devolve <nome>.png + pilares.json.  args: <script.py> <res%> <amostras> [KEY=VAL ...]"""
import os, shutil, subprocess, sys, time
ENT, OUT = os.environ['PONTE_ENTRADA'], os.environ['PONTE_SAIDA']
BL = os.environ.get('BLENDER', r'D:\Edicao_tools\blender\blender-4.2.23-windows-x64\blender.exe')
work = r'D:\Edicao_tools\work\projeto_vida'
os.makedirs(work, exist_ok=True)
env = dict(os.environ)
for kv in sys.argv[4:]:
    k, v = kv.split('=', 1); env[k] = v
t0 = time.time()
r = subprocess.run([BL, '-b', '-P', os.path.join(ENT, sys.argv[1]), '--', os.path.join(ENT, 'planta.jpg'),
                    r'D:\Edicao_tools\fonts\Anton.ttf', work, sys.argv[2], sys.argv[3]], capture_output=True, text=True, errors='replace', env=env)
print('rc', r.returncode, round(time.time() - t0), 's')
print('\n'.join(l for l in r.stdout.splitlines() if 'BLENDER_OK' in l or 'Error' in l or 'Traceback' in l or 'line ' in l)[-2500:])
print(r.stderr[-1500:])
for f in ('maquete.png', 'pilares.json'):
    if os.path.exists(os.path.join(work, f)):
        shutil.copy(os.path.join(work, f), os.path.join(OUT, f))
