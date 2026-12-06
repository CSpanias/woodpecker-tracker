# Installation

## Prerequisites

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/)
- A modern browser
- Internet access when refreshing Chess.com data

## Install with uv

```bash
uv tool install git+https://github.com/CSpanias/woodpecker-tracker
woodpecker-tracker --help
woodpecker-tracker
```

Open the address printed in the terminal. Keep the command running while using the app and press `Ctrl+C` to stop it. If the command is not found, follow uv's guidance to add its tool bin directory to your path.

To update:

```bash
uv tool upgrade woodpecker-tracker
```

## Development installation

```bash
git clone https://github.com/CSpanias/woodpecker-tracker
cd woodpecker-tracker
uv tool install .
woodpecker-tracker
```

After changing source files, reinstall the local tool with `uv tool install --force .`.

## WSL

Run the tool inside WSL and open its printed local address from Windows. If your installation uses a custom uv tool bin directory, run the executable from that directory or add it to your WSL path.

## Options

```bash
woodpecker-tracker --port 8765 --data-dir YOUR_DATA_DIRECTORY
```

The default port is `8765`. By default, data is stored under `~/.woodpecker-tracker`. A custom data directory lets you keep the records outside your project folder. Use the same directory each time you start the app.

## Documentation and tests

From a checkout:

```bash
uv run --extra docs mkdocs serve
uv run --extra docs mkdocs build --strict
uv run python -m unittest discover -s tests
```
