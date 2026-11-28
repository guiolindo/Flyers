# Executado no PC pela Ponte GPU (tarefa "script"): descompacta as camadas e roda animar.py.
# args: <modo...>  ex.: intro   |   loop   |   intro loop
import os, subprocess, sys, tempfile, zipfile, time
ent, sai = os.environ['PONTE_ENTRADA'], os.environ['PONTE_SAIDA']
tmp = tempfile.mkdtemp()
zipfile.ZipFile(os.path.join(ent, 'mulheres_camadas.zip')).extractall(tmp)
for modo in (sys.argv[1:] or ['intro']):
    t0 = time.time()
    out = os.path.join(sai, f'mulheres-de-fe_{modo}_1920x1080.mp4')
    r = subprocess.run([sys.executable, os.path.join(tmp, 'animar.py'), tmp, out, modo, '30'])
    print(modo, 'código', r.returncode, f'{time.time() - t0:.0f}s', flush=True)
    if r.returncode:
        sys.exit(r.returncode)
