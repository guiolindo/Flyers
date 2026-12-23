"""Mede cada candidata em resolução cheia: rostos, foco no rosto e olhos fechados. Retoma de onde parou.
uso: medir.py <pasta_originais> <saida.jsonl> [parte total]
"""
import os, sys, json
import cv2, numpy as np
from PIL import Image, ImageOps
import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
M = os.path.expanduser('~/.cache/modelos/')
cv2.setNumThreads(1)
pasta, saida = sys.argv[1:3]
parte, total = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
saida += f'.{parte}'
det = cv2.FaceDetectorYN.create(M + 'yunet.onnx', '', (320, 320), .7, .3, 5000)
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=mpp.BaseOptions(model_asset_path=M + 'face_landmarker.task'), output_face_blendshapes=True, num_faces=1,
    min_face_detection_confidence=.3))


def foco(g):
    """nitidez relativa medida em tamanho fixo (260 px): o ruído de ISO alto some na redução e não conta como detalhe"""
    g = cv2.resize(g, (260, max(8, int(260 * g.shape[0] / g.shape[1]))), interpolation=cv2.INTER_AREA).astype(np.float32)
    a, b, c = (cv2.GaussianBlur(g, (0, 0), s) for s in (.6, 1.6, 6))
    return float(np.std(a - b) / (np.std(b - c) + 1.5))


feitos = {json.loads(l)['nome'] for l in open(saida)} if os.path.exists(saida) else set()
with open(saida, 'a') as out:
    for k, n in enumerate(sorted(os.listdir(pasta))):
        if k % total != parte or n in feitos:
            continue
        try:
            im = ImageOps.exif_transpose(Image.open(f'{pasta}/{n}')).convert('RGB')
        except Exception:
            continue                                                       # ainda baixando
        a = np.asarray(im); H, W = a.shape[:2]; e = 1600 / max(H, W)
        p = cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
        det.setInputSize((p.shape[1], p.shape[0]))
        _, fs = det.detect(cv2.cvtColor(p, cv2.COLOR_RGB2BGR))
        g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); R = []
        for f in (fs if fs is not None else []):
            x, y, w, h = (f[:4] / e).astype(int); x, y = max(x, 0), max(y, 0)
            m = int(.4 * max(w, h)); c = a[max(0, y - m):y + h + m, max(0, x - m):x + w + m]
            c = cv2.resize(c, (384, int(384 * c.shape[0] / c.shape[1])), interpolation=cv2.INTER_AREA)
            r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(c)))
            bl = None
            if r.face_blendshapes:
                d = {b.category_name: b.score for b in r.face_blendshapes[0]}
                bl = [round(float(d[q]), 2) for q in ('eyeBlinkLeft', 'eyeBlinkRight', 'mouthSmileLeft')]
            R.append(dict(cx=[int(x), int(y), int(w), int(h)], foco=round(foco(g[y:y + h, x:x + w]), 3), olhos=bl))
        s = g[H // 5:4 * H // 5, W // 5:4 * W // 5]
        out.write(json.dumps(dict(nome=n, W=W, H=H, foco=round(foco(s), 3), rostos=R)) + '\n'); out.flush()
