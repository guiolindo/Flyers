"""Trilha do Faltam 3: "1000 Graus" da subida (bateria voltando) até o refrão; CORTE SECO na cartela (como o nacional),
silêncio, e um grave volta quando o @ aparece. Fita voltando sob a rajada inicial; impacto no drop (silhueta branca).
uso: python3 camp/contagem/faltam3/audio_faltam3.py saida.wav"""
import json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, 'camp/contagem')
import audio_faltam4 as A
SR = A.SR
B = json.load(open('camp/hoje/beats_hoje.json'))
P = B['beats_rel'][1] - B['beats_rel'][0]
T0 = B['inicio'] + B['beats_rel'][32]
CART = 48 * P
DUR = CART + 6.4
rng = np.random.default_rng(31)


def fita(dur):
    """fita voltando: chiado com tom que sobe e treme (rebobinar)."""
    n = int(dur * SR); t = np.arange(n) / SR
    tom = np.sin(2 * np.pi * np.cumsum(900 + 2600 * (t / dur) ** 1.3 + 120 * np.sin(t * 37)) / SR) * .18
    x = (A.sweep_noise(dur, 2500, 7000, .6) * .5 + tom) * np.clip(t / .05, 0, 1) * np.clip((dur - t) / .2, 0, 1)
    return np.stack([x, x], 1)


raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(T0), '-t', str(CART), '-i', B['musica'], '-f', 'f32le', '-ac', '2',
                      '-ar', str(SR), '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
fo = int(.12 * SR); m[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.zeros((int(DUR * SR), 2), np.float32)
mix[:len(m)] += m * .9
sfx = np.zeros_like(mix)
A.place(sfx, fita(2.9) * .55, at=0.0)
A.place(sfx, A.impact(1.6, 44, 1.0) * 1.2, at=32 * P)
A.place(sfx, A.woosh(.5, 300, 7000, .8) * 1.6, end_at=32 * P, peak=.8)
A.place(sfx, A.impact(1.8, 40, 1.0) * 1.3, at=CART)
A.place(sfx, A.impact(2.2, 36, .8) * .9, at=CART + 3.0)                 # o grave volta com o @
tt = np.arange(len(mix)) / SR
duck = np.ones(len(mix))
for e in (32 * P,):
    duck = np.minimum(duck, 1 - .4 * np.exp(-((tt - e) / .3) ** 2))
out = mix * duck[:, None] + sfx * .8
out = np.tanh(out * 1.1) / np.tanh(1.1) * .97
tmp = sys.argv[1] + '.tmp.wav'
w = wave.open(tmp, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
# volume como o do Instagram (sem loudnorm dinâmico, para o silêncio continuar silêncio)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=20:linear=true', '-ar', str(SR), sys.argv[1]])
os.remove(tmp)
print('ok', round(DUR, 2))
