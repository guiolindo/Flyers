"""parte calma (24 s, sem emenda) = quadros do navegador (letreiro e chama) + cena.py.   uso: calma.py <pasta das camadas> <mp4>   (antes: node camadas.js <pasta> calma)"""
import sys, subprocess, numpy as np, cv2, cena
P = sys.argv[1]; W, H, FPS, N = 1920, 1080, 60, 1440; f32 = np.float32; cv2.setNumThreads(1)
A = np.clip(cv2.imread(P + '/A.png').astype(f32).max(2) / 90, 0, 1); B = cena.borda(A); M = np.maximum(A, cena.logo())[..., None]; MB = np.maximum(cena.CEU, A[..., None])
def quadro(j): t = j / FPS; o = (cv2.imread(f'{P}/L{j:04d}.jpg')[..., ::-1].astype(f32) / 255) ** 2.2 * MB; o = o + cena.fundo(t) * (1 - M) + cena.frente(t, A, B); return cena.fecha(o)
def _b(j): return quadro(j).tobytes()
if __name__ == '__main__':
    from multiprocessing import Pool
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-g', '240', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for i, b in enumerate(p.imap(_b, range(N), chunksize=4)):
            ff.stdin.write(b)
            if i % 120 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait(); print('ok')
