"""SÓ LEITURA no PC: acha na Área de Trabalho a pasta parecida com "Vídeos para TikTok e Instagram", lista tudo,
copia os .md, traz o episódio 8 (reduzido a 720p) e miniaturas dos outros episódios. Não apaga nem altera nada."""
import glob, os, re, shutil, subprocess, unicodedata, zipfile
OUT = os.environ['PONTE_SAIDA']; FF = os.environ.get('FFMPEG', 'ffmpeg')
DESK = r'C:\Users\Administrador\Desktop'


def norm(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


cands = []
for raiz in (DESK, os.path.join(DESK, 'Edição')):
    try:
        for n in os.listdir(raiz):
            p = os.path.join(raiz, n)
            if os.path.isdir(p) and ('tiktok' in norm(n) or ('video' in norm(n) and 'insta' in norm(n))):
                cands.append(p)
    except Exception as e:
        print('erro', raiz, e)
print('PASTAS:', cands, flush=True)
if not cands:
    print('Área de trabalho:', os.listdir(DESK))
    raise SystemExit
base = cands[0]
lst, mds, videos = [], [], []
for dp, dn, fn in os.walk(base):
    for f in fn:
        p = os.path.join(dp, f)
        try:
            sz = os.path.getsize(p)
        except Exception:
            sz = -1
        rel = os.path.relpath(p, base)
        lst.append(f'{sz:>12}  {rel}')
        if f.lower().endswith('.md'):
            mds.append(p)
        if f.lower().endswith(('.mp4', '.mov', '.webm', '.mkv')):
            videos.append(p)
open(os.path.join(OUT, 'lista.txt'), 'w', encoding='utf-8').write(base + '\n' + '\n'.join(lst))
print(len(lst), 'arquivos;', len(mds), 'md;', len(videos), 'videos', flush=True)
z = zipfile.ZipFile(os.path.join(OUT, 'md.zip'), 'w', zipfile.ZIP_DEFLATED)
for p in mds:
    if os.path.getsize(p) < 3_000_000:
        z.write(p, os.path.relpath(p, base))
z.close()
print('PROGRESSO: 30', flush=True)


def ep_num(p):
    m = re.search(r'(?:ep|epis[oó]dio|episode)[\s_\-\.]*0*(\d+)', norm(p))
    return int(m.group(1)) if m else None


ep8 = [v for v in videos if ep_num(v) == 8]
print('EP8:', ep8, flush=True)
for i, v in enumerate(ep8[:3]):
    subprocess.run([FF, '-v', 'error', '-y', '-i', v, '-vf', "scale='min(720,iw)':-2", '-c:v', 'h264_nvenc', '-cq', '26',
                    '-c:a', 'aac', '-b:a', '128k', os.path.join(OUT, f'ep8_{i}.mp4')])
    if not os.path.exists(os.path.join(OUT, f'ep8_{i}.mp4')):
        subprocess.run([FF, '-v', 'error', '-y', '-i', v, '-vf', "scale='min(720,iw)':-2", '-c:v', 'libx264', '-crf', '26',
                        '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '128k', os.path.join(OUT, f'ep8_{i}.mp4')])
# arquivos de projeto/roteiro do episódio 8 (texto pequeno)
for p in glob.glob(os.path.join(base, '**', '*'), recursive=True):
    if os.path.isfile(p) and ep_num(p) == 8 and p.lower().endswith(('.md', '.txt', '.json', '.tsx', '.ts', '.py', '.srt')) and os.path.getsize(p) < 2_000_000:
        shutil.copy(p, os.path.join(OUT, 'ep8_' + os.path.basename(p)))
print('PROGRESSO: 70', flush=True)
# folha de miniaturas dos outros episódios (6 quadros cada)
for v in sorted(videos)[:30]:
    if v in ep8:
        continue
    nome = re.sub(r'[^A-Za-z0-9]+', '_', norm(os.path.basename(v)))[:40]
    subprocess.run([FF, '-v', 'error', '-y', '-i', v, '-vf', 'fps=1/2,scale=160:-2,tile=6x1', '-frames:v', '1',
                    os.path.join(OUT, f'mini_{nome}.jpg')])
print('PROGRESSO: 100', flush=True)
print('ok')
