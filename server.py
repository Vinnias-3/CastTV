import http.server, socketserver, socket, random, threading, time, subprocess, sys, signal
import numpy as np, cv2, mss
from flask import Flask, Response, request
from zeroconf import Zeroconf, ServiceInfo
from Xlib import display

PORT = 8080
app = Flask(__name__)
d = display.Display()
root = d.screen().root
active_devices = {}

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except: IP = '127.0.0.1'
    finally: s.close()
    return IP

PIN = str(random.randint(1000, 9999))
IP_ADDR = get_local_ip()

HTML_PAGE = "<!DOCTYPE html><html><head><title>CastTV</title><style>body { background: #000; margin: 0; overflow: hidden; } img { width: 100vw; height: 100vh; object-fit: contain; }</style></head><body><img src='/video_feed'></body></html>"

def keep_awake():
    while True:
        subprocess.run(["xset", "s", "reset"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(30)

def generate_frames():
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        target_w = 1280
        target_h = int((monitor["height"] / monitor["width"]) * target_w)
        scale_x = target_w / monitor["width"]
        scale_y = target_h / monitor["height"]

        while True:
            start_time = time.time()
            frame = cv2.resize(np.array(sct.grab(monitor)), (target_w, target_h))
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
            
            # Real Arrow Cursor
            try:
                pointer = root.query_pointer()
                mx = max(0, min(int(pointer.root_x * scale_x), target_w - 1))
                my = max(0, min(int(pointer.root_y * scale_y), target_h - 1))
                
                # Draw arrow shape (Black outline for visibility, White inside)
                pts = np.array([[mx, my], [mx, my+15], [mx+10, my+10], [mx+5, my+11]], np.int32)
                cv2.fillPoly(frame, [pts], (255, 255, 255))
                cv2.polylines(frame, [pts], True, (0, 0, 0), 1)
            except: pass
            
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 60])
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            
            time.sleep(max(0, 0.033 - (time.time() - start_time)))

@app.route('/')
def index(): return HTML_PAGE

@app.route('/video_feed')
def video_feed(): 
    ip = request.remote_addr
    if ip not in active_devices:
        ua = request.user_agent.string
        dev = "Android TV/Phone" if "Android" in ua else "Linux PC" if "Linux" in ua else "Windows PC" if "Windows" in ua else "Smart TV"
        active_devices[ip] = dev
        print(f"NEW_DEVICE|{ip}|{dev}", flush=True)
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

zc, info = None, None
def signal_handler(sig, frame):
    if zc and info: zc.unregister_service(info); zc.close()
    sys.exit(0)

if __name__ == '__main__':
    print(f"🎬 CastTV starting... IP: {IP_ADDR} | PIN: {PIN}", flush=True)
    threading.Thread(target=keep_awake, daemon=True).start()
    
    zc = Zeroconf()
    info = ServiceInfo("_cast._tcp.local.", f"CastTV-{PIN}._cast._tcp.local.", addresses=[socket.inet_aton(IP_ADDR)], port=PORT, properties={'pin': PIN})
    zc.register_service(info)
    
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        import logging; logging.getLogger('werkzeug').setLevel(logging.CRITICAL)
        app.run(host='0.0.0.0', port=PORT, threaded=True, use_reloader=False)
    except KeyboardInterrupt: pass
