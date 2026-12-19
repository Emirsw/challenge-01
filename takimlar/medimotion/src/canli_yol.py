from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from threading import RLock
from urllib.parse import urlsplit
from collections import deque
import argparse
import json
import os
import time
import cv2
import numpy as np
import onnxruntime as ort
from parcali_test import detect
from tam_kare import infer_full_frame
from tespit_isiharitasi import paint_detection_heat

ROOT = Path(__file__).resolve().parent
MODEL = ROOT.parent / 'model' / 'yolox'
gate = Lock()
state_lock = RLock()
state = {"running": False, "frame": 0, "fps": 0.0, "detections": [], "events": [], "g": 1.0,
         "processing_fps": 0.0, "processing_ms": 0.0, "source_fps": 0.0,
         "status": "Hazır", "cpu": 0.0, "memory": 0.0, "tidl_ms": 0.0, "subgraphs": 1,
         "nodes": 251, "detection_count": 0, "comfort": 100}
_cpu_prev = None


class ProcessingRate:
    """Processing throughput over the last ten frames, excluding stream pacing."""
    def __init__(self, window=10):
        self.samples = deque(maxlen=window)

    def add(self, seconds):
        if not np.isfinite(seconds) or seconds <= 0:
            raise ValueError('Pozitif, sonlu işlem süresi gerekli.')
        self.samples.append(seconds)
        return {'processing_fps': len(self.samples) / sum(self.samples),
                'processing_ms': seconds * 1000}

def system_metrics():
    global _cpu_prev
    try:
        values = [int(v) for v in Path('/proc/stat').read_text().splitlines()[0].split()[1:]]
        idle = values[3] + (values[4] if len(values) > 4 else 0)
        total = sum(values)
        cpu = 0.0
        if _cpu_prev:
            dt, di = total - _cpu_prev[0], idle - _cpu_prev[1]
            cpu = 100.0 * (dt - di) / dt if dt else 0.0
        _cpu_prev = (total, idle)
        mem = {k: int(v.split()[0]) for k, v in (line.split(':', 1) for line in Path('/proc/meminfo').read_text().splitlines() if ':' in line)}
        used = mem['MemTotal'] - mem.get('MemAvailable', mem.get('MemFree', 0))
        return round(cpu, 1), round(100.0 * used / mem['MemTotal'], 1)
    except (OSError, ValueError, KeyError, ZeroDivisionError):
        return 0.0, 0.0

def detect_full_frame(session, image):
    boxes = [row for row in infer_full_frame(session, image, score_threshold=.30)
             if row[5] in (0, 1)]
    return boxes, 1.0

