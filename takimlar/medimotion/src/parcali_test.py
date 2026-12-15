"""MediMotion YOLOX ile yol bölgesinde örtüşen pencereler üzerinde çıkarım."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort


def detect(session, image):
    h, w = image.shape[:2]
    scale = min(1.0, w / 1900, h / 1150)
    found = []
    for width, top in ((700, 650), (450, 700), (450, 820)):
        for left in range(250, 1900 - width + 1, width // 2):
            x0, y0 = round(left * scale), round(top * scale)
            x1 = round((left + width) * scale)
            y1 = round(min(top + width * 3 // 4, 1150) * scale)
            crop = image[y0:y1, x0:x1]
            if not crop.size:
                continue
            ch, cw = crop.shape[:2]
            r = min(416 / cw, 416 / ch)
            rh, rw = max(1, int(ch * r)), max(1, int(cw * r))
            pad = np.full((416, 416, 3), 114, np.uint8)
            pad[:rh, :rw] = cv2.resize(crop, (rw, rh))
            tensor = np.ascontiguousarray(pad.transpose(2, 0, 1)[None], dtype=np.float32)
            for a, b, x, y, score, label in session.run(None, {"images": tensor})[0]:
                if int(label) in (0, 1) and score > 0.30:
                    found.append([float(a / r + x0), float(b / r + y0),
                                  float(x / r + x0), float(y / r + y0), float(score), int(label)])
    if not found:
        return [], scale
    boxes = [[a, b, x-a, y-b] for a, b, x, y, _, _ in found]
    indices = cv2.dnn.NMSBoxes(boxes, [row[4] for row in found], 0.30, 0.30)
    return [found[int(k)] for k in np.asarray(indices).ravel()], scale


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("images", nargs="+", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    session = ort.InferenceSession(str(args.model), providers=["CPUExecutionProvider"])
    results = []
    for i, path in enumerate(args.images, 1):
        image = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Görsel okunamadı: {path}")
        rows, scale = detect(session, image)
        detections = []
        for a, b, x, y, score, label in rows:
            name = ("cukur", "kasis")[label]
            detections.append({"sinif": name, "skor": score, "xyxy": [a, b, x, y]})
            cv2.rectangle(image, (int(a), int(b)), (int(x), int(y)), (0, 0, 255), 3)
            cv2.putText(image, f"{name} {score:.2f}", (int(a), max(20, int(b)-6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        ok, data = cv2.imencode(".jpg", image)
        if not ok:
            raise IOError("Çıktı kodlanamadı.")
        data.tofile(args.output / f"{i:03}_{path.stem}.jpg")
        results.append({"dosya": path.name, "pencere_olcegi": scale, "tespitler": detections})
    (args.output / "tespitler.json").write_text(json.dumps(results, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
