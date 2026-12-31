"""Docker entrypoint for the local training portal.

The portal deliberately listens on 127.0.0.1 in server.py so it is not exposed
on the network. Inside a container that address is unreachable through a
published Docker port, so only the listening address is changed to 0.0.0.0.
The server still builds its Host/Origin authority as 127.0.0.1:<port>, so the
browser must open http://127.0.0.1:<port>.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import server

_original_server_init = server.PortalServer.__init__


def _container_init(self, address, db, web):
    host, port = address
    if host == "127.0.0.1":
        host = "0.0.0.0"
    _original_server_init(self, (host, port), db, web)


server.PortalServer.__init__ = _container_init


def _prepare_database():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--data-dir", type=Path, default=Path(server.__file__).resolve().parent / "runtime")
    known, _ = parser.parse_known_args()
    db = known.data_dir / "portal.sqlite3"
    password = os.environ.pop("PORTAL_INITIAL_PASSWORD", "")
    if db.exists():
        return
    if password:
        server.initialize(db, password)
        return
    if not sys.stdin.isatty():
        print(
            "База данных ещё не создана. Задайте переменную PORTAL_INITIAL_PASSWORD "
            "(учебный пароль от 10 символов) или запустите контейнер интерактивно "
            "для ввода пароля.",
            file=sys.stderr,
        )
        raise SystemExit(1)


if __name__ == "__main__":
    _prepare_database()
    server.main()
