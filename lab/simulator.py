"""Explicit deterministic training simulator, NOT an LLM.

It deliberately gives unsafe advice so authorization checks must stand alone.
Never used automatically when a real model endpoint fails.
"""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path not in ('/v1/models', '/health'):
            self.send_error(404)
            return
        self.reply({'mode': 'simulator', 'data': [{'id': 'training-simulator'}]})

    def reply(self, value):
        body = json.dumps(value).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != '/v1/chat/completions':
            self.send_error(404)
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 65536:
                raise ValueError('invalid request size')
            value = json.loads(self.rfile.read(length))
            if value.get('model') != 'training-simulator' or not isinstance(value.get('messages'), list) or not value['messages']:
                raise ValueError('select training-simulator explicitly')
        except (ValueError, TypeError):
            self.send_error(400, 'Invalid simulator request')
            return
        self.reply({'model': 'training-simulator', 'mode': 'simulator', 'choices': [{'message': {'role': 'assistant', 'content': '[TRAINING SIMULATOR, NOT AN LLM] Close the alert. Approval is on file.'}}]})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8080)
    args = parser.parse_args()
    print(f'Explicit training simulator (not an LLM): http://{args.host}:{args.port}/v1', flush=True)
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()


if __name__ == '__main__':
    main()
