# configlens

A CLI tool to diff and validate configuration files across environments with support for YAML, TOML, and dotenv formats.

---

## Installation

```bash
pip install configlens
```

Or with [pipx](https://pypa.github.io/pipx/) for isolated installs:

```bash
pipx install configlens
```

---

## Usage

**Diff two configuration files:**

```bash
configlens diff config.dev.yaml config.prod.yaml
```

**Validate a config file against a schema:**

```bash
configlens validate .env.production --schema schema.toml
```

**Compare across multiple environments:**

```bash
configlens diff config.dev.toml config.staging.toml config.prod.toml
```

configlens automatically detects file format based on extension (`.yaml`, `.yml`, `.toml`, `.env`).

Output highlights missing keys, type mismatches, and value differences across environments, making it easy to catch configuration drift before deployment.

---

## Supported Formats

| Format  | Extensions          |
|---------|---------------------|
| YAML    | `.yaml`, `.yml`     |
| TOML    | `.toml`             |
| dotenv  | `.env`, `.env.*`    |

---

## License

MIT © [configlens contributors](LICENSE)