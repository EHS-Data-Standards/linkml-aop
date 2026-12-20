"""Read schema-shaped records from YAML files."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import yaml


def record_paths(paths: Iterable[str | Path]) -> list[Path]:
    """The YAML files named by paths: each file itself, or every YAML file in a directory."""
    found: list[Path] = []
    for path in map(Path, paths):
        if path.is_dir():
            found += sorted(p for p in path.iterdir() if p.suffix in (".yaml", ".yml"))
        else:
            found.append(path)
    return found


def load_records(paths: Iterable[str | Path]) -> list[dict]:
    """One record per YAML file. A file that does not hold a mapping is an error."""
    records = []
    for path in record_paths(paths):
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            raise ValueError(f"{path}: expected one record (a mapping), found {type(record).__name__}")
        records.append(record)
    return records
