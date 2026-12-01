"""Executor no PC (tarefa 'script python' da ponte): roda um script do Blender com variáveis de ambiente
e devolve stills em JPG ou a animação em MP4 de alta qualidade.
args: <script_blender.py (em PONTE_ENTRADA)> <modo: still|anim> <KEY=VAL ...> [-- args extras do script]
"""
import glob
import os
import subprocess
import sys
import time

ENT, OUT = os.environ["PONTE_ENTRADA"], os.environ["PONTE_SAIDA"]
BL = os.environ.get("BLENDER", r"D:\Edicao_tools\blender\blender-4.2.23-windows-x64\blender.exe")
FF = os.environ.get("FFMPEG", "ffmpeg")
a = sys.argv[1:]
extra = []
if "--" in a:
    i = a.index("--"); extra = a[i + 1:]; a = a[:i]
script, modo = os.path.join(ENT, a[0]), a[1]
env = dict(os.environ)
for kv in a[2:]:
    k, v = kv.split("=", 1); env[k] = v
work = os.path.join(r"D:\Edicao_tools\work\hoje", env.get("TAG", "x"))
os.makedirs(work, exist_ok=True)
fonts = r"D:\Edicao_tools\fonts"
args = [os.path.join(fonts, "Anton.ttf"), os.path.join(fonts, "InstrumentSerif-Italic.ttf"), work] + extra
t0 = time.time()
ja = sorted(glob.glob(os.path.join(work, env.get("PREFIX", "hoje_") + "*.png")))
print("quadros já prontos:", len(ja))
for f in ja:                                    # quadro cortado no meio (PNG inválido) é refeito
    try:
        from PIL import Image
        Image.open(f).verify()
    except Exception:
        os.remove(f); print("refazendo", f)
log = open(os.path.join(OUT, "blender.log"), "w", encoding="utf-8", errors="replace")
# ponte 2.0: lê a saída ao vivo e manda "PROGRESSO: n" a cada quadro salvo (a barra da tarefa anda)
NF_ = int(env.get("NF", "1")) if modo == "anim" else max(1, len(env.get("STILL", "0").split(",")))
p = subprocess.Popen([BL, "-b", "-P", script, "--"] + args, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace")
feitos = 0
for ln in p.stdout:
    log.write(ln)
    if ln.startswith("Saved:") or "skipping existing frame" in ln:
        feitos += 1
        print(f"PROGRESSO: {min(99, int(feitos * 100 / NF_))}", flush=True)
        print(ln.strip()[:120], flush=True)
p.wait()
log.close()
print("blender rc", p.returncode, "em", round(time.time() - t0), "s")
print(open(os.path.join(OUT, "blender.log"), encoding="utf-8", errors="replace").read()[-1500:])
if modo == "still":
    for f in sorted(glob.glob(os.path.join(work, "still_*.png"))):
        subprocess.run([FF, "-v", "error", "-y", "-i", f, "-q:v", "2", os.path.join(OUT, os.path.basename(f)[:-4] + ".jpg")])
else:
    pref = env.get("PREFIX", "hoje_")
    subprocess.run([FF, "-v", "error", "-y", "-framerate", "30", "-start_number", "0", "-i", os.path.join(work, pref + "%04d.png"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-pix_fmt", "yuv420p", os.path.join(OUT, env.get("TAG", "x") + ".mp4")])
print("ok")
