"""parte calma (24 s, sem emenda).   uso: calma.py <mp4>"""
import sys, subprocess, numpy as np, cv2, cena
W, H, FPS, N = 1920, 1080, 60, 1440; f32 = np.float32; cv2.setNumThreads(1); A = cena.ALF; B = cena.borda(A); M = np.maximum(A, cena.logo())[..., None]; AA = A[..., None]
def quadro(j): t = j / FPS; o = cena.LOGO + cena.fundo(t) * (1 - M); o = o * (1 - AA) + cena.letras(t) * AA; o = cena.estrela(o, t, 1., A); return cena.fecha(o + cena.frente(t, A, B))
def _b(j): return quadro(j).tobytes()
if __name__ == '__main__':
    from multiprocessing import Pool
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-g', '240', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for i, b in enumerate(p.imap(_b, range(N), chunksize=4)):
            ff.stdin.write(b)
            if i % 120 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait(); print('ok')
