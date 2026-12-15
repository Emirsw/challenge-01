from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import urlsplit
import argparse
import time
import cv2
import numpy as np
import onnxruntime as ort
from parcali_test import detect

ROOT = Path(__file__).resolve().parent
MODEL = ROOT.parent / 'model' / 'yolox'
gate = Lock()
HTML = """<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MediMotion | Kart testi</title><style>body{margin:20px auto;max-width:1280px;background:#10272c;color:#fff;font:20px system-ui}button{font:inherit;padding:.45em 1em;cursor:pointer}img{display:block;width:100%;margin-top:12px}h1{font-size:27px}</style>
<h1>MediMotion · Gemstone O1</h1><p>Kayıtlı yol videosu · Kartta canlı TIDL çıkarımı · Sentetik IMU</p>
<button onclick="play()">Başlat / tekrar oynat</button><img id="video" alt="">
<script>function play(){document.getElementById('video').src='/akis?t='+Date.now()}</script></html>"""

class Model:
    def __init__(self):
        self.session = ort.InferenceSession(str(MODEL/'medimotion_yolox_nano_lite.onnx'),
            providers=['TIDLExecutionProvider','CPUExecutionProvider'],
            provider_options=[{'artifacts_folder':str(MODEL/'artifacts')},{}])
        self.session.disable_fallback()
        if 'TIDLExecutionProvider' not in self.session.get_providers():
            raise RuntimeError('TIDL etkin değil')
        self.name = self.session.get_inputs()[0].name

    def run(self, _, feed):
        y = self.session.run(None, {self.name:feed['images']})[0]
        stats = self.session.get_TI_benchmark_data()
        ns = sum(stats[k[:-5]+'end']-v for k,v in stats.items()
                 if k.startswith('ts:subgraph_') and k.endswith('_proc_start'))
        if ns <= 0:
            raise RuntimeError('TIDL alt grafik süresi doğrulanamadı')
        return [np.asarray(y).reshape(-1,6)]

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlsplit(self.path).path
        if route == '/':
            data = HTML.encode()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if route != '/akis':
            self.send_error(404)
            return
        if not gate.acquire(blocking=False):
            self.send_error(409,'Bir oynatma zaten etkin')
            return
        cap = cv2.VideoCapture(str(args.video))
        try:
            if not cap.isOpened():
                self.send_error(500,'Video acilamadi')
                return
            self.send_response(200)
            self.send_header('Content-Type','multipart/x-mixed-replace; boundary=kare')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            i = 0
            fps = cap.get(cv2.CAP_PROP_FPS)
            while True:
                ok, im = cap.read()
                if not ok: break
                start = time.monotonic()
                boxes,_ = detect(model,im)
                peak = 1.55 if i in (9,24) else 1.00
                labels = []
                for x,y,x2,y2,score,c in boxes:
                    label = f'{("cukur","kasis")[c]} {score:.2f}'
                    labels.append(label)
                    cv2.rectangle(im,(int(x),int(y)),(int(x2),int(y2)),(0,215,255),3)
                    cv2.putText(im,label,(int(x),max(24,int(y)-5)),0,.75,(0,215,255),2)
                status = f'Kare {i+1:02d}  |  {i/fps:.1f} sn  |  Sentetik IMU {peak:.2f} g  |  Aday {len(labels)}'
                print(status, ' | ', ', '.join(labels) or 'tespit yok',flush=True)
                cv2.rectangle(im,(0,0),(im.shape[1],55),(28,37,32),-1)
                cv2.putText(im,status,(18,37),0,.85,(255,255,255),2)
                ok, jpg = cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,85])
                if not ok: raise RuntimeError('JPEG hatası')
                self.wfile.write(b'--kare\r\nContent-Type: image/jpeg\r\nContent-Length: '+str(jpg.size).encode()+b'\r\n\r\n'+jpg.tobytes()+b'\r\n')
                self.wfile.flush()
                i += 1
                time.sleep(max(0,1/fps-(time.monotonic()-start)))
            self.wfile.write(b'--kare--\r\n')
            print(f'Tamamlandı: {i} kare.',flush=True)
        except (BrokenPipeError,ConnectionResetError):
            print('İzleyici bağlantısı kapandı.',flush=True)
        finally:
            cap.release()
            gate.release()

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--video', type=Path, required=True)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8765)
    args=parser.parse_args()
    if not args.video.is_file():
        parser.error(f'Video bulunamadı: {args.video}')
    model=Model()
    with ThreadingHTTPServer((args.host,args.port),Handler) as server:
        print(f'Hazır: http://{args.host}:{args.port} — tarayıcıda Başlat düğmesine bas.',flush=True)
        server.serve_forever()
