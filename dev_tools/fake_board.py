#!/usr/bin/env python3
"""Stands in for the message board (ntfy.sh) and a STUN server, for testing how friends find each other (tests/nettest.gd --byword) with no internet.
   python3 dev_tools/fake_board.py [board port] [stun port]        then run the games with TCG_BOARD=http://127.0.0.1:<port> TCG_STUN=127.0.0.1:<port>"""
import json, socket, struct, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
notes = {}; lock = threading.Condition()
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_POST(self):
        t = self.path.strip("/"); body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        with lock: notes.setdefault(t, []).append({"id": "m%d" % time.time_ns(), "time": int(time.time()), "event": "message", "topic": t, "message": body}); lock.notify_all()
        out = b"{}"; self.send_response(200); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out); print("POST", t[:12], len(body), flush=True)
    def do_GET(self):
        t = self.path.split("?")[0].strip("/").split("/")[0]; since = self.path.split("since=")[-1] if "since=" in self.path else "0"
        self.send_response(200); self.send_header("Transfer-Encoding", "chunked"); self.end_headers(); n = 0
        def put(o): b = (json.dumps(o) + "\n").encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()
        put({"id": "x", "event": "open", "topic": t}); old = notes.get(t, []); ids = [m["id"] for m in old]
        n = ids.index(since) + 1 if since in ids else (0 if since.endswith("h") else next((i for i, m in enumerate(old) if m["time"] >= int(since or 0)), len(old)) if since.isdigit() else len(old))
        try:
            while True:
                with lock:
                    if len(notes.get(t, [])) <= n: lock.wait(10)
                    new = notes.get(t, [])[n:]; n += len(new)
                for m in new: put(m)
                if not new: put({"id": "k", "event": "keepalive"})
        except OSError: pass
def stun(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("127.0.0.1", port))
    while True:
        d, (a, p) = s.recvfrom(600)
        if len(d) < 20 or d[0] != 0: continue
        x = struct.pack("!HHBBH4s", 0x0020, 8, 0, 1, p ^ 0x2112, bytes(b ^ m for b, m in zip(socket.inet_aton(a), (0x21, 0x12, 0xA4, 0x42))))
        s.sendto(struct.pack("!HH", 0x0101, len(x)) + d[4:20] + x, (a, p))
if __name__ == "__main__":
    b, u = (int(sys.argv[1]) if len(sys.argv) > 1 else 8123), (int(sys.argv[2]) if len(sys.argv) > 2 else 3479)
    threading.Thread(target=stun, args=(u,), daemon=True).start(); ThreadingHTTPServer(("127.0.0.1", b), H).serve_forever()
