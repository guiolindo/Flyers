"""render em pedacos (retoma de onde parou).   uso: render.py minutos <pasta> <minuto inicial 10..1> <final>  |  render.py final <pasta>"""
import sys, os, subprocess; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
from multiprocessing import Pool
def codifica(sai, fps): return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(fps), '-i', '-', '-vf', 'fps=60,scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-g', '120', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-f', 'mp4', sai], stdin=subprocess.PIPE)
def faz(sai, fn, tempos, fps):
    if os.path.exists(sai): return
    ff = codifica(sai + '.tmp', fps)
    with Pool(4) as p:
        for b in p.imap(fn, tempos, chunksize=5): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); os.rename(sai + '.tmp', sai); print('feito', os.path.basename(sai), flush=True)
if ARG[0] == 'minutos':
    import minutos
    def q(r): return minutos.tela(r).tobytes()
else:
    import virada
    def q(r): return virada.tela(r).tobytes()
if __name__ == '__main__':
    P = ARG[1]; os.makedirs(P, exist_ok=True)
    if ARG[0] == 'minutos':
        for m in range(int(ARG[2]), int(ARG[3]) - 1, -1):
            for h in (0, 30): ini = m * 60 - h; n = 900 if ini > 30 else 600; faz(f'{P}/m{10 - m:02d}_{h:02d}.mp4', q, [ini - (i + .5) / 30 for i in range(n)], 30)
    else:
        faz(f'{P}/z1_dez.mp4', q, [10 - (i + .5) / 60 for i in range(600)], 60); faz(f'{P}/z2_virada.mp4', q, [-(i + .5) / 60 for i in range(600)], 60)
