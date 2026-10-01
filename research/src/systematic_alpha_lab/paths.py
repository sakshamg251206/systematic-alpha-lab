"""Filesystem layout of the research project.

All paths are derived from the location of this package so the pipeline works
from any current working directory. ``ALPHA_LAB_HOME`` can point the pipeline
at a different research directory (useful for tests or alternative datasets).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

_PACKAGE_DIR = Path(__file__).resolve().parent
_DEFAULT_HOME = _PACKAGE_DIR.parents[1]  # research/


@dataclass(frozen=True)
class ProjectPaths:
    home: Path

    @property
    def config_dir(self) -> Path:
        return self.home / "config"

    @property
    def raw_data_dir(self) -> Path:
        return self.home / "data" / "raw"

    @property
    def provenance_file(self) -> Path:
        return self.home / "data" / "metadata" / "provenance.json"

    @property
    def outputs_dir(self) -> Path:
        return self.home / "outputs"

    @property
    def web_data_dir(self) -> Path:
        return self.home.parent / "web" / "public" / "research-data"


def get_paths() -> ProjectPaths:
    home = os.environ.get("ALPHA_LAB_HOME")
    return ProjectPaths(Path(home).resolve() if home else _DEFAULT_HOME)
