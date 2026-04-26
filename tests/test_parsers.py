"""Tests for configlens.parsers module."""

import textwrap
from pathlib import Path

import pytest

from configlens.parsers import (
    ParseError,
    load_config,
    parse_dotenv,
    parse_toml,
    parse_yaml,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def yaml_file(tmp_path: Path) -> Path:
    p = tmp_path / "config.yaml"
    p.write_text(textwrap.dedent("""\
        database:
          host: localhost
          port: 5432
        debug: true
    """))
    return p


@pytest.fixture
def toml_file(tmp_path: Path) -> Path:
    p = tmp_path / "config.toml"
    p.write_text(textwrap.dedent("""\
        [database]
        host = "localhost"
        port = 5432
        debug = true
    """))
    return p


@pytest.fixture
def dotenv_file(tmp_path: Path) -> Path:
    p = tmp_path / ".env"
    p.write_text(textwrap.dedent("""\
        # comment
        DB_HOST=localhost
        DB_PORT=5432
        SECRET_KEY='mysecret'
    """))
    return p


# ---------------------------------------------------------------------------
# YAML
# ---------------------------------------------------------------------------

def test_parse_yaml_returns_dict(yaml_file: Path) -> None:
    data = parse_yaml(yaml_file)
    assert data["database"]["host"] == "localhost"
    assert data["database"]["port"] == 5432
    assert data["debug"] is True


def test_parse_yaml_invalid(tmp_path: Path) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text(": invalid: yaml: :::")
    with pytest.raises(ParseError):
        parse_yaml(bad)


# ---------------------------------------------------------------------------
# TOML
# ---------------------------------------------------------------------------

def test_parse_toml_returns_dict(toml_file: Path) -> None:
    data = parse_toml(toml_file)
    assert data["database"]["host"] == "localhost"
    assert data["database"]["port"] == 5432


# ---------------------------------------------------------------------------
# dotenv
# ---------------------------------------------------------------------------

def test_parse_dotenv_returns_dict(dotenv_file: Path) -> None:
    data = parse_dotenv(dotenv_file)
    assert data["DB_HOST"] == "localhost"
    assert data["DB_PORT"] == "5432"
    assert data["SECRET_KEY"] == "mysecret"


def test_parse_dotenv_ignores_comments_and_blank_lines(dotenv_file: Path) -> None:
    data = parse_dotenv(dotenv_file)
    assert len(data) == 3


def test_parse_dotenv_invalid_line(tmp_path: Path) -> None:
    bad = tmp_path / ".env"
    bad.write_text("NOEQUALSSIGN\n")
    with pytest.raises(ParseError, match="Invalid dotenv syntax"):
        parse_dotenv(bad)


# ---------------------------------------------------------------------------
# load_config dispatcher
# ---------------------------------------------------------------------------

def test_load_config_dispatches_yaml(yaml_file: Path) -> None:
    data = load_config(yaml_file)
    assert "database" in data


def test_load_config_dispatches_dotenv(dotenv_file: Path) -> None:
    data = load_config(dotenv_file)
    assert "DB_HOST" in data


def test_load_config_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_config(tmp_path / "nonexistent.yaml")


def test_load_config_unsupported_format(tmp_path: Path) -> None:
    f = tmp_path / "config.ini"
    f.write_text("[section]\nkey=value\n")
    with pytest.raises(ParseError, match="Unsupported file format"):
        load_config(f)
