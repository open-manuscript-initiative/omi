"""One disposable, loopback-only WsgiDAV object for synthetic recovery tests."""
from io import BytesIO
from socketserver import ThreadingMixIn
import sys
import tempfile
from wsgiref.simple_server import make_server, WSGIRequestHandler, WSGIServer

from wsgidav.wsgidav_app import WsgiDAVApp


class Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class Quiet(WSGIRequestHandler):
    def log_message(self, *args):
        pass


def app(env, start):
    path = env["PATH_INFO"]
    if path == "/" and env["REQUEST_METHOD"] == "GET":
        start("200 OK", [("Content-Type", "text/html"), ("Cache-Control", "no-store")])
        return [b'<!doctype html><meta charset="utf-8"><title>SPEC-360</title>']
    size = int(env.get("CONTENT_LENGTH") or "0")
    if (path == "/project.json" and env["REQUEST_METHOD"] in ("GET", "PUT")
            and 0 <= size <= 2 * 1024 * 1024):
        # WsgiDAV reads to EOF. Bound the raw wsgiref socket to this request.
        data = env["wsgi.input"].read(size)
        if len(data) != size:
            start("400 Bad Request", [])
            return [b""]
        env["wsgi.input"] = BytesIO(data)
        return dav(env, start)
    start("404 Not Found", [("Content-Type", "text/plain")])
    return [b"Not found"]


with tempfile.TemporaryDirectory(dir=sys.argv[1]) as folder:
    dav = WsgiDAVApp({
        "provider_mapping": {"/": folder},
        "simple_dc": {"user_mapping": {"*": True}},
        "dir_browser": {"enable": False},
        "verbose": 0,
    })
    with make_server("127.0.0.1", 0, app, server_class=Server, handler_class=Quiet) as server:
        print(server.server_port, flush=True)
        server.serve_forever()
