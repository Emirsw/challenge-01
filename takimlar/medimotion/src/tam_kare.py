"""Letterbox ve kareye ölçeklenmiş görünümü özgün koordinatlarda birleştir."""
import cv2
import numpy as np

from yolox_algilayici import on_isleme


def infer_full_frame(model, image, input_name='images', mode='dual', score_threshold=.05):
    if mode not in ('letterbox', 'stretch', 'dual'):
        raise ValueError(f'Bilinmeyen görünüm: {mode}')
    if image is None or image.ndim != 3 or image.shape[2] != 3 or not image.size:
        raise ValueError('Üç kanallı, boş olmayan BGR görüntü gerekli.')
    h, w = image.shape[:2]
    views = ['letterbox', 'stretch'] if mode == 'dual' and h != w else [
        'stretch' if mode == 'stretch' else 'letterbox']
    found = []
    for view in views:
        if view == 'letterbox':
            tensor, _ = on_isleme(image, giris_tipi='tensor(float)')
            sx = sy = 416 / max(h, w)
        else:
            resized = cv2.resize(image, (416, 416), interpolation=cv2.INTER_LINEAR)
            tensor = np.ascontiguousarray(resized.transpose(2, 0, 1)[None], dtype=np.float32)
            sx, sy = 416 / w, 416 / h
        rows = np.asarray(model.run(None, {input_name: tensor})[0]).reshape(-1, 6)
        for a, b, x, y, score, label in rows:
            if not np.isfinite([a, b, x, y, score, label]).all():
                continue
            if int(label) not in (0, 1, 2) or score < score_threshold:
                continue
            a, x = np.clip([a / sx, x / sx], 0, w)
            b, y = np.clip([b / sy, y / sy], 0, h)
            if x > a and y > b:
                found.append([float(a), float(b), float(x), float(y), float(score), int(label)])
    keep = []
    for label in (0, 1, 2):
        rows = [r for r in found if r[5] == label]
        if not rows:
            continue
        indices = cv2.dnn.NMSBoxes([[a, b, x-a, y-b] for a, b, x, y, _, _ in rows],
                                   [r[4] for r in rows], 0.0, .65)
        keep.extend(rows[int(i)] for i in np.asarray(indices).ravel())
    return sorted(keep, key=lambda r: r[4], reverse=True)
