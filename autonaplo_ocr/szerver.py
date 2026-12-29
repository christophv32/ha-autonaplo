"""Helyi szövegfelismerő. POST /olvas (JPEG vagy PNG) -> {"sorok": [...]}.

A modell külön folyamatban fut, és 5 perc tétlenség után kilép, így nem foglalja a memóriát.
"""
import json
import multiprocessing as mp
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", 8099))
MAX = 12 * 1024 * 1024
TETLEN = 300


def sorokba(dobozok, szovegek):
    """A felismert darabokat vízszintes sorokba rendezi, dőlt blokknál is."""
    import numpy as np

    d = [(np.asarray(q, float), t) for q, t in zip(dobozok, szovegek)]
    if not d:
        return []
    szogek = [np.arctan2(q[1][1] - q[0][1], q[1][0] - q[0][0]) for q, _ in d if q[1][0] - q[0][0] > 40]
    a = -float(np.median(szogek)) if szogek else 0.0
    f = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    b = []
    for q, t in d:
        p = q @ f.T
        b.append((p[:, 1].mean(), p[:, 0].min(), np.ptp(p[:, 1]), t))
    ki = []
    for y, x, h, t in sorted(b, key=lambda z: z[0]):
        if ki and abs(y - ki[-1][0]) < h * 0.45:
            ki[-1][1].append((x, t))
        else:
            ki.append((y, [(x, t)]))
    return [" ".join(t for _, t in sorted(s)) for _, s in ki]


def kozelit(kep, dobozok):
    """Kivágja és kiegyenesíti a szöveges részt: távoli vagy ferde fotóhoz."""
    import numpy as np
    from PIL import Image

    q = np.asarray(dobozok, float)
    betu = float(np.median(np.linalg.norm(q[:, 3] - q[:, 0], axis=1)))
    szogek = [np.arctan2(b[1][1] - b[0][1], b[1][0] - b[0][0]) for b in q if b[1][0] - b[0][0] > 40]
    fok = float(np.degrees(np.median(szogek))) if szogek else 0.0
    p = q.reshape(-1, 2)
    (x0, y0), (x1, y1) = p.min(0) - 25, p.max(0) + 25
    k = kep.crop((int(max(0, x0)), int(max(0, y0)), int(min(kep.width, x1)), int(min(kep.height, y1))))
    k = k.rotate(fok, expand=True, resample=Image.BICUBIC, fillcolor=(120, 120, 120))
    m = min(2200 / max(k.size), 32 / max(betu, 6))
    return k.resize((max(1, int(k.width * m)), max(1, int(k.height * m))), Image.LANCZOS)


def munkas(cso):
    """Egyetlen folyamatban él a modell."""
    import io

    import numpy as np
    from PIL import Image, ImageOps
    from rapidocr import RapidOCR

    Image.MAX_IMAGE_PIXELS = 60_000_000
    os.nice(10)
    ocr = RapidOCR(params={"EngineConfig.onnxruntime.intra_op_num_threads": 2, "Global.log_level": "error"})
    while cso.poll(TETLEN):
        adat = cso.recv_bytes()
        kozel, adat = adat[:1] == b"1", adat[1:]
        try:
            kep = ImageOps.exif_transpose(Image.open(io.BytesIO(adat))).convert("RGB")
            kep.thumbnail((1600, 1600))
            r = ocr(np.asarray(kep)[:, :, ::-1])
            if kozel and r.txts:
                r = ocr(np.asarray(kozelit(kep, r.boxes))[:, :, ::-1])
            cso.send({"sorok": [] if r.txts is None else sorokba(r.boxes, r.txts)})
        except Exception as h:  # noqa: BLE001
            cso.send({"hiba": f"Nem olvasható kép ({type(h).__name__})."})


class Motor:
    """Indítja és szükség esetén újraindítja a munkást."""

    def __init__(self):
        self.zar, self.f, self.cso = threading.Lock(), None, None

    def olvas(self, adat):
        with self.zar:
            for _ in range(2):
                if self.f is None or not self.f.is_alive():
                    self.cso, masik = mp.Pipe()
                    self.f = mp.get_context("spawn").Process(target=munkas, args=(masik,), daemon=True)
                    self.f.start()
                    masik.close()
                try:
                    self.cso.send_bytes(adat)
                    if self.cso.poll(90):
                        return self.cso.recv()
                    self.f.kill()
                    return {"hiba": "Túl sokáig tartott a felismerés."}
                except (EOFError, BrokenPipeError, ConnectionError, OSError):
                    self.f.join(1)
                    self.f = None
            return {"hiba": "A felismerő leállt."}


MOTOR = Motor()


class Keres(BaseHTTPRequestHandler):
    def _valasz(self, kod, adat):
        b = json.dumps(adat, ensure_ascii=False).encode()
        self.send_response(kod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self._valasz(200 if self.path == "/" else 404, {"nev": "autonaplo_ocr", "verzio": "0.2.0"})

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
        except ValueError:
            n = 0
        if self.path not in ("/olvas", "/olvas?kozel=1") or not 0 < n <= MAX:
            self._valasz(400, {"hiba": "Hibás kérés."})
            return
        t = time.time()
        r = MOTOR.olvas((b"1" if "?" in self.path else b"0") + self.rfile.read(n))
        print(f"olvasás: {time.time() - t:.1f} s, {len(r.get('sorok', []))} sor", flush=True)  # a blokk tartalma nem kerül naplóba
        self._valasz(422 if "hiba" in r else 200, r)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"Blokkolvasó fut a {PORT} porton", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Keres).serve_forever()
