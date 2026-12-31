"""depois da virada: a tela do Feliz Ano Novo se mexendo de leve, 24 s em laco (emenda por fusao).   uso: descanso.py <mp4>"""
import sys, subprocess; SAI = sys.argv[1]; sys.argv = sys.argv[:1]
import cv2, virada
def q(i):
    a = 10 + (i + .5) / 30; f = virada.tela(-a)
    if i >= 660: u = (i - 660 + .5) / 60; f = cv2.addWeighted(f, 1 - u, virada.tela(-(a - 24)), u, 0)
    return f.tobytes()
if __name__ == '__main__':
    from multiprocessing import Pool
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-', '-vf', 'fps=60,scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-g', '120', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', SAI], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(q, range(720), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('DESCANSOOK')
