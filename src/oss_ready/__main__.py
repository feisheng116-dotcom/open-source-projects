"""Allow running the package with ``python -m oss_ready``."""

from .cli import main


if __name__ == "__main__":
    raise SystemExit(main())
