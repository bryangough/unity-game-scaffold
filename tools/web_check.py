"""Drive headless Chrome over the DevTools protocol with the standard library only: load a page, wait in real time,
collect console messages and exceptions, take screenshots, and optionally click points.

    python cdp.py URL OUTDIR WIDTH HEIGHT WAIT_SECONDS [click x,y wait ...]
"""
import base64
import json
import os
import socket
import struct
import subprocess
import sys
import time
import urllib.request

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333


class WS:
    def __init__(self, url):
        assert url.startswith("ws://")
        rest = url[5:]
        hostport, path = rest.split("/", 1)
        host, port = hostport.split(":")
        self.s = socket.create_connection((host, int(port)))
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.s.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(4096)
        self.buf = buf.split(b"\r\n\r\n", 1)[1]
        self.id = 0

    def send(self, method, params=None):
        self.id += 1
        data = json.dumps({"id": self.id, "method": method, "params": params or {}}).encode()
        hdr = bytearray([0x81])
        n = len(data)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack(">H", n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack(">Q", n)
        mask = os.urandom(4)
        hdr += mask
        self.s.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
        return self.id

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.s.recv(1 << 16)
            if not chunk:
                raise EOFError
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv(self, timeout):
        self.s.settimeout(timeout)
        try:
            msg = b""
            while True:
                b0, b1 = self._read(2)
                n = b1 & 0x7F
                if n == 126: n = struct.unpack(">H", self._read(2))[0]
                elif n == 127: n = struct.unpack(">Q", self._read(8))[0]
                msg += self._read(n)
                if b0 & 0x80:
                    return json.loads(msg)
        except socket.timeout:
            return None


def main():
    url, out, w, h, wait = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
    steps = sys.argv[6:]
    os.makedirs(out, exist_ok=True)
    prof = os.path.join(out, "profile")
    proc = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}",
                             *([] if os.environ.get("GPU") else ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]), "--hide-scrollbars",
                             f"--window-size={w},{h}", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
                page = next(p for p in pages if p.get("type") == "page")
                break
            except Exception:
                time.sleep(0.2)
        ws = WS(page["webSocketDebuggerUrl"])
        ws.send("Runtime.enable"); ws.send("Log.enable"); ws.send("Page.enable")
        ws.send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": w < h})
        ws.send("Page.navigate", {"url": url})
        log = open(os.path.join(out, "console.txt"), "w", encoding="utf-8")

        def pump(seconds):
            end = time.time() + seconds
            while time.time() < end:
                m = ws.recv(max(0.05, end - time.time()))
                if not m: continue
                meth = m.get("method")
                if meth == "Runtime.consoleAPICalled":
                    args = " ".join(str(a.get("value", a.get("description", ""))) for a in m["params"]["args"])
                    log.write(f"[{m['params']['type']}] {args}\n"); log.flush()
                elif meth == "Runtime.exceptionThrown":
                    d = m["params"]["exceptionDetails"]
                    log.write(f"[EXCEPTION] {d.get('text')} {d.get('exception', {}).get('description', '')}\n"); log.flush()
                elif meth == "Log.entryAdded":
                    e = m["params"]["entry"]
                    log.write(f"[log {e['level']}] {e['text']}\n"); log.flush()

        def shot(name):
            i = ws.send("Page.captureScreenshot", {"format": "png"})
            while True:
                m = ws.recv(30)
                if m and m.get("id") == i:
                    open(os.path.join(out, name), "wb").write(base64.b64decode(m["result"]["data"]))
                    return

        def click(x, y):
            for t in ("mousePressed", "mouseReleased"):
                ws.send("Input.dispatchMouseEvent", {"type": t, "x": x, "y": y, "button": "left", "clickCount": 1})
                pump(0.15)

        pump(wait)
        shot("shot_0.png")
        k = 1
        i = 0
        while i < len(steps):
            if steps[i] == "click":
                x, y = map(float, steps[i + 1].split(","))
                click(x, y)
                pump(float(steps[i + 2]))
                shot(f"shot_{k}.png"); k += 1
                i += 3
            else:
                i += 1
        log.close()
    finally:
        proc.kill()


if __name__ == "__main__":
    main()