HTML = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MediMotion | Edge AI</title>
<style>
:root{color-scheme:dark;--bg:#09151d;--panel:#10212c;--line:#263b47;--muted:#91a6b2;--cyan:#43d8c6;--amber:#ffc66b}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -20%,#183744,#09151d 65%);color:#eef6f7;font:15px/1.45 system-ui,Segoe UI,sans-serif}.wrap{max-width:1380px;margin:auto;padding:24px}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}.brand{display:flex;align-items:center;gap:12px}.logo{width:42px;height:42px;border-radius:13px;background:#153841;border:1px solid #2e6769;display:grid;place-items:center;color:var(--cyan);font-weight:800;font-size:21px}h1{font-size:21px;margin:0}.sub,.muted{color:var(--muted);font-size:12px}.status,.tag{border:1px solid var(--line);border-radius:999px;padding:6px 10px;font-size:11px;color:var(--cyan)}.grid{display:grid;grid-template-columns:minmax(0,1.8fr) minmax(270px,.8fr);gap:15px}.card{background:linear-gradient(145deg,#122530,#0d1b24);border:1px solid var(--line);border-radius:15px;overflow:hidden}.head{padding:13px 16px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:13px}.video{aspect-ratio:16/9;background:#050a0e;display:grid;place-items:center;color:#758994}.video img{width:100%;height:100%;object-fit:contain}button{background:var(--cyan);border:0;border-radius:8px;padding:9px 15px;font-weight:750;cursor:pointer}.controls{padding:12px 15px;display:flex;align-items:center;gap:9px}.side{display:grid;gap:15px;align-content:start}.metric{padding:15px}.num{font-size:30px;font-weight:750}.note{margin:0 14px 14px;padding:9px;background:#302719;border:1px solid #5b482b;border-radius:8px;color:#ffdda2;font-size:11px}.wave{width:100%;height:95px}.lower{display:grid;grid-template-columns:1fr 1fr;gap:15px;margin-top:15px}.list{padding:7px 15px;max-height:225px;overflow:auto}.row{display:flex;justify-content:space-between;gap:12px;padding:9px 1px;border-bottom:1px solid #20333d;font-size:13px}.pill{color:var(--cyan);font-size:11px}.event{color:#c1d7ff}.foot{margin:14px 2px;color:#8ea2ad;font-size:11px}@media(max-width:800px){.wrap{padding:12px}.grid,.lower{grid-template-columns:1fr}}
</style><style>.perf{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px}.perf div{background:#0a171f;border:1px solid #20333d;border-radius:8px;padding:8px}.perf small{display:block;color:var(--muted);font-size:10px}.perf b{display:block;margin-top:3px;font-size:15px}</style></head><body><main class="wrap"><header class="top"><div class="brand"><div class="logo">M</div><div><h1>MediMotion <span style="color:var(--cyan)">/ Edge AI</span></h1><div class="sub">Yol kusuru tespiti · Gemstone O1 · AM67A TIDL</div></div></div><div id="status" class="status">Hazır</div></header>
<section class="grid"><article class="card"><div class="head"><span>YOL GÖRÜNTÜSÜ</span><span class="tag">Kartta TIDL</span></div><div class="video"><img id="video" alt="Kartta işlenen yol videosu" hidden><span id="placeholder">Video akışını başlatın</span></div><div class="controls"><select id="videoChoice" aria-label="Test videosu seçin"></select><select id="mode" aria-label="Çıkarım modu"><option value="full">Tam kare · daha hızlı</option><option value="window">Pencere taraması · daha çok alan</option></select><button onclick="play()">▶ Başlat / tekrar oynat</button><span class="muted">Kayıtlı yol videosu · model kartta çalışır</span></div></article>
<aside class="side"><article class="card"><div class="head"><span>SARSINTI GÖSTERGESİ</span><span class="tag" style="color:var(--amber)">SENTETİK IMU</span></div><div class="metric"><div class="muted">İvme normu</div><div class="num"><span id="g">1.00</span><span class="muted"> g</span></div><canvas id="wave" class="wave"></canvas></div></article><article class="card"><div class="head">AKIŞ ÖZETİ</div><div class="metric"><div class="muted">İşlenen kare</div><div class="num" id="frame">—</div><div class="muted">Yaklaşık hız: <b id="fps">—</b> FPS</div><div class="muted" style="margin-top:8px">Son füzyon kararı</div><div id="decision" style="color:var(--cyan)">Bekleniyor</div><div style="margin:12px 0;padding:10px;border-radius:10px;background:#0a171f"><div class="muted">Güzergâh konfor puanı</div><div class="num"><span id="comfort">100</span><span class="muted"> / 100</span></div><div class="muted">Demo senaryosu göstergesi</div></div><div class="perf"><div><small>Tespit / son kare</small><b id="detCount">0</b></div><div><small>TIDL alt grafik</small><b id="subgraphs">1</b></div><div><small>Aktarılan düğüm</small><b>251 / 251</b></div><div><small>CPU</small><b><span id="cpu">—</span>%</b></div><div><small>Bellek</small><b><span id="memory">—</span>%</b></div><div><small>TIDL</small><b><span id="tidl">—</span> ms</b></div></div></div></article></aside></section>
<section class="lower"><article class="card"><div class="head">GÖRÜNTÜ TESPİTLERİ <span class="tag">Çukur · Kasis</span></div><div id="detections" class="list"><div class="muted">Henüz tespit yok.</div></div></article><article class="card"><div class="head">SENSÖR FÜZYONU <span class="tag">Görüntü + IMU</span></div><div id="events" class="list"><div class="muted">Zaman eşleşmesi bekleniyor.</div></div></article></section><footer class="foot">Girdi: kayıtlı yol videosu. Çıkarım: O1/TIDL üzerinde canlı. IMU: sentetik demo senaryosu; füzyon olayları bu senaryoya aittir.</footer></main>
<script>const $=x=>document.getElementById(x),c=$('wave'),ctx=c.getContext('2d'),hist=Array(70).fill(1);function draw(){let w=c.clientWidth,h=c.clientHeight,d=devicePixelRatio||1;c.width=w*d;c.height=h*d;ctx.scale(d,d);ctx.strokeStyle='#ffc66b';ctx.lineWidth=2;ctx.beginPath();hist.forEach((v,i)=>{let x=i*w/(hist.length-1),y=h-(v-.7)/1.1*h;i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.stroke()}function rows(id,a,empty){$(id).innerHTML=a.length?a.slice(-8).reverse().map(x=>'<div class="row"><span class="muted">'+x.time+'</span><span>'+x.text+'</span><span class="pill">'+x.badge+'</span></div>').join():'<div class="muted">'+empty+'</div>'}async function poll(){try{let s=await(await fetch('/durum',{cache:'no-store'})).json();$('status').textContent=s.status;$('frame').textContent=s.frame||'—';$('fps').textContent=s.fps?s.fps.toFixed(1):'—';$('g').textContent=s.g.toFixed(2);$('cpu').textContent=s.cpu.toFixed(1);$('memory').textContent=s.memory.toFixed(1);$('tidl').textContent=s.tidl_ms.toFixed(1);$('subgraphs').textContent=s.subgraphs;$('detCount').textContent=s.detection_count;hist.push(s.g);hist.shift();draw();$('decision').textContent=s.events.length?s.events[s.events.length-1].text:'Bekleniyor';rows('detections',s.detections,'Henüz tespit yok.');rows('events',s.events,'Zaman eşleşmesi bekleniyor.')}catch(e){}}async function loadVideos(){let vs=await(await fetch('/videolar')).json(),s=$('videoChoice');s.innerHTML=vs.map(v=>'<option value="'+encodeURIComponent(v.path)+'">'+v.name+'</option>').join('')}function play(){let im=$('video');im.hidden=false;$('placeholder').hidden=true;im.src='/akis?video='+$('videoChoice').value+'&mode='+$('mode').value+'&t='+Date.now()}window.addEventListener('resize',draw);draw();poll();loadVideos();setInterval(poll,500)</script></body></html>"""

# Place the playback controls below the dashboard so they stay out of the recording frame.
def _replace_html_once(source, old, new):
    if source.count(old) != 1:
        raise RuntimeError(f'Beklenen tek HTML eşleşmesi bulunamadı: {old[:80]!r}')
    return source.replace(old, new, 1)

_controls = '''<div class="controls"><select id="videoChoice" aria-label="Test videosu seçin"></select><select id="mode" aria-label="Çıkarım modu"><option value="full">Tam kare · daha hızlı</option><option value="window">Pencere taraması · daha çok alan</option></select><button onclick="play()">▶ Başlat / tekrar oynat</button><span class="muted">Kayıtlı yol videosu · model kartta çalışır</span></div>'''
HTML = _replace_html_once(HTML, _controls, '')
HTML = _replace_html_once(HTML, '<footer class="foot">', '<section class="card controls-panel"><div class="head">VİDEO VE ÇALIŞTIRMA AYARLARI</div>' + _controls + '</section><footer class="foot">')
HTML = _replace_html_once(HTML, '<div class="muted">Yaklaşık hız: <b id="fps">—</b> FPS</div>', '<div class="muted">İşlem FPS: <b id="processingFps">—</b></div><div class="muted">Kaynak: <b id="sourceFps">—</b> FPS</div>')
HTML = _replace_html_once(HTML, "$('fps').textContent=s.fps?s.fps.toFixed(1):'—';", "$('processingFps').textContent=s.running&&s.processing_fps?s.processing_fps.toFixed(1):'—';$('sourceFps').textContent=s.source_fps?s.source_fps.toFixed(1):'—';")
HTML = _replace_html_once(HTML, '<div class="muted">Demo senaryosu göstergesi</div>', '')
HTML = _replace_html_once(HTML, '<footer class="foot">', '<footer class="foot">Renkli kaplama tespit kutusu ve skoruna göre çizilir. ')
HTML = _replace_html_once(HTML, "$('frame').textContent=s.frame||'—';", "$('frame').textContent=s.frame||'—';$('comfort').textContent=s.comfort;")
HTML = _replace_html_once(HTML, 'Yol kusuru tespiti · Gemstone O1 · AM67A TIDL', 'Yol kusuru tespiti · T3 Gemstone O1 · AM67A TIDL')
HTML = _replace_html_once(HTML, '.controls{padding:12px 15px;display:flex;align-items:center;gap:9px}', '.controls{padding:12px 15px;display:flex;align-items:center;gap:9px;flex-wrap:wrap}.controls-panel{margin-top:15px}')
HTML = _replace_html_once(HTML, 'Video akışını başlatın', 'Video akışı hazırlanıyor')
HTML = _replace_html_once(HTML, "async function loadVideos(){let vs=await(await fetch('/videolar')).json(),s=$('videoChoice');s.innerHTML=vs.map(v=>'<option value=\"'+encodeURIComponent(v.path)+'\">'+v.name+'</option>').join('')}", "async function loadVideos(){let vs=await(await fetch('/videolar')).json(),s=$('videoChoice');s.innerHTML=vs.map(v=>'<option value=\"'+encodeURIComponent(v.path)+'\">'+v.name+'</option>').join('');if(vs.length)play();else $('placeholder').textContent='Video bulunamadı'}")
class Model:
    def __init__(self):
        self.session = ort.InferenceSession(str(MODEL/'medimotion_yolox_nano_lite.onnx'),
            providers=['TIDLExecutionProvider','CPUExecutionProvider'],
            provider_options=[{'artifacts_folder':str(MODEL/'artifacts')},{}])
        self.session.disable_fallback()
        if 'TIDLExecutionProvider' not in self.session.get_providers():
            raise RuntimeError('TIDL etkin değil')
        self.name = self.session.get_inputs()[0].name
        self.last_tidl_ms = 0.0
        self.frame_tidl_ms = 0.0
        self.subgraphs = 0

    def run(self, _, feed):
        y = self.session.run(None, {self.name:feed['images']})[0]
        stats = self.session.get_TI_benchmark_data()
        starts = [key for key in stats
                  if key.startswith('ts:subgraph_') and key.endswith('_proc_start')]
        ns = sum(max(0, stats.get(key[:-5] + 'end', 0) - stats[key]) for key in starts)
        if ns <= 0:
            raise RuntimeError('TIDL alt grafik süresi doğrulanamadı')
        self.last_tidl_ms = ns / 1e6
        self.frame_tidl_ms += self.last_tidl_ms
        self.subgraphs = len(starts)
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
        if route == '/durum':
            with state_lock:
                data = json.dumps(state, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if route == '/videolar':
            files = sorted((p for p in args.video_dir.iterdir() if p.is_file() and p.suffix.lower() in {'.mp4', '.mkv', '.avi', '.mov'}),
                           key=lambda p: (p != args.video, p.name))
            data = json.dumps([{'name': p.name, 'path': p.name} for p in files], ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(data)
            return
        if route != '/akis':
            self.send_error(404)
            return
        if not gate.acquire(blocking=False):
            self.send_error(409,'Bir oynatma zaten etkin')
            return
        requested = Path(__import__('urllib.parse', fromlist=['parse_qs']).parse_qs(urlsplit(self.path).query).get('video', [''])[0]).name
        video_path = args.video_dir / requested
        if video_path.parent != args.video_dir or not video_path.is_file():
            self.send_error(400, 'Geçersiz video seçimi')
            return
        cap = cv2.VideoCapture(str(video_path))
        try:
            if not cap.isOpened():
                self.send_error(500,'Video acilamadi')
                return
            self.send_response(200)
            self.send_header('Content-Type','multipart/x-mixed-replace; boundary=kare')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            i = 0
            frame_count = max(0, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
            source_fps = cap.get(cv2.CAP_PROP_FPS)
            source_fps = source_fps if np.isfinite(source_fps) and source_fps > 0 else 0.0
            fps = min(source_fps or 25.0, 30.0)
            processing_rate = ProcessingRate()
            start_run = time.monotonic()
            detections, events = [], []
            last_shock = -10.0
            shock_count = 0
            with state_lock:
                state.update(running=True, frame=0, fps=0.0, processing_fps=0.0,
                             processing_ms=0.0, source_fps=source_fps,
                             detections=[], events=[], status='TIDL çalışıyor')
            while True:
                start = time.monotonic()
                ok, im = cap.read()
                if not ok:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ok, im = cap.read()
                    if not ok: break
                    detections.clear()
                    events.clear()
                    last_shock = -10.0
                    shock_count = 0
                mode = __import__('urllib.parse', fromlist=['parse_qs']).parse_qs(urlsplit(self.path).query).get('mode', ['full'])[0]
                model.frame_tidl_ms = 0.0
                processing_start = time.perf_counter()
                boxes,_ = detect(model, im) if mode == 'window' else detect_full_frame(model, im)
                processing = processing_rate.add(time.perf_counter() - processing_start)
                elapsed_video = (i % max(frame_count, 1)) / (source_fps or fps)
                shock = any(abs(elapsed_video - t) <= .45 for t in (2.8, 6.2, 10.4, 14.0))
                peak = 1.48 + .12 * np.sin(i * .31) if shock else 1.0 + .025 * np.sin(i * .19)
                labels = []
                for x,y,x2,y2,score,c in boxes:
                    label = f'{("cukur","kasis")[c]} {score:.2f}'
                    labels.append(label)
                    detections.append({'time': f'{elapsed_video:05.1f}s', 'text': f'{label.split()[0].title()} tespit edildi', 'badge': f'%{score*100:.0f}'})
                    paint_detection_heat(im, (x, y, x2, y2), score)
                    cv2.rectangle(im,(int(x),int(y)),(int(x2),int(y2)),(0,215,255),3)
                    cv2.putText(im,label,(int(x),max(24,int(y)-5)),0,.75,(0,215,255),2)
                if shock and elapsed_video - last_shock > .8:
                    last_shock = elapsed_video
                    shock_count += 1
                    if labels:
                        event_text = f'{labels[0].split()[0].title()} + IMU sarsıntısı'
                        badge = 'Görüntü + IMU'
                    else:
                        event_text, badge = f'IMU darbesi · {peak:.2f} g', 'IMU'
                    events.append({'time': f'{elapsed_video:05.1f}s', 'text': event_text, 'badge': badge})
                status = f'Kare {i+1:02d} | {elapsed_video:.1f} sn | IMU {peak:.2f} g'
                cpu_pct, memory_pct = system_metrics()
                tidl_ms = model.frame_tidl_ms
                subgraph_count = model.subgraphs
                with state_lock:
                    state.update(frame=i+1, fps=(i+1)/max(time.monotonic()-start_run, .001), g=float(peak),
                                 detections=detections[-20:], events=events[-20:], status='TIDL çalışıyor',
                                 cpu=cpu_pct, memory=memory_pct, tidl_ms=tidl_ms,
                                 subgraphs=subgraph_count or 1, detection_count=len(boxes),
                                 comfort=max(0, 100 - 10 * shock_count), **processing)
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
            with state_lock:
                state.update(running=False, status='Tamamlandı')
        except (BrokenPipeError,ConnectionResetError):
            print('İzleyici bağlantısı kapandı.',flush=True)
        finally:
            cap.release()
            with state_lock:
                if state['running']:
                    state['status'] = 'İzleyici bağlantısı kapalı'
                state.update(running=False, fps=0.0, processing_fps=0.0)
            gate.release()

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--video', type=Path, required=True)
    parser.add_argument('--video-dir', type=Path)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8765)
    args=parser.parse_args()
    args.video_dir = (args.video_dir or args.video.parent).resolve()
    args.video = args.video.resolve()
    if not args.video.is_file():
        parser.error(f'Video bulunamadı: {args.video}')
    model=Model()
    with ThreadingHTTPServer((args.host,args.port),Handler) as server:
        print(f'Hazır: http://{args.host}:{args.port} — varsayılan video otomatik başlar ve döngüde oynar.',flush=True)
        server.serve_forever()
