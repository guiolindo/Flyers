"""Mapa de pele (corpo, rosto e dedos) de cada foto pronta, para o destaque do vestido nunca pintar a pele.
uso: pelemap.py <base> <saida> nomes...    modelos em ~/.cache/modelos: selfie_multiclass_256x256.tflite e hand_landmarker.task (mediapipe-models)"""
import os, sys, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as T
from mediapipe.tasks.python import vision as V
from suave import abre
M = os.path.expanduser('~/.cache/modelos/'); D = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), (15, 16), (13, 17), (17, 18), (18, 19), (19, 20), (0, 17)]
seg = V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=T.BaseOptions(model_asset_path=M + 'selfie_multiclass_256x256.tflite'), output_confidence_masks=True, output_category_mask=False))
mao = V.HandLandmarker.create_from_options(V.HandLandmarkerOptions(base_options=T.BaseOptions(model_asset_path=M + 'hand_landmarker.task'), num_hands=6, min_hand_detection_confidence=.35, min_hand_presence_confidence=.45))


def quadros(h, w):
    for f in (1., .62, .4):
        t = int(min(h, w) * f); nx, ny = (int(np.ceil((k - t) / (t * .6))) + 1 for k in (w, h))
        for y in np.linspace(0, h - t, ny).astype(int):
            for x in np.linspace(0, w - t, nx).astype(int): yield x, y, t


def mapa(v):
    h, w = v.shape[:2]; S = np.zeros((h, w), np.float32); N = S.copy(); R = np.zeros((h, w), np.float32); H = np.zeros((h, w), np.uint8)
    for x, y, t in quadros(h, w):
        q = np.ascontiguousarray(v[y:y + t, x:x + t]); I = mp.Image(image_format=mp.ImageFormat.SRGB, data=q); m = seg.segment(I).confidence_masks; j = cv2.resize(np.outer(*[np.hanning(66)[1:-1]] * 2).astype(np.float32) + .02, (t, t)) * (min(h, w) / t)
        S[y:y + t, x:x + t] += j * cv2.resize(m[2].numpy_view().squeeze(), (t, t)); R[y:y + t, x:x + t] += j * cv2.resize(m[3].numpy_view().squeeze(), (t, t)); N[y:y + t, x:x + t] += j
        for l in mao.detect(I).hand_landmarks:
            p = np.array([[a.x * t + x, a.y * t + y] for a in l]); o = np.zeros((h, w), np.uint8); palma = np.hypot(*(p[5] - p[17]))
            for a, b in D: cv2.line(o, p[a].astype(int).tolist(), p[b].astype(int).tolist(), 1, max(2, int(palma * .27)), cv2.LINE_AA)
            cv2.fillPoly(o, [p[[0, 1, 5, 9, 13, 17]].astype(int)], 1); H = np.maximum(H, o)
    return S / N, R / N, H


if __name__ == '__main__':
    e, s, *so = sys.argv[1:]; os.makedirs(s, exist_ok=True)
    for n in so:
        v = abre(f'{e}/{n}'); k = 1400 / max(v.shape[:2]); v = cv2.resize(v, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); a, b, c = mapa(v); cv2.imwrite(f'{s}/{n[:-4]}.png', np.dstack([a * 255, b * 255, c * 255.]).astype(np.uint8)); print(n, flush=True)
