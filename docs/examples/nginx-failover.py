#!/usr/bin/env python3
"""Exercise round-robin and failover using a temporary loopback NGINX instance."""
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

nginx = str(Path(sys.argv[1]).resolve())
with tempfile.TemporaryDirectory() as work:
    root = Path(work)
    for site, body in (("primary", "backend-a"), ("secondary", "backend-b")):
        (root / site).mkdir()
        (root / site / "index.html").write_text(body)
    (root / "nginx.conf").write_text("""
worker_processes 1;
daemon off;
master_process off;
pid nginx.pid;
error_log stderr crit;
events {}
http {
    access_log off;
    client_body_temp_path body;
    proxy_temp_path proxy;
    fastcgi_temp_path fastcgi;
    uwsgi_temp_path uwsgi;
    scgi_temp_path scgi;
    upstream lab {
        server 127.0.0.1:18081 max_fails=1 fail_timeout=10s;
        server 127.0.0.1:18082 max_fails=1 fail_timeout=10s;
    }
    server {
        listen 127.0.0.1:18080;
        location / {
            proxy_next_upstream error timeout;
            proxy_pass http://lab;
        }
    }
}
""")
    procs = []
    try:
        for port, site in ((18081, "primary"), (18082, "secondary")):
            procs.append(subprocess.Popen(
                [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1",
                 "--directory", str(root / site)], stderr=subprocess.DEVNULL))
        for port in (18081, 18082):
            for _ in range(40):
                try:
                    with urlopen(f"http://127.0.0.1:{port}", timeout=1) as response:
                        response.read()
                    break
                except OSError:
                    time.sleep(.2)
            else:
                raise RuntimeError(f"Backend {port} did not start")
        procs.append(subprocess.Popen([nginx, "-p", work + "/", "-c", "nginx.conf"]))
        for retry in range(25):
            try:
                with urlopen("http://127.0.0.1:18080", timeout=1) as response:
                    response.read()
                break
            except OSError:
                time.sleep(.2)
        def batch():
            return [urlopen("http://127.0.0.1:18080", timeout=2).read().decode() for _ in range(4)]
        before = batch()
        assert set(before) == {"backend-a", "backend-b"}, before
        procs[0].terminate()
        procs[0].wait(timeout=5)
        after = batch()
        assert set(after) == {"backend-b"}, after
        print(f"NGINX round robin {before}; failover {after}")
    finally:
        for process in reversed(procs):
            if process.poll() is None:
                process.terminate()
            process.wait(timeout=5)
