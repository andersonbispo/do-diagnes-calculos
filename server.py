#!/usr/bin/env python3
"""
Local dev server that mimics DO Functions routing.

Usage:
    python3 server.py [port]          # default port 8765

Set in diagnes .env.dev:
    CALCULOS_HOST=http://host.docker.internal:8765/exame

Routes:
    POST /exame/ecocardiograma
    POST /exame/carotida
    POST /exame/eco_fetal
    POST /exame/eco_pediatrico
"""

import sys
import json
import importlib
import importlib.util
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PACKAGES_DIR = Path(__file__).parent / 'calculos/packages/exame'

FUNCTIONS = ('ecocardiograma', 'carotida', 'eco_fetal', 'eco_pediatrico')


def load_function(name):
    pkg_dir = str(PACKAGES_DIR / name)
    if pkg_dir not in sys.path:
        sys.path.insert(0, pkg_dir)
    # Force fresh load so edits are picked up on restart
    if 'calculos' in sys.modules:
        del sys.modules['calculos']
    if '__main__' in sys.modules:
        del sys.modules['__main__']
    spec = importlib.util.spec_from_file_location('__main__', PACKAGES_DIR / name / '__main__.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.main


class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        print(f'  {self.command} {self.path} → {args[1]}')

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    def do_POST(self):
        # Expect path like /exame/<function_name>
        parts = self.path.strip('/').split('/')
        if len(parts) < 2 or parts[0] != 'exame' or parts[1] not in FUNCTIONS:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not found')
            return

        func_name = parts[1]
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length)
        try:
            args = json.loads(body) if body else {}
        except json.JSONDecodeError:
            args = {}

        try:
            main = load_function(func_name)
            result = main(args)
            payload = result.get('body', {})
            status = result.get('statusCode', 200)
        except Exception as e:
            print(f'  ERROR in {func_name}: {e}')
            import traceback; traceback.print_exc()
            payload = {'error': str(e)}
            status = 500

        response = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(response))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(response)

    def _cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, authorizationtoken')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f'DO Functions local server running on http://localhost:{port}')
    print(f'Set in .env.dev:  CALCULOS_HOST=http://host.docker.internal:{port}/exame')
    print(f'Available routes:')
    for fn in FUNCTIONS:
        print(f'  POST /exame/{fn}')
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()
