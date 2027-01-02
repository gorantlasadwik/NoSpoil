"""NoSpoil embed viewer. Two separate loopback origins keep YouTube out of the subtitle document."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
from pathlib import Path
import zipfile
import sys

def serve():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if self.headers.get("Host") != self.server.host or self.path not in self.server.data:
                self.send_error(404)
                return
            mime, data = self.server.data[self.path]
            self.send_response(200)
            self.send_header("Content-Type",mime)
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy",self.server.policy)
            self.send_header("Referrer-Policy","strict-origin-when-cross-origin")
            self.send_header("Content-Length",str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    main, bridge = [ThreadingHTTPServer(("127.0.0.1",0),Handler) for _ in range(2)]
    with zipfile.ZipFile(sys.argv[0]) as package:
        for server in (main, bridge):
            server.host = "127.0.0.1:"+str(server.server_port)
            server.origin = "http://"+server.host
            server.data = {}
        for name in ("index.html","viewer.js","align.js","languages.js","engine.js","style.css","player.html","clock.js"):
            child = name in ("player.html","clock.js")
            server = bridge if child else main
            content = package.read(name)
            if name.endswith(".html"):
                content = content.replace(b"ORIGIN_PLACEHOLDER",(main if child else bridge).origin.encode())
            ext = name.split(".")[-1]
            mime = {"html":"text/html","js":"text/javascript","css":"text/css"}[ext]+"; charset=utf-8"
            server.data["/" if ext=="html" else "/"+name] = mime, content
    main.policy = ("default-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'; "
                   "style-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; frame-src "+bridge.origin)
    bridge.policy = ("default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors "+main.origin+
                     "; script-src 'self' https://www.youtube.com https://s.ytimg.com; "
                     "style-src 'unsafe-inline'; frame-src https://www.youtube.com; connect-src https://www.youtube.com")
    threading.Thread(target=bridge.serve_forever,daemon=True).start()
    print(main.origin+"/",flush=True)
    try:
        main.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        bridge.shutdown()
        bridge.server_close()
        main.server_close()


def build():
    import hashlib
    assets=Path("web/embed")
    bundle=Path("build/NoSpoil-embed-local.pyz")
    with zipfile.ZipFile("build/NoSpoil-companion-local.zip") as base, zipfile.ZipFile(bundle,"w") as out:
        def add(name,data):
            out.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
        add("__main__.py",Path(__file__).read_bytes())
        add("align.js",Path("web/companion/align.js").read_bytes())
        for name in ("index.html","viewer.js","style.css","player.html","clock.js"):
            add(name,(assets/name).read_bytes())
        for name in ("languages.js","engine.js","LICENSE","NOTICE.md"):
            add(name,base.read(name))
    print(bundle.name,hashlib.sha256(bundle.read_bytes()).hexdigest())


if __name__=="__main__":
    if sys.argv[0].endswith(".pyz"):
        serve()
    else:
        build()
