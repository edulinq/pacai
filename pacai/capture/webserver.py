import argparse
import http.server
import os
import sys

import pacai.core.log

DEFAULT_UI_DIR = os.getcwd()

class Handler(http.server.SimpleHTTPRequestHandler):
    """ A request handler that serves static files from 'ui_dir'. """

    uidir: str = DEFAULT_UI_DIR

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory = Handler.uidir, **kwargs)

def main() -> int:
    """ Serve a capture tournament web UI and its results over HTTP. """

    parser = argparse.ArgumentParser(description = "Start a simple HTTP server that serves a web UI for viewing capture tournament results.")
    parser = pacai.core.log.set_cli_args(parser)

    parser.add_argument('--ui-dir', dest = 'uidir',
            action = 'store', type = str, default = DEFAULT_UI_DIR,
            help = 'The directory containing the web UI files to serve (default: %(default)s).')

    parser.add_argument('--port', dest = 'port',
            action = 'store', type = int, default = 8000,
            help = 'The port to listen on (default: %(default)s).')

    args = parser.parse_args()
    args = pacai.core.log.init_from_args(parser, args)

    Handler.uidir = args.uidir
    port = args.port

    with http.server.HTTPServer(("", port), Handler) as httpd:
        httpd.serve_forever()

    return 0

if __name__ == '__main__':
    sys.exit(main())
