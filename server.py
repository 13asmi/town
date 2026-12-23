"""Backend for Our Little Town. Run: python server.py  then open http://localhost:8000
Saves town_data.json and a 'photos' folder. Back up both to keep your memories safe."""
import json, os, re, secrets, socket, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
SAVE = os.path.abspath(os.environ.get("TOWN_SAVE", os.path.join(HERE, "town_data.json")))
PHOTOS = os.path.join(os.path.dirname(SAVE), "photos")
NAME = re.compile(r"^p_[0-9a-f]{16}\.jpg$")
LOCK = threading.Lock()
LISTS = "ramen movies cats snacks letters songs photos books trips news memories log archive".split()
PAIRS = {"pos", "bravery", "owned", "hat", "notes", "apt", "house", "zz", "seen", "tour", "qd"}


def read():
    if not os.path.exists(SAVE):
        return {}
    with open(SAVE, encoding="utf-8") as f:
        d = json.load(f)  # a damaged file raises an error, so it is never overwritten with a blank town
    for k in LISTS:
        for i, x in enumerate(d.get(k, [])):
            if isinstance(x, str):
                x = d[k][i] = {"t": x, "d": ""}
            x.setdefault("id", f"old-{k}-{i}")
    return d


def merge(b, n, c, k=""):
    """Apply what changed between b (last seen) and n (this player) on top of c (saved)."""
    if n == b: return c
    if c == b: return n
    if isinstance(n, dict) and isinstance(c, dict):
        b = b or {}
        return {x: merge(b.get(x), n[x], c[x], k or x) if x in n and x in c else n.get(x, c.get(x)) for x in {**c, **n}}
    if isinstance(n, list) and isinstance(c, list):
        b = b or []
        if k in PAIRS and len(b) == len(n) == len(c) == 2:
            return [merge(b[i], n[i], c[i], k + "*") for i in range(2)]
        if k in LISTS:
            B, N, C = ({x["id"]: x for x in l} for l in (b, n, c))
            out = [merge(B.get(i), N[i], x) if i in N else x for i, x in C.items() if i in N or i not in B]
            return out + [x for i, x in N.items() if i not in C and i not in B]
        gone, added = list(b), []
        for x in n:
            if x in gone: gone.remove(x)
            else: added.append(x)
        out = list(c)
        for x in gone:
            if x in out: out.remove(x)
        return out + added
    if k in ("friend", "coins", "bravery*") and None not in (b, n, c):
        return c + n - b
    return n


class H(BaseHTTPRequestHandler):
    def _send(s, body, ct="application/json; charset=utf-8", code=200):
        s.send_response(code); s.send_header("Content-Type", ct)
        s.send_header("Content-Length", str(len(body))); s.end_headers(); s.wfile.write(body)

    def do_GET(s):
        p = s.path.split("?")[0]
        if p.startswith("/photos/"):
            n = os.path.basename(p); f = os.path.join(PHOTOS, n)
            if NAME.match(n) and os.path.isfile(f):
                return s._send(open(f, "rb").read(), "image/jpeg")
            return s._send(b"not found", "text/plain", 404)
        s._send(open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")

    def do_POST(s):
        n = int(s.headers.get("Content-Length", 0))
        if n > 30 * 1024 * 1024: return s._send(b"{}", code=413)
        data = s.rfile.read(n)
        if s.path == "/api/photo":
            if data[:2] != b"\xff\xd8": return s._send(b"{}", code=400)
            os.makedirs(PHOTOS, exist_ok=True)
            name = "p_" + secrets.token_hex(8) + ".jpg"
            with open(os.path.join(PHOTOS, name), "wb") as f: f.write(data)
            return s._send(json.dumps({"file": name}).encode())
        if s.path != "/api/sync": return s._send(b"{}", code=404)
        req = json.loads(data)
        with LOCK:
            cur = read()
            base, new = req["base"], req["state"]
            out = {k: merge(base.get(k), new[k], cur[k], k) if k in cur and k in new else new.get(k, cur.get(k)) for k in {**cur, **new}}
            with open(SAVE + ".tmp", "w", encoding="utf-8") as f: json.dump(out, f, indent=1, ensure_ascii=False)
            os.replace(SAVE + ".tmp", SAVE)
        s._send(json.dumps(out, ensure_ascii=False).encode())

    def log_message(s, *a):
        pass


if __name__ == "__main__":
    try:
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.connect(("8.8.8.8", 80)); ip = u.getsockname()[0]; u.close()
    except Exception:
        ip = "localhost"
    print("Town running!")
    print("  Asmi (this computer):      http://localhost:8000/?me=1")
    print("  Sanchita, same Wi-Fi:      http://%s:8000/?me=0" % ip)
    ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()