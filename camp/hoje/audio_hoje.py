# Trilha do "É HOJE": "1000 Graus" de 4:31,98 (ponte) até o fim das paradas da banda, com desenho de som:
# respiro antes do drop (música abaixa), IGNIÇÃO no drop (impacto + rugido de fogo + estalos de brasa),
# woosh no chicote para o drone, whips entre seções, impactos nas paradas da cartela.
# uso: python3 camp/hoje/audio_hoje.py saida.wav
import json
import subprocess
import sys
import wave
import numpy as np
sys.path.insert(0, 'camp/contagem')
import audio_faltam4 as A          # reaproveita sweep_noise / woosh / impact / riser / place (mesmo SR)

SR = A.SR
B = json.load(open('camp/hoje/beats_hoje.json'))
BT = B['beats_rel']
DUR = BT[142] + 2.9
rng = np.random.default_rng(12)


def music():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(B['inicio'] - .05), '-t', str(DUR + .05), '-i', B['musica'],
                          '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()[int(.05 * SR):]
    n = len(m)
    env = np.ones(n)
    fi, fo = int(.6 * SR), int(1.0 * SR)
    env[:fi] = np.linspace(0, 1, fi) ** 2
    env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
    return m * env[:, None]


def fire(dur=2.4):
    """rugido de ignição: ruído grave filtrado com ataque rápido + estalos de brasa."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    roar = A.sweep_noise(dur, 900, 160, 1.4) * np.exp(-t * 1.6) * (1 - np.exp(-t * 60))
    cr = np.zeros(n)
    for _ in range(90):
        i = int(rng.uniform(0, n * .85))
        L = int(SR * rng.uniform(.002, .008))
        cr[i:i + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(.2, 1) * np.exp(-i / SR * 1.2)
    x = roar * .9 + cr * .5
    pan = rng.uniform(-.3, .3)
    return np.stack([x * (1 - pan), x * (1 + pan)], 1)


if __name__ == '__main__':
    out = sys.argv[1]
    mus = music()
    sfx = np.zeros_like(mus)
    tt = np.arange(len(mus)) / SR
    duck = np.ones(len(mus))
    # respiro: a música cai nos 2 tempos antes do drop
    g0, g1 = BT[62], BT[64]
    gap = np.clip((tt - g0) / .12, 0, 1) * np.clip((g1 - tt) / .02, 0, 1)
    duck = np.minimum(duck, 1 - .78 * gap)
    A.place(sfx, A.riser(BT[62] - BT[56]) * 1.1, at=BT[56])
    # DROP
    A.place(sfx, A.impact(1.8, 42, 1.0) * 1.35, at=BT[64])
    A.place(sfx, fire(2.6) * 1.1, at=BT[64] + .01)
    events = [BT[64]]
    # chicote vertical para o drone + pouso da logo
    A.place(sfx, A.woosh(.7, 200, 7000, .8) * 3.6, end_at=BT[72], peak=.8); events.append(BT[72])
    A.place(sfx, A.impact(1.2, 50, .8) * .8, at=BT[76])
    # whips entre seções do refrão
    for s0 in (BT[96], BT[112]):
        A.place(sfx, A.woosh(.6, 300, 8000, .7) * 4.4, end_at=s0, peak=.7); events.append(s0)
    # cartela
    A.place(sfx, A.woosh(.9, 150, 6000, .85) * 2.6, end_at=BT[124], peak=.85)
    A.place(sfx, A.impact(1.4, 46, 1.0) * 1.0, at=BT[124]); events.append(BT[124])
    A.place(sfx, A.impact(1.0, 55, .7) * .7, at=BT[134])
    A.place(sfx, A.impact(2.2, 40, 1.0) * 1.3, at=BT[142]); events.append(BT[142])
    A.place(sfx, fire(2.4) * .7, at=BT[142] + .01)
    for e in events:
        duck = np.minimum(duck, 1 - .45 * np.exp(-((tt - e) / .35) ** 2))
    mix = mus * duck[:, None] * .85 + sfx * .85
    mix = np.tanh(mix * 1.1) / np.tanh(1.1) * .97
    tmp = out + '.tmp.wav'
    wv = wave.open(tmp, 'wb')
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); wv.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out])
    import os; os.remove(tmp)
    print('ok', out)
