"""Serve this checkout on a free loopback port for one Chrome navigation test."""
import subprocess
from pathlib import Path
from threading import Thread
from werkzeug.serving import make_server
from app import app

if __name__ == '__main__':
    with make_server('127.0.0.1', 0, app) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            subprocess.run(['node', str(Path(__file__).with_name('navigation.cjs')),
                            str(server.server_port)], check=True)
        finally:
            server.shutdown()
            thread.join()
