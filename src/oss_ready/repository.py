"""Read-only repository indexing helpers."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set


MAX_TEXT_BYTES = 256 * 1024

DEFAULT_IGNORED_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".idea",
        ".vscode",
        ".cache",
        ".mypy_cache",
        ".next",
        ".nuxt",
        ".nox",
        ".pytest_cache",
        ".ruff_cache",
        ".tox",
        ".venv",
        "__pycache__",
        "bower_components",
        "build",
        "coverage",
        "dist",
        "env",
        "htmlcov",
        "node_modules",
        "Pods",
        "site-packages",
        "target",
        "vendor",
    }
)


class RepositoryIndex:
    """A bounded, read-only index of files in a repository."""

    def __init__(
        self, root: Path, ignored_dirs: Optional[Iterable[str]] = None
    ) -> None:
        self.root = root.resolve()
        self.files: List[str] = []
        self.root_files: List[str] = []
        self.directories: Set[str] = set()
        self._ignored_dirs = set(DEFAULT_IGNORED_DIRS)
        if ignored_dirs:
            self._ignored_dirs.update(ignored_dirs)
        self._lookup: Dict[str, str] = {}
        self._scan()

    def _scan(self) -> None:
        for current, dirnames, filenames in os.walk(
            str(self.root), topdown=True, followlinks=False
        ):
            current_path = Path(current)
            rel_dir = current_path.relative_to(self.root).as_posix()
            dirnames[:] = sorted(
                name
                for name in dirnames
                if name not in self._ignored_dirs
                and not name.endswith(".egg-info")
            )
            for dirname in dirnames:
                rel = dirname if rel_dir == "." else f"{rel_dir}/{dirname}"
                self.directories.add(rel.casefold())
            for filename in sorted(filenames):
                rel = filename if rel_dir == "." else f"{rel_dir}/{filename}"
                self.files.append(rel)
                self._lookup[rel.casefold()] = rel
        self.root_files = [path for path in self.files if "/" not in path]

    def find(self, relative_path: str) -> Optional[str]:
        """Return the actual-cased path for a case-insensitive lookup."""

        return self._lookup.get(relative_path.casefold())

    def read_text(
        self, relative_path: str, max_bytes: int = MAX_TEXT_BYTES
    ) -> str:
        """Read a UTF-8 text file, returning an empty string on failure."""

        actual = self.find(relative_path)
        if actual is None:
            return ""
        path = self.root / actual
        if path.is_symlink() or not path.is_file():
            return ""
        try:
            with path.open("rb") as handle:
                data = handle.read(max_bytes + 1)
        except OSError:
            return ""
        if len(data) > max_bytes:
            data = data[:max_bytes]
        return data.decode("utf-8", errors="replace").lstrip("\ufeff")
