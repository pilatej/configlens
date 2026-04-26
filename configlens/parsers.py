"""Parsers for YAML, TOML, and dotenv configuration file formats."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore[assignment]

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib  # type: ignore[no-redef]
    except ImportError:
        tomllib = None  # type: ignore[assignment]


class ParseError(Exception):
    """Raised when a configuration file cannot be parsed."""


def parse_yaml(path: Path) -> dict[str, Any]:
    """Parse a YAML file and return its contents as a dict."""
    if yaml is None:
        raise ImportError("PyYAML is required to parse YAML files. Run: pip install pyyaml")
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        return data if isinstance(data, dict) else {}
    except yaml.YAMLError as exc:
        raise ParseError(f"Failed to parse YAML file '{path}': {exc}") from exc


def parse_toml(path: Path) -> dict[str, Any]:
    """Parse a TOML file and return its contents as a dict."""
    if tomllib is None:
        raise ImportError(
            "A TOML library is required. Run: pip install tomli  (Python < 3.11)"
        )
    try:
        with path.open("rb") as fh:
            return tomllib.load(fh)
    except Exception as exc:
        raise ParseError(f"Failed to parse TOML file '{path}': {exc}") from exc


def parse_dotenv(path: Path) -> dict[str, Any]:
    """Parse a dotenv file and return key/value pairs as a dict."""
    result: dict[str, Any] = {}
    try:
        with path.open("r", encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ParseError(
                        f"Invalid dotenv syntax at '{path}' line {lineno}: {line!r}"
                    )
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip().strip("'\"")
                result[key] = value
    except OSError as exc:
        raise ParseError(f"Cannot read file '{path}': {exc}") from exc
    return result


SUFFIX_MAP = {
    ".yaml": parse_yaml,
    ".yml": parse_yaml,
    ".toml": parse_toml,
    ".env": parse_dotenv,
}


def load_config(path: str | Path) -> dict[str, Any]:
    """Detect file format by extension and parse accordingly."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: '{path}'")
    suffix = path.suffix.lower()
    parser = SUFFIX_MAP.get(suffix)
    if parser is None:
        raise ParseError(
            f"Unsupported file format '{suffix}'. Supported: {list(SUFFIX_MAP.keys())}"
        )
    return parser(path)
