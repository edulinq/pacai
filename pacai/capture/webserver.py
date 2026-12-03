import argparse
import http.server
import os
import sys

import pacai.core.log

DEFAULT_UI_DIR = os.getcwd()

class Handler(http.server.SimpleHTTPRequestHandler):
    """ A request handler that serves static files from 'ui_dir'. """

    ui_dir: str = DEFAULT_UI_DIR

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory = Handler.ui_dir, **kwargs)

def run(args: argparse.Namespace) -> int:
    """ Serve a capture tournament web UI and its results over HTTP. """

    Handler.ui_dir = args.ui_dir

    with http.server.HTTPServer(("", args.port), Handler) as httpd:

        served_dir = os.path.abspath(Handler.ui_dir)
        url = f"http://127.0.0.1:{args.port}"

        print()
        print(f"Serving files from:  {served_dir}")
        print(f"Open in your browser: {url}")
        print()
        print("Press Ctrl+C to stop the server.")
        print()

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")

    return 0

def set_cli_args(parser: argparse.ArgumentParser) -> None:
    """
    Set specific CLI arguments.
    This is a sibling to init_from_args(), as the arguments set here can be interpreted there.
    """

    parser.add_argument('--ui-dir', dest = 'ui_dir',
            action = 'store', type = str, default = DEFAULT_UI_DIR,
            help = 'The directory containing the web UI files to serve (default: %(default)s).')

    parser.add_argument('--port', dest = 'port',
            action = 'store', type = int, default = 8000,
            help = 'The port to listen on (default: %(default)s).')

def _parse_args(parser: argparse.ArgumentParser) -> argparse.Namespace:
    """ Parse the args from the parser returned by _get_parser(). """

    args = parser.parse_args()

    # Parse logging arguments.
    args = pacai.core.log.init_from_args(parser, args)

    return args

def _get_parser() -> argparse.ArgumentParser:
    """ Get a parser with all the options set to handle PacMan. """

    parser = argparse.ArgumentParser(
        description = "Start a simple HTTP server that serves a web UI for viewing capture tournament results."
    )

    # Add logging arguments.
    pacai.core.log.set_cli_args(parser)

    # Add specific options.
    set_cli_args(parser)

    return parser

def main() -> int:

    args = _parse_args(_get_parser())
    return run(args)

if __name__ == '__main__':
    sys.exit(main())
