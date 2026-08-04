from __future__ import annotations

from assistant.config import ROOT_DIR
from assistant.utils import setup_logging
from gui.app import run


def main() -> None:
    setup_logging(ROOT_DIR / "database" / "jarvis.log")
    run()


if __name__ == "__main__":
    main()

