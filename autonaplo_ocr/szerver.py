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
MODOK = {"/olvas": b"0", "/olvas?kozel=1": b"1", "/olvas?km=1": b"k"}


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


def szavaz(lat):
    """Többször elolvasott szám: legalább kétszer látta, és nincs nála hosszabb változat. Különben inkább semmi."""
    db = {u: lat.count(u) for u in lat}
    t = max(db, key=lambda u: (db[u], len(u)))
    hosszu = [u for u in db if len(u) > len(t) and t in u]
    if hosszu:
        t = max(hosszu, key=lambda u: db[u])
    return t if db[t] >= 2 and (hosszu or not any(u != t and db[u] >= db[t] for u in db)) else "?"


def km_sorok(ocr, kep):
    """Km-óra: irányfordítás nélkül (a hétszegmenses szám fejjel lefelé is számnak látszik), dobozonként."""
    import re

    import numpy as np
    from PIL import Image, ImageOps

    def olvas(k):
        r = ocr(np.asarray(k)[:, :, ::-1], use_cls=False)
        return list(zip(r.boxes, r.txts)) if r.txts else []

    ki = []
    for b, t in olvas(kep):
        szam = re.sub(r"\D", "", t)
        if re.fullmatch(r"[\dOo .]{4,9}", t) and 4 <= len(szam) <= 7 and not re.search(r"[.,]\d$", t):
            # Többször, más kivágással is elolvassa: a sor végi keskeny 1-es lemaradhat, a halvány szám elcsúszhat.
            (x0, y0), (x1, y1) = np.min(b, 0), np.max(b, 0)
            w, h = x1 - x0, max(y1 - y0, 6)
            lat = [szam]
            for bal, jobb, mag in ((0.05, 0.2, 32), (0.05, 0.2, 48), (0.12, 0.3, 32), (0.12, 0.3, 48)):
                c = kep.crop((int(max(0, x0 - bal * w)), int(max(0, y0 - 0.6 * h)), int(min(kep.width, x1 + jobb * w)), int(min(kep.height, y1 + 0.35 * h))))
                c = c.resize((max(1, int(c.width * mag / h)), max(1, int(c.height * mag / h))), Image.LANCZOS)
                c = ImageOps.autocontrast(c.convert("L"), cutoff=2).convert("RGB")
                alap = Image.new("RGB", (c.width + 80, c.height + 80), (90, 90, 90))
                alap.paste(c, (40, 40))
                uj = [re.sub(r"\D", "", u) for _, u in olvas(alap) if re.fullmatch(r"[\dOo .]{4,9}", u) and not re.search(r"[.,]\d$", u)]
                lat += [u for u in uj if 4 <= len(u) <= 7][:1]
            t = szavaz(lat)
        ki.append(t)
    return ki


def allo(ocr, kep, r):
    """Oldalra fordított fotó: a szövegdobozok magasabbak, mint szélesek. Ilyenkor a jobbik irányt választja."""
    import numpy as np

    q = np.asarray(r.boxes, float)
    if np.median(np.ptp(q[:, :, 1], axis=1) / np.maximum(np.ptp(q[:, :, 0], axis=1), 1)) < 1.5:
        return kep, r
    jo = []
    for fok in (90, 270):
        k = kep.rotate(fok, expand=True)
        e = ocr(np.asarray(k)[:, :, ::-1], use_cls=False)
        if e.txts:
            jo.append((float(np.sum([s * len(t) for s, t in zip(e.scores, e.txts)])), fok, k, e))
    return max(jo, key=lambda z: z[0])[2:] if jo else (kep, r)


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
        mod, adat = adat[:1], adat[1:]
        try:
            kep = ImageOps.exif_transpose(Image.open(io.BytesIO(adat))).convert("RGB")
            kep.thumbnail((1600, 1600))
            if mod == b"k":
                cso.send({"sorok": km_sorok(ocr, kep)})
                continue
            r = ocr(np.asarray(kep)[:, :, ::-1])
            if r.txts:
                kep, r = allo(ocr, kep, r)
            if mod == b"1" and r.txts:
                # fejjel lefelé fotózva a sorrend is fordított: mindkét állást megnézi
                k = kozelit(kep, r.boxes)
                ketto = [ocr(np.asarray(x)[:, :, ::-1], use_cls=False) for x in (k, k.rotate(180))]
                r = max(ketto, key=lambda e: sum(p * len(t) for p, t in zip(e.scores, e.txts)) if e.txts else 0)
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
        self._valasz(200 if self.path == "/" else 404, {"nev": "autonaplo_ocr", "verzio": "0.3.0"})

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
        except ValueError:
            n = 0
        if self.path not in MODOK or not 0 < n <= MAX:
            self._valasz(400, {"hiba": "Hibás kérés."})
            return
        t = time.time()
        r = MOTOR.olvas(MODOK[self.path] + self.rfile.read(n))
        print(f"olvasás: {time.time() - t:.1f} s, {len(r.get('sorok', []))} sor", flush=True)  # a blokk tartalma nem kerül naplóba
        self._valasz(422 if "hiba" in r else 200, r)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"Blokkolvasó fut a {PORT} porton", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Keres).serve_forever()
