"""
A simple HTTP server for viewing the results of a Capture tournament in a web browser.

The web UI ('--ui-dir') is copied into a 'code' directory inside a temporary directory and served from there,
so the original UI and tournament output files are never modified.
If '--tournament-output-dir' is given, the copy's 'tournament-output' directory is replaced
with a link to it. Otherwise, the UI's existing 'tournament-output' directory is left as is.
"""

import argparse
import http.server
import os
import sys
import typing

import edq.util.dirent
import pacai.core.log

DEFAULT_UI_DIR: str = os.getcwd()
DEFAULT_RESULTS_DIR: str = os.path.join("tournament-output")
UI_CODE_DIR: str = 'code'

class Handler(http.server.SimpleHTTPRequestHandler):
    """ A request handler that serves static files from 'ui_dir'. """

    ui_dir: str = DEFAULT_UI_DIR

    def __init__(self, *args: typing.Any, **kwargs: typing.Any) -> None:
        super().__init__(*args, directory = Handler.ui_dir, **kwargs)

def run(args: argparse.Namespace) -> int:
    """ Serve a capture tournament web UI and its results over HTTP. """

    base_temp_dir = edq.util.dirent.get_temp_dir(prefix = 'pacai-capture-tournament-')
    ui_root_dir = os.path.abspath(args.ui_dir)
    ui_temp_dir = os.path.join(base_temp_dir, UI_CODE_DIR)
    ui_tournament_output_temp_dir = os.path.join(ui_temp_dir, DEFAULT_RESULTS_DIR)
    edq.util.dirent.copy(ui_root_dir, ui_temp_dir)

    tournament_output_dir = os.path.join(ui_root_dir, DEFAULT_RESULTS_DIR)
    if (args.tournament_output_dir is not None):
        tournament_output_dir = os.path.abspath(args.tournament_output_dir)
        edq.util.dirent.remove(ui_tournament_output_temp_dir)
        os.symlink(tournament_output_dir, ui_tournament_output_temp_dir, target_is_directory = True)

    Handler.ui_dir = ui_temp_dir
    with http.server.HTTPServer(("", args.port), Handler) as httpd:

        url = f"http://127.0.0.1:{args.port}"

        print()
        print(f"Serving files from: {ui_temp_dir}")
        print(f"Using the results from: {tournament_output_dir}")
        print(f"Using the web UI from: {ui_root_dir}")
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
            help = ('The directory containing the web UI files to serve.'
                    + ' Defaults to the current directory (default: %(default)s).'))

    parser.add_argument('--tournament-output-dir', dest = 'tournament_output_dir',
            action = 'store', type = str, default = None,
            help = ('The directory with the tournament output (results, logs, etc.) for the web UI to display.'
                    + f" Used instead of the UI's '{DEFAULT_RESULTS_DIR}' directory."))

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
    """ Get a parser with all the options set to serve the tournament web UI. """

    parser = argparse.ArgumentParser(
        description = "Start a simple HTTP server that serves a web UI for viewing capture tournament results."
    )

    # Add logging arguments.
    pacai.core.log.set_cli_args(parser)

    # Add specific options.
    set_cli_args(parser)

    return parser

def main() -> int:
    """ Parse the command-line arguments and start the web server. """

    args = _parse_args(_get_parser())
    return run(args)

if __name__ == '__main__':
    sys.exit(main())
